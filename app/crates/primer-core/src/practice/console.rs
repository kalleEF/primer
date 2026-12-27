//! What R writes in the web app: printed text, and the reports of the script between it.
//!
//! The text arrives line by line, without the line ends. Each report starts on a line of its own, for
//! which the script ends the line before it.

use super::session::{MARKER, Report, read_report};

/// Sorts the lines of one session of R.
#[derive(Debug, Default)]
pub struct Console {
    /// Whether printed text stands between the last report and the next line.
    within_text: bool,
}

/// What a line has brought.
#[derive(Debug, Clone, PartialEq)]
pub enum Line {
    /// Printed text, to be added to the text before it.
    Text(String),
    /// A report of the script.
    Report(Report),
}

impl Console {
    /// Reads the next line.
    pub fn read(&mut self, line: &str) -> Line {
        if Self::is_report(line) {
            self.within_text = false;
            return Line::Report(read_report(line));
        }
        // The end of a line is known only when the next one arrives. It is added there.
        let text = if self.within_text {
            format!("\n{line}")
        } else {
            line.to_owned()
        };
        self.within_text = true;
        Line::Text(text)
    }

    /// Whether a line is a report of the script.
    pub fn is_report(line: &str) -> bool {
        line.starts_with(MARKER)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Text between the reports after R has written `output`.
    fn texts(output: &str) -> Vec<String> {
        let mut console = Console::default();
        let mut texts = vec![String::new()];
        for line in output.strip_suffix('\n').expect("complete").split('\n') {
            match console.read(line) {
                Line::Text(text) => texts.last_mut().expect("not empty").push_str(&text),
                Line::Report(_) => texts.push(String::new()),
            }
        }
        texts
    }

    #[test]
    fn text_between_reports_is_complete() {
        // The script writes a line end in front of each report
        let report = "\n@primer {\"type\":\"done\",\"ok\":true,\"touched\":false}\n";
        for text in ["", "a", "a\n", "a\nb", "a\n\nb\n\n", "\n", "\na"] {
            let output = format!("{text}{report}{text}{report}");
            assert_eq!(texts(&output), [text, text, ""], "{text:?}");
        }
    }

    #[test]
    fn lines_are_shown_at_once() {
        let mut console = Console::default();
        assert_eq!(console.read("one"), Line::Text("one".into()));
        assert_eq!(console.read("two"), Line::Text("\ntwo".into()));
        let ready = r#"@primer {"type":"ready","version":"4.6.0","home":"/usr/lib/R"}"#;
        assert!(matches!(
            console.read(ready),
            Line::Report(Report::Ready { .. })
        ));
        assert_eq!(console.read("three"), Line::Text("three".into()));
    }
}
