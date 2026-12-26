//! The section that a package brings to the cheat sheet of its area.

use super::IssueCode;
use crate::markdown::{Problem, Rendered, render_note};

/// Field of a cheat sheet. In `sheet.md`, each field stands under a heading of its own.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SheetField {
    /// The question that the method answers.
    Question,
    /// Data and conditions.
    Needs,
    /// The result with its scale.
    Gives,
    /// When another method fits better.
    Alternative,
    /// The formula with its symbols.
    Formula,
    /// R lines to copy.
    Code,
    /// Sign, size and uncertainty.
    Reading,
    /// List of typical mistakes.
    Mistakes,
    /// Model text for the methods section.
    Paper,
    /// Identifiers of the sources to cite.
    References,
}

impl SheetField {
    /// All fields in the order of the sheet.
    pub const ORDER: [Self; 10] = [
        Self::Question,
        Self::Needs,
        Self::Gives,
        Self::Alternative,
        Self::Formula,
        Self::Code,
        Self::Reading,
        Self::Mistakes,
        Self::Paper,
        Self::References,
    ];

    /// Heading in `sheet.md`.
    pub const fn heading(self) -> &'static str {
        match self {
            Self::Question => "Question",
            Self::Needs => "You need",
            Self::Gives => "You get",
            Self::Alternative => "Another method",
            Self::Formula => "Formula",
            Self::Code => "In R",
            Self::Reading => "Reading the result",
            Self::Mistakes => "Typical mistakes",
            Self::Paper => "In a paper",
            Self::References => "References",
        }
    }

    /// Largest number of characters.
    pub(super) const fn limit(self) -> usize {
        match self {
            Self::Question => 200,
            Self::Needs | Self::Gives => 300,
            Self::Alternative => 400,
            Self::Formula | Self::Mistakes => 900,
            Self::Code => 1920, // 24 lines of 80 characters
            Self::Reading | Self::Paper => 700,
            Self::References => 30,
        }
    }
}

/// `sheet.md`, split at its headings.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Sheet {
    /// Heading and text of each section.
    pub(super) sections: Vec<(String, String)>,
    /// Whether something stands before the first heading.
    pub(super) stray: bool,
    /// Lines that would start or end a block.
    blocks: Vec<String>,
}

impl Sheet {
    /// Reads the file. A line inside a code block is no heading.
    pub fn parse(source: &str) -> Self {
        let mut sheet = Self::default();
        let mut in_fence = false;
        for line in source.split('\n') {
            let trimmed = line.trim();
            if trimmed.starts_with("```") {
                in_fence = !in_fence;
            }
            if !in_fence && trimmed.starts_with(":::") {
                sheet.blocks.push(trimmed.to_owned());
            }
            match line.strip_prefix("## ") {
                Some(heading) if !in_fence => {
                    sheet
                        .sections
                        .push((heading.trim().to_owned(), String::new()));
                }
                _ => match sheet.sections.last_mut() {
                    Some((_, text)) => {
                        text.push_str(line);
                        text.push('\n');
                    }
                    None => sheet.stray |= !trimmed.is_empty(),
                },
            }
        }
        for (_, text) in &mut sheet.sections {
            *text = text.trim().to_owned();
        }
        sheet
    }

    /// Text of a field, empty if it is missing.
    pub fn text(&self, field: SheetField) -> &str {
        self.sections
            .iter()
            .find(|(heading, _)| heading == field.heading())
            .map_or("", |(_, text)| text.as_str())
    }

    /// The R lines, or `None` if the field holds anything but one block.
    pub fn code(&self) -> Option<&str> {
        self.text(SheetField::Code)
            .strip_prefix("```r\n")?
            .strip_suffix("\n```")
            .filter(|code| !code.contains("```"))
    }

    /// Identifiers of the sources to cite.
    pub fn references(&self) -> impl Iterator<Item = &str> {
        self.text(SheetField::References).split_whitespace()
    }

    /// HTML of a field.
    pub fn html(&self, field: SheetField) -> String {
        render_note(self.text(field)).html
    }

    /// Statements, words and problems of all texts together, without their HTML.
    pub fn summary(&self) -> Rendered {
        let mut all = Rendered::default();
        all.problems.extend(self.blocks.iter().map(|line| Problem {
            code: IssueCode::Block,
            message: format!("The cheat sheet contains no blocks such as \"{line}\"."),
        }));
        let no_text = [SheetField::Code, SheetField::References].map(SheetField::heading);
        for (_, text) in self
            .sections
            .iter()
            .filter(|(heading, _)| !no_text.contains(&heading.as_str()))
        {
            let text = render_note(text);
            all.words.main += text.words.main;
            all.problems.extend(text.problems);
            for id in text.claims {
                if !all.claims.contains(&id) {
                    all.claims.push(id);
                }
            }
        }
        all
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const EXAMPLE: &str = "## Question\n\nHow large?\n\n## In R\n\n```r\n## no heading\nx <- 1\n```\n\n## Formula\n\n[A sum]{C2} of [parts]{C1 C2}.\n\n## References\n\nS1  S4\n";

    #[test]
    fn a_sheet_is_split_at_its_headings() {
        let sheet = Sheet::parse(EXAMPLE);
        assert_eq!(sheet.text(SheetField::Question), "How large?");
        assert_eq!(sheet.code(), Some("## no heading\nx <- 1"));
        assert_eq!(sheet.references().collect::<Vec<_>>(), ["S1", "S4"]);
        assert_eq!(sheet.text(SheetField::Paper), "");
        assert!(!sheet.stray);
        let summary = sheet.summary();
        assert_eq!(summary.claims, ["C2", "C1"]);
        assert_eq!(summary.words.main, 6);
        assert_eq!(summary.problems, []);
        assert!(
            sheet
                .html(SheetField::Formula)
                .contains(r#"data-claims="C1 C2""#)
        );
    }

    #[test]
    fn only_one_block_of_r_counts_as_code() {
        for text in [
            "```python\nx = 1\n```",
            "```r\nx <- 1\n```\n\n```r\ny <- 2\n```",
            "Lines: \n\n```r\nx <- 1\n```",
            "```r\n```",
            "",
        ] {
            let sheet = Sheet::parse(&format!("## In R\n\n{text}\n"));
            assert_eq!(sheet.code(), None, "{text}");
        }
    }
}
