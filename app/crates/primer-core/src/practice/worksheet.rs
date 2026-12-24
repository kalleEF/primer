//! The document of a practice: an R Markdown file with text and code cells.

use crate::markdown::Problem;
use crate::package::IssueCode;
use regex::Regex;
use std::sync::LazyLock;

/// Size of a plot in inches if the chunk does not set one.
const PLOT_SIZE: (f64, f64) = (7.0, 4.3);

/// Mark of a place that the learner completes.
pub const BLANK: &str = "____";

static LABEL: LazyLock<Regex> = LazyLock::new(|| pattern(r"^[a-z0-9]+(?:-[a-z0-9]+)*$"));
static TITLE: LazyLock<Regex> =
    LazyLock::new(|| pattern(r#"^title:\s*(?:"([^"]+)"|([^"\s].*?))\s*$"#));
static INLINE_CODE: LazyLock<Regex> = LazyLock::new(|| pattern(r"`r [^`\n]+`"));
static SECTION: LazyLock<Regex> = LazyLock::new(|| pattern(r"^## ---- ([a-z0-9-]+) -+$"));

fn pattern(source: &str) -> Regex {
    Regex::new(source).expect("the pattern is a constant and was tested")
}

/// The document.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Worksheet {
    /// Title from the header.
    pub title: String,
    /// Text and code in order.
    pub blocks: Vec<Block>,
}

/// Part of the document.
#[derive(Debug, Clone, PartialEq)]
pub enum Block {
    /// Text in the dialect of the package.
    Text(String),
    /// Code cell.
    Step(Step),
}

/// Code cell.
#[derive(Debug, Clone, PartialEq)]
pub struct Step {
    /// Label of the chunk.
    pub label: String,
    /// Kind of cell.
    pub kind: StepKind,
    /// Code as delivered.
    pub code: String,
    /// Width of a plot in inches.
    pub width: f64,
    /// Height of a plot in inches.
    pub height: f64,
    /// Description of the plot.
    pub alt: String,
}

/// Kind of a code cell.
#[derive(Debug, Clone, Copy, PartialEq, Eq, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum StepKind {
    /// Complete code to run, read and change.
    Worked,
    /// Code with blanks that the learner completes.
    Task,
    /// The complete analysis with places for the learner's own data.
    OwnData,
}

impl Worksheet {
    /// Reads the document. The result can always be shown; problems are meant for the author.
    pub fn parse(source: &str) -> (Self, Vec<Problem>) {
        let mut reader = Reader::default();
        reader.read(source);
        (reader.worksheet, reader.problems)
    }

    /// All code cells in order.
    pub fn steps(&self) -> impl Iterator<Item = &Step> {
        self.blocks.iter().filter_map(|block| match block {
            Block::Step(step) => Some(step),
            Block::Text(_) => None,
        })
    }

    /// All texts in order.
    pub fn texts(&self) -> impl Iterator<Item = &str> {
        self.blocks.iter().filter_map(|block| match block {
            Block::Text(text) => Some(text.as_str()),
            Block::Step(_) => None,
        })
    }

    /// Finds a code cell.
    pub fn step(&self, label: &str) -> Option<&Step> {
        self.steps().find(|step| step.label == label)
    }
}

/// Writes the document with other code in its cells. `code` returns the text of a cell and whether
/// it is complete. Complete tasks are marked for execution, so that the document can be knitted.
pub fn rewrite(source: &str, code: &dyn Fn(&str) -> Option<(String, bool)>) -> String {
    let mut out = String::with_capacity(source.len());
    let mut inside = false;
    for line in source.lines() {
        if inside {
            if line.trim_end() == "```" {
                inside = false;
                out.push_str("```\n");
            }
            continue;
        }
        let label = chunk_header(line).and_then(|header| {
            header
                .split([' ', ','])
                .find(|word| !word.is_empty())
                .map(str::to_owned)
        });
        if let Some((text, complete)) = label.as_deref().and_then(code) {
            let header = if complete {
                line.replace(", eval=FALSE", "")
            } else {
                line.to_owned()
            };
            out.push_str(&header);
            out.push('\n');
            out.push_str(text.trim_end());
            out.push('\n');
            inside = true;
        } else {
            out.push_str(line);
            out.push('\n');
        }
    }
    out
}

/// Splits a script at its `## ---- label ----` lines, as knitr does. Text before the first line is
/// a comment for readers and is left out.
pub fn sections(script: &str) -> Vec<(String, String)> {
    let mut sections: Vec<(String, String)> = Vec::new();
    for line in script.lines() {
        if let Some(found) = SECTION.captures(line.trim_end()) {
            sections.push((found[1].to_owned(), String::new()));
        } else if let Some((_, code)) = sections.last_mut() {
            code.push_str(line);
            code.push('\n');
        }
    }
    for (_, code) in &mut sections {
        *code = code.trim().to_owned();
    }
    sections
}

