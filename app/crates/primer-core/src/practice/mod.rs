//! The R practice: a document with code cells, tasks with checks, and the exchange with R.
//!
//! The program runs the code in the R installation of the computer. This module contains everything
//! around it that can be decided without a process.

pub mod code;
mod console;
mod printed;
mod private;
mod session;
mod tasks;
mod workbook;
mod worksheet;

pub use console::{Console, Line};
pub use printed::{Piece, Printed};
pub use private::Private;
pub use session::{
    Command, RUNNER, Report, Trace, installation_folders, is_supported, newest_first, program_name,
    read_report,
};
pub use tasks::{Calculated, CheckResult, Judgement, judge};
pub use workbook::{Attempt, Change, Workbook, has_blank, has_open_step};
pub use worksheet::{Block, Step, StepKind, Worksheet, rewrite, sections};

use crate::markdown::{Problem, Rendered, render_series, with_public_links};
use crate::package::{DataFiles, IssueCode, Task, Tasks};
use regex::Regex;
use std::sync::LazyLock;

/// Statement without the dot that Pandoc needs.
static UNDOTTED: LazyLock<Regex> =
    LazyLock::new(|| Regex::new(r"\]\{(?:C\d|[^}\n]* C\d)").expect("the pattern was tested"));

/// Block that Pandoc does not understand.
static OTHER_BLOCK: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?m)^\s*:::+\s*(formal|example|pitfall)\b").expect("the pattern was tested")
});

/// The practice of a package.
#[derive(Debug, Clone)]
pub struct Practice {
    /// `practice/practice.Rmd` as delivered.
    pub source: String,
    /// The document, split into text and cells.
    pub worksheet: Worksheet,
    /// Violations of the rules for the document.
    pub problems: Vec<Problem>,
    /// `practice/tasks.json`
    pub tasks: Tasks,
    /// Sections of `practice/solutions.R`: label and code.
    pub solutions: Vec<(String, String)>,
    /// `practice/second_route.R`
    pub second_route: String,
    /// `practice/data.json`
    pub data: DataFiles,
}

impl Practice {
    /// Puts the parts together.
    pub fn new(
        source: String,
        tasks: Tasks,
        solutions: &str,
        second_route: String,
        data: DataFiles,
    ) -> Self {
        let (worksheet, problems) = Worksheet::parse(&source);
        Self {
            source,
            worksheet,
            problems,
            tasks,
            solutions: sections(solutions),
            second_route,
            data,
        }
    }

    /// Finds a task by the label of its cell.
    pub fn task(&self, label: &str) -> Option<&Task> {
        self.tasks.tasks.iter().find(|task| task.chunk == label)
    }

    /// Solution of a task.
    pub fn solution(&self, label: &str) -> Option<&str> {
        self.solutions
            .iter()
            .find(|(known, _)| known == label)
            .map(|(_, code)| code.as_str())
    }

    /// Renders the texts between the cells. The first value contains the HTML of each text.
    pub fn render(&self) -> (Vec<String>, Rendered) {
        let (html, mut rendered) = render_series(self.worksheet.texts(), &|path| path.to_owned());
        for text in self.worksheet.texts() {
            for found in UNDOTTED.find_iter(text) {
                rendered.problems.push(Problem {
                    code: IssueCode::Passage,
                    message: format!(
                        "In practice.Rmd, a dot precedes each identifier, as in {{.C3}}: {}",
                        found.as_str()
                    ),
                });
            }
            for found in OTHER_BLOCK.captures_iter(text) {
                rendered.problems.push(Problem {
                    code: IssueCode::Block,
                    message: format!(
                        "practice.Rmd can only contain blocks of the types check and skip: {}",
                        &found[1]
                    ),
                });
            }
        }
        for image in std::mem::take(&mut rendered.images) {
            rendered.problems.push(Problem {
                code: IssueCode::Image,
                message: format!(
                    "practice.Rmd cannot contain images; its code draws the plots: {image}"
                ),
            });
        }
        (html, rendered)
    }

    /// The document with the learner's code, ready for `RStudio`.
    pub fn document_of(&self, workbook: &Workbook) -> String {
        rewrite(&with_public_links(&self.source), &|label| {
            let step = self.worksheet.step(label)?;
            let text = workbook.text(step);
            let complete = step.kind == StepKind::Task && !has_blank(text);
            Some((text.to_owned(), complete))
        })
    }
}
