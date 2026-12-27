//! Text that a cell prints. The learner sees it while the code is still running, so a long step or an
//! endless loop shows what it does.
//!
//! On a computer, R writes the text to a file, which the program reads meanwhile. In the web app, the
//! text arrives line by line.

use regex::bytes::Regex;
use std::fs::{self, File};
use std::io::{self, Read, Seek, SeekFrom};
use std::path::PathBuf;
use std::sync::LazyLock;

/// Number of bytes that are shown for each run. More would only slow the window down.
const SHOWN: u64 = 200_000;

/// Size from which the code is stopped, because it would fill the disk.
const TOO_MUCH: u64 = 20_000_000;

/// Colours and other commands for a terminal, and characters that have no meaning in a window.
static CONTROL: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"\x1b\[[0-9;]*[A-Za-z]|\r+(\n)|\x00").expect("the pattern was tested")
});

/// The text of one run.
#[derive(Debug)]
pub struct Printed {
    source: Source,
    /// Number of bytes that were read.
    read: u64,
    /// Bytes at the end of the last piece that make sense only with the next one.
    rest: Vec<u8>,
}

/// Where the text comes from.
#[derive(Debug)]
enum Source {
    /// A file, which may not exist yet.
    File(PathBuf),
    /// Text that has arrived and was not read yet, and the size of all text so far.
    Memory { new: Vec<u8>, size: u64 },
}

/// New text.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Piece {
    /// The text.
    pub text: String,
    /// Whether the limit was reached with this piece. Everything after it is left out.
    pub cut: bool,
    /// Whether the code prints so much that it has to be stopped.
    pub too_much: bool,
}

impl Printed {
    /// Follows a file, which may not exist yet.
    pub fn in_file(path: PathBuf) -> Self {
        Self::from(Source::File(path))
    }

    /// Receives the text through [`Self::push`].
    pub fn in_memory() -> Self {
        Self::from(Source::Memory {
            new: Vec::new(),
            size: 0,
        })
    }

    fn from(source: Source) -> Self {
        Self {
            source,
            read: 0,
            rest: Vec::new(),
        }
    }

    /// Takes over text that has arrived. What lies behind the limit is only counted.
    pub fn push(&mut self, text: &str) {
        if let Source::Memory { new, size } = &mut self.source {
            let space = usize::try_from(SHOWN.saturating_sub(*size)).unwrap_or(usize::MAX);
            new.extend_from_slice(&text.as_bytes()[..text.len().min(space)]);
            *size += text.len() as u64;
        }
    }

    /// Reads what is new, up to a position in the file that R has stated, or up to the present end.
    pub fn next(&mut self, end: Option<u64>) -> io::Result<Piece> {
        let size = match &self.source {
            Source::Memory { size, .. } => *size,
            Source::File(path) => match fs::metadata(path) {
                Ok(data) => data.len(),
                Err(error) if error.kind() == io::ErrorKind::NotFound => 0,
                Err(error) => return Err(error),
            },
        };
        let too_much = size > TOO_MUCH;
        // R states a position after it has printed something completely
        let whole = end.is_some_and(|end| end < SHOWN);
        let end = end.unwrap_or(size).min(size).min(SHOWN);
        if end <= self.read {
            return Ok(Piece {
                too_much,
                ..Piece::default()
            });
        }
        let mut bytes = std::mem::take(&mut self.rest);
        match &mut self.source {
            Source::Memory { new, .. } => bytes.append(new),
            Source::File(path) => {
                let mut file = File::open(path)?;
                file.seek(SeekFrom::Start(self.read))?;
                file.take(end - self.read).read_to_end(&mut bytes)?;
            }
        }
        self.read = end;
        if !whole {
            self.rest = bytes.split_off(complete(&bytes));
        }
        let clean = CONTROL.replace_all(&bytes, &b"$1"[..]);
        Ok(Piece {
            text: String::from_utf8_lossy(&clean).into_owned(),
            cut: end == SHOWN,
            too_much,
        })
    }
}