/// Text between `{r` and `}` of a chunk header.
fn chunk_header(line: &str) -> Option<&str> {
    let rest = line.trim_end().strip_prefix("```{r")?.strip_suffix('}')?;
    (rest.is_empty() || rest.starts_with([' ', ','])).then_some(rest)
}

#[derive(Default)]
struct Reader {
    worksheet: Worksheet,
    problems: Vec<Problem>,
    text: String,
}

impl Reader {
    fn problem(&mut self, message: impl Into<String>) {
        self.problems.push(Problem {
            code: IssueCode::PracticeChunk,
            message: message.into(),
        });
    }

    fn read(&mut self, source: &str) {
        let mut lines = source.lines().peekable();
        if lines.next_if(|line| line.trim_end() == "---").is_some() {
            for line in lines.by_ref().take_while(|line| line.trim_end() != "---") {
                if let Some(found) = TITLE.captures(line) {
                    let title = found.get(1).or_else(|| found.get(2));
                    self.worksheet.title = title
                        .map(|title| title.as_str().to_owned())
                        .unwrap_or_default();
                }
            }
        }
        if self.worksheet.title.is_empty() {
            self.problem("The document has to start with a header between two --- lines that names the title.");
        }

        let mut in_fence = false;
        while let Some(line) = lines.next() {
            let fence = line.trim_start().starts_with("```");
            if fence && !in_fence && line.trim_start().starts_with("```{") {
                let Some(header) = chunk_header(line) else {
                    self.problem(format!(
                        "This is no chunk of the form ```{{r label}}: {}",
                        line.trim()
                    ));
                    in_fence = true;
                    continue;
                };
                let mut code = String::new();
                let mut closed = false;
                for line in lines.by_ref() {
                    if line.trim_end() == "```" {
                        closed = true;
                        break;
                    }
                    code.push_str(line);
                    code.push('\n');
                }
                if !closed {
                    self.problem(format!("The chunk \"{}\" is not closed.", header.trim()));
                }
                self.finish_text();
                self.add_step(header, code.trim_end());
                continue;
            }
            if fence {
                in_fence = !in_fence;
            } else if !in_fence && let Some(found) = INLINE_CODE.find(line) {
                self.problem(format!(
                    "The application cannot run code inside a text: {}",
                    found.as_str()
                ));
            }
            self.text.push_str(line);
            self.text.push('\n');
        }
        self.finish_text();
    }

    fn finish_text(&mut self) {
        let text = std::mem::take(&mut self.text);
        if !text.trim().is_empty() {
            self.worksheet.blocks.push(Block::Text(text));
        }
    }

    fn add_step(&mut self, header: &str, code: &str) {
        let mut options = split_options(header).into_iter();
        let label = options.next().unwrap_or_default();
        if !LABEL.is_match(&label) {
            self.problem(format!(
                "A chunk needs a label in lower-case letters, digits and hyphens: {{r{header}}}"
            ));
        }
        if self.worksheet.step(&label).is_some() {
            self.problem(format!("The label \"{label}\" is used twice."));
        }
        let mut step = Step {
            label,
            kind: StepKind::Worked,
            code: code.to_owned(),
            width: PLOT_SIZE.0,
            height: PLOT_SIZE.1,
            alt: String::new(),
        };
        let mut runs = true;
        for option in options {
            let (name, value) = option
                .split_once('=')
                .map_or((option.as_str(), ""), |(name, value)| {
                    (name.trim(), value.trim())
                });
            let size = value
                .parse()
                .ok()
                .filter(|size| (2.0..=12.0).contains(size));
            let text = value
                .strip_prefix('"')
                .and_then(|text| text.strip_suffix('"'));
            match (name, value, size, text) {
                ("exercise", "TRUE", ..) if step.kind == StepKind::Worked => {
                    step.kind = StepKind::Task;
                }
                ("own_data", "TRUE", ..) if step.kind == StepKind::Worked => {
                    step.kind = StepKind::OwnData;
                }
                ("eval", "FALSE", ..) => runs = false,
                ("fig.width", _, Some(size), _) => step.width = size,
                ("fig.height", _, Some(size), _) => step.height = size,
                ("fig.alt", _, _, Some(text)) => text.clone_into(&mut step.alt),
                _ => self.problem(format!(
                    "The chunk \"{}\" has the unsuitable option {option}.",
                    step.label
                )),
            }
        }
        if runs != (step.kind == StepKind::Worked) {
            self.problem(format!(
                "The chunk \"{}\": tasks and the step for own data need eval=FALSE, worked steps must not have it.",
                step.label
            ));
        }
        if step.code.trim().is_empty() {
            self.problem(format!("The chunk \"{}\" is empty.", step.label));
        }
        self.worksheet.blocks.push(Block::Step(step));
    }
}

