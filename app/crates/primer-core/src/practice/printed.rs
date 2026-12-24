//! Text that a cell prints. R writes it to a file, and the program reads the file while the code is
//! still running, so the learner sees what a long step or an endless loop does.

use regex::bytes::Regex;
use std::fs::File;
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

/// The file with the text of one run.
#[derive(Debug)]
pub struct Printed {
    path: PathBuf,
    /// Number of bytes that were read.
    read: u64,
    /// Bytes at the end of the last piece that make sense only with the next one.
    rest: Vec<u8>,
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
    pub fn new(path: PathBuf) -> Self {
        Self {
            path,
            read: 0,
            rest: Vec::new(),
        }
    }

    /// Reads what is new, up to a position that R has stated, or up to the present end.
    pub fn next(&mut self, end: Option<u64>) -> io::Result<Piece> {
        let mut file = match File::open(&self.path) {
            Ok(file) => file,
            Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(Piece::default()),
            Err(error) => return Err(error),
        };
        let size = file.metadata()?.len();
        let too_much = size > TOO_MUCH;
        // R states a position after it has printed something completely
        let whole = end.is_some_and(|end| end < SHOWN);
        let end = end.unwrap_or(size).min(SHOWN);
        if end <= self.read {
            return Ok(Piece {
                too_much,
                ..Piece::default()
            });
        }
        file.seek(SeekFrom::Start(self.read))?;
        let mut bytes = std::mem::take(&mut self.rest);
        file.take(end - self.read).read_to_end(&mut bytes)?;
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
    use std::fs;

    fn printed() -> (tempfile::TempDir, Printed) {
        let folder = tempfile::tempdir().expect("temporary folder");
        let path = folder.path().join("printed.txt");
        (folder, Printed::new(path))
    }

    fn text(printed: &mut Printed, content: &[u8], end: Option<u64>) -> String {
        fs::write(&printed.path, content).expect("writable");
        printed.next(end).expect("readable").text
    }

    #[test]
    fn text_arrives_in_pieces() {
        let (_folder, mut printed) = printed();
        assert_eq!(printed.next(None).expect("no file yet"), Piece::default());
        assert_eq!(text(&mut printed, b"one\ntwo\n", Some(4)), "one\n");
        assert_eq!(text(&mut printed, b"one\ntwo\n", None), "two\n");
        assert_eq!(text(&mut printed, b"one\ntwo\n", None), "");
    }

    #[test]
    fn nothing_is_torn_apart() {
        let whole = "a \u{fc} \u{1f600} \u{1b}[31mred\u{1b}[0m\r\nz".as_bytes();
        for split in 0..whole.len() {
            let (_folder, mut printed) = printed();
            let mut all = text(&mut printed, &whole[..split], None);
            all += &text(&mut printed, whole, None);
            assert_eq!(all, "a \u{fc} \u{1f600} red\nz", "after {split} bytes");
        }
    }

    #[test]
    fn long_output_is_cut_between_characters() {
        let (_folder, mut printed) = printed();
        let line = "\u{fc}bung\n".repeat(60_000);
        fs::write(&printed.path, format!("x{line}")).expect("writable");
        let piece = printed.next(None).expect("readable");
        assert!(piece.cut && !piece.too_much && !piece.text.contains('\u{fffd}'));
        assert_eq!(printed.next(None).expect("readable"), Piece::default());
    }

    #[test]
    fn code_that_fills_the_disk_is_noticed() {
        let (_folder, mut printed) = printed();
        let file = File::create(&printed.path).expect("writable");
        file.set_len(TOO_MUCH + 1).expect("writable");
        assert!(printed.next(None).expect("readable").too_much);
    }

    #[test]
    fn text_in_another_encoding_does_not_stop_the_reading() {
        let (_folder, mut printed) = printed();
        let shown = text(&mut printed, b"\xfcbung \xe4", Some(7));
        assert_eq!(shown, "\u{fffd}bung \u{fffd}");
    }
}