/// Length of the part that can be shown already. A character, a command for the terminal or a line
/// end may still be incomplete.
fn complete(bytes: &[u8]) -> usize {
    let tail = bytes.len().saturating_sub(16);
    if let Some(start) = bytes[tail..].iter().rposition(|&byte| byte == b'\x1b')
        && !bytes[tail + start..].iter().any(u8::is_ascii_alphabetic)
    {
        return tail + start;
    }
    if bytes.last() == Some(&b'\r') {
        return bytes.len() - 1;
    }
    match std::str::from_utf8(&bytes[tail..]) {
        // The start of the tail can lie within a character, which is not the end that matters here
        Err(error) if error.error_len().is_none() => tail + error.valid_up_to(),
        Err(_) => incomplete_character(bytes),
        Ok(_) => bytes.len(),
    }
}

/// Looks for the start of a character whose last bytes are missing.
fn incomplete_character(bytes: &[u8]) -> usize {
    for length in 1..=bytes.len().min(3) {
        let start = bytes.len() - length;
        let needed = match bytes[start] {
            0xC2..=0xDF => 2,
            0xE0..=0xEF => 3,
            0xF0..=0xF4 => 4,
            0x80..=0xBF => continue,
            _ => return bytes.len(),
        };
        return if needed > length { start } else { bytes.len() };
    }
    bytes.len()
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A file with printed text, and what follows it.
    struct Example {
        printed: Printed,
        path: PathBuf,
        _folder: tempfile::TempDir,
    }

    impl Example {
        fn new() -> Self {
            let folder = tempfile::tempdir().expect("temporary folder");
            let path = folder.path().join("printed.txt");
            Self {
                printed: Printed::in_file(path.clone()),
                path,
                _folder: folder,
            }
        }

        fn write(&self, content: impl AsRef<[u8]>) {
            fs::write(&self.path, content).expect("writable");
        }

        fn next(&mut self, end: Option<u64>) -> Piece {
            self.printed.next(end).expect("readable")
        }

        fn text(&mut self, content: &[u8], end: Option<u64>) -> String {
            self.write(content);
            self.next(end).text
        }
    }

    #[test]
    fn text_arrives_in_pieces() {
        let mut example = Example::new();
        assert_eq!(example.next(None), Piece::default(), "no file yet");
        assert_eq!(example.text(b"one\ntwo\n", Some(4)), "one\n");
        assert_eq!(example.text(b"one\ntwo\n", None), "two\n");
        assert_eq!(example.text(b"one\ntwo\n", None), "");
    }

    #[test]
    fn text_can_arrive_without_a_file() {
        let mut printed = Printed::in_memory();
        let mut next = |text: &str| {
            printed.push(text);
            printed.next(None).expect("readable")
        };
        assert_eq!(next("one\n").text, "one\n");
        assert_eq!(next(""), Piece::default());
        assert_eq!(next("\u{1b}[1mtwo\u{1b}[0m").text, "two");
        let long = next(&"\u{fc}".repeat(150_000));
        assert!(long.cut && !long.too_much && !long.text.contains('\u{fffd}'));
        assert_eq!(next("more"), Piece::default());
        assert!(next(&"x".repeat(20_000_000)).too_much);
    }

    #[test]
    fn nothing_is_torn_apart() {
        let whole = "a \u{fc} \u{1f600} \u{1b}[31mred\u{1b}[0m\r\nz".as_bytes();
        for split in 0..whole.len() {
            let mut example = Example::new();
            let mut all = example.text(&whole[..split], None);
            all += &example.text(whole, None);
            assert_eq!(all, "a \u{fc} \u{1f600} red\nz", "after {split} bytes");
        }
    }

    #[test]
    fn long_output_is_cut_between_characters() {
        let mut example = Example::new();
        example.write(format!("x{}", "\u{fc}bung\n".repeat(60_000)));
        let piece = example.next(None);
        assert!(piece.cut && !piece.too_much && !piece.text.contains('\u{fffd}'));
        assert_eq!(example.next(None), Piece::default());
    }

    #[test]
    fn code_that_fills_the_disk_is_noticed() {
        let mut example = Example::new();
        let file = File::create(&example.path).expect("writable");
        file.set_len(TOO_MUCH + 1).expect("writable");
        assert!(example.next(None).too_much);
    }

    #[test]
    fn text_in_another_encoding_does_not_stop_the_reading() {
        let shown = Example::new().text(b"\xfcbung \xe4", Some(7));
        assert_eq!(shown, "\u{fffd}bung \u{fffd}");
    }
}