/// Splits options at commas outside quotation marks.
fn split_options(header: &str) -> Vec<String> {
    let mut parts = vec![String::new()];
    let mut quoted = false;
    for character in header.trim().chars() {
        match character {
            ',' if !quoted => parts.push(String::new()),
            _ => {
                quoted ^= character == '"';
                if let Some(part) = parts.last_mut() {
                    part.push(character);
                }
            }
        }
    }
    parts.iter().map(|part| part.trim().to_owned()).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    const EXAMPLE: &str = r#"---
title: "A test"
output: html_document
---

## First {#first}

Text.

```{r load-data}
# Load
x <- 1
```

```{r task-one, exercise=TRUE, eval=FALSE, fig.height=3, fig.alt="Bars, sorted"}
# Complete
y <- ____
```

More text with `code`.

```{r own, own_data=TRUE, eval=FALSE}
# Own
z <- 2
```
"#;

    #[test]
    fn text_and_cells_are_separated() {
        let (sheet, problems) = Worksheet::parse(EXAMPLE);
        assert_eq!(problems, []);
        assert_eq!(sheet.title, "A test");
        assert_eq!(sheet.texts().count(), 2);
        let steps: Vec<_> = sheet
            .steps()
            .map(|step| (step.label.as_str(), step.kind))
            .collect();
        assert_eq!(
            steps,
            [
                ("load-data", StepKind::Worked),
                ("task-one", StepKind::Task),
                ("own", StepKind::OwnData)
            ]
        );
        let task = sheet.step("task-one").expect("known");
        assert_eq!(task.code, "# Complete\ny <- ____");
        assert_eq!(task.alt, "Bars, sorted");
        assert!((task.height - 3.0).abs() < 1e-9 && (task.width - 7.0).abs() < 1e-9);
    }

    #[test]
    fn violations_are_reported() {
        let problems = |source: &str| Worksheet::parse(source).1.len();
        let header = "---\ntitle: T\n---\n";
        assert_eq!(problems(header), 0);
        assert_eq!(problems("Text only\n"), 1);
        for chunk in [
            "```{r}\n# A\n```\n",
            "```{r Bad Label}\n# A\n```\n",
            "```{python a}\n# A\n```\n",
            "```{r a, echo=FALSE}\n# A\n```\n",
            "```{r a, exercise=TRUE}\n# A\n```\n",
            "```{r a, eval=FALSE}\n# A\n```\n",
            "```{r a, fig.width=50}\n# A\n```\n",
            "```{r a}\n```\n",
            "```{r a}\n# A\n",
            "```{r a}\n# A\n```\n```{r a}\n# A\n```\n",
            "Mean: `r mean(x)`\n",
        ] {
            assert_eq!(problems(&format!("{header}{chunk}")), 1, "{chunk}");
        }
        assert_eq!(problems(&format!("{header}```\n`r x`\n```\n")), 0);
    }

    #[test]
    fn other_code_can_be_written_into_the_document() {
        let text = rewrite(EXAMPLE, &|label| match label {
            "load-data" => Some(("x <- 5\n".into(), true)),
            "task-one" => Some(("y <- 2".into(), true)),
            _ => None,
        });
        let (sheet, _) = Worksheet::parse(&text);
        assert_eq!(sheet.step("load-data").expect("known").code, "x <- 5");
        assert!(text.contains("```{r task-one, exercise=TRUE, fig.height=3"));
        assert!(text.contains("```{r own, own_data=TRUE, eval=FALSE}\n# Own\nz <- 2\n```"));
        assert!(text.starts_with("---\ntitle: \"A test\"\n"));
        assert_eq!(rewrite(EXAMPLE, &|_| None), EXAMPLE);
    }

    #[test]
    fn scripts_are_split_into_sections() {
        let script = "# Solutions\n\n## ---- a-1 ----\n# A\nx <- 1\n\n## ---- b --------\ny <- 2\n";
        assert_eq!(
            sections(script),
            [
                ("a-1".to_owned(), "# A\nx <- 1".to_owned()),
                ("b".to_owned(), "y <- 2".to_owned())
            ]
        );
    }
}
