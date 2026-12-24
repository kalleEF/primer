//! Exchange with the R process that runs the code of a practice.

use super::tasks::Calculated;
use super::worksheet::{StepKind, Worksheet};
use serde::Deserialize;
use std::collections::BTreeMap;
use std::path::PathBuf;

/// Script that R runs. It carries out the commands of [`Command`] and answers with [`Report`].
pub const RUNNER: &str = include_str!("runner.R");

/// Oldest version of R that the script supports.
const OLDEST_VERSION: (u32, u32) = (4, 1);

/// Start of every line that comes from the script. All other lines were printed by programs that R
/// has called.
const MARKER: &str = "@primer ";

/// Message of the script.
#[derive(Debug, Clone, PartialEq, Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum Report {
    /// R waits for commands.
    Ready {
        /// Version of R.
        version: String,
        /// Folder of the installation.
        home: String,
    },
    /// Printed text.
    Text {
        /// The text.
        text: String,
    },
    /// Output of `message()`.
    Message {
        /// The text.
        text: String,
    },
    /// A warning.
    Warning {
        /// The text.
        text: String,
    },
    /// The error that stopped the code.
    Error {
        /// The text.
        text: String,
    },
    /// A finished plot.
    Plot {
        /// Name of the file in the exchange folder.
        file: String,
    },
    /// Results of the expressions of a task.
    Values {
        /// One result for each expression.
        values: Vec<Calculated>,
    },
    /// Installed versions of the packages that were asked for.
    Packages {
        /// Version for each package, or `None` if it is missing.
        versions: BTreeMap<String, Option<String>>,
    },
    /// The command is complete.
    Done {
        /// Whether the code ran without an error.
        ok: bool,
    },
}

/// Reads a line. Text of other programs becomes a text report.
pub fn read_report(line: &str) -> Report {
    line.strip_prefix(MARKER)
        .and_then(|json| serde_json::from_str(json).ok())
        .unwrap_or_else(|| Report::Text {
            text: format!("{line}\n"),
        })
}

/// Command to the script.
#[derive(Debug, Clone, PartialEq)]
pub enum Command<'a> {
    /// Runs the code file of a cell.
    Run {
        /// Label of the cell.
        cell: &'a str,
        /// Width of plots in inches.
        width: f64,
        /// Height of plots in inches.
        height: f64,
    },
    /// Calculates the expressions in the value file of a cell.
    Values(&'a str),
    /// Asks for the versions of packages.
    Packages(&'a [String]),
    /// Installs packages from CRAN.
    Install(&'a [String]),
}

impl Command<'_> {
    /// Line that is written to the script.
    pub fn line(&self) -> String {
        match self {
            Self::Run {
                cell,
                width,
                height,
            } => format!("run {cell} {width} {height}\n"),
            Self::Values(cell) => format!("values {cell}\n"),
            Self::Packages(names) => format!("packages {}\n", names.join(",")),
            Self::Install(names) => format!("install {}\n", names.join(",")),
        }
    }
}

/// Whether the version of R is recent enough.
pub fn is_supported(version: &str) -> bool {
    let mut numbers = version.split('.').map(|number| number.parse().unwrap_or(0));
    let mut next = || numbers.next().unwrap_or(0);
    (next(), next()) >= OLDEST_VERSION
}

/// Name of the program file.
pub fn program_name(windows: bool) -> &'static str {
    if windows { "Rscript.exe" } else { "Rscript" }
}

/// Folders that contain R installations on Windows, one folder for each version.
pub fn installation_folders(variable: impl Fn(&str) -> Option<String>) -> Vec<PathBuf> {
    [
        ("ProgramFiles", "R"),
        ("ProgramW6432", "R"),
        ("LOCALAPPDATA", r"Programs\R"),
    ]
    .into_iter()
    .filter_map(|(name, folder)| Some(PathBuf::from(variable(name)?).join(folder)))
    .collect()
}

/// Sorts installations such as `C:\Program Files\R\R-4.5.2`, the newest version first.
pub fn newest_first(mut installations: Vec<PathBuf>) -> Vec<PathBuf> {
    let version = |path: &PathBuf| -> Vec<u32> {
        path.file_name()
            .map(|name| name.to_string_lossy().into_owned())
            .unwrap_or_default()
            .split(|character: char| !character.is_ascii_digit())
            .filter_map(|number| number.parse().ok())
            .collect()
    };
    installations.sort_by_key(|path| std::cmp::Reverse(version(path)));
    installations
}

/// Steps that have run in the current R session, with the code they had.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Trace {
    steps: Vec<(String, String)>,
}

impl Trace {
    /// Notes that a worked step has run. Results of later steps may rest on an older state now, so
    /// these steps count as not run.
    pub fn note(&mut self, worksheet: &Worksheet, label: &str, code: &str) {
        self.forget_from(worksheet, label);
        self.steps.push((label.to_owned(), code.to_owned()));
    }

    /// Forgets a step and all later ones.
    pub fn forget_from(&mut self, worksheet: &Worksheet, label: &str) {
        let position = |label: &str| worksheet.steps().position(|step| step.label == label);
        let limit = position(label);
        self.steps.retain(|(known, _)| position(known) < limit);
    }

    /// Steps that have to run, in order: all worked steps before the wanted one, starting with the
    /// first that is new or was changed, and then the wanted step itself.
    pub fn plan(
        &self,
        worksheet: &Worksheet,
        code: &dyn Fn(&str) -> String,
        wanted: &str,
    ) -> Vec<String> {
        let mut plan: Vec<String> = Vec::new();
        for step in worksheet
            .steps()
            .take_while(|step| step.label != wanted)
            .filter(|step| step.kind == StepKind::Worked)
        {
            let known = self
                .steps
                .iter()
                .any(|(label, ran)| *label == step.label && *ran == code(&step.label));
            if !plan.is_empty() || !known {
                plan.push(step.label.clone());
            }
        }
        plan.push(wanted.to_owned());
        plan
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sheet() -> Worksheet {
        let chunk = |label: &str, options: &str| {
            format!("```{{r {label}{options}}}\n# A\n{label} <- 1\n```\n")
        };
        let source = [
            chunk("a", ""),
            chunk("b", ""),
            chunk("t", ", exercise=TRUE, eval=FALSE"),
            chunk("c", ""),
            chunk("own", ", own_data=TRUE, eval=FALSE"),
        ]
        .concat();
        Worksheet::parse(&format!("---\ntitle: T\n---\n{source}")).0
    }

    #[test]
    fn reports_are_read() {
        assert_eq!(
            read_report(r#"@primer {"type":"ready","version":"4.5.2","home":"C:/R"}"#),
            Report::Ready {
                version: "4.5.2".into(),
                home: "C:/R".into()
            }
        );
        assert_eq!(
            read_report(r#"@primer {"type":"text","text":"\u00e4 \"q\"\n"}"#),
            Report::Text {
                text: "ä \"q\"\n".into()
            }
        );
        assert_eq!(
            read_report(r#"@primer {"type":"packages","versions":{"a":"1.0","b":null}}"#),
            Report::Packages {
                versions: BTreeMap::from([("a".into(), Some("1.0".into())), ("b".into(), None)])
            }
        );
        assert_eq!(
            read_report("trying URL"),
            Report::Text {
                text: "trying URL\n".into()
            }
        );
    }

    #[test]
    fn commands_are_single_lines() {
        let names = ["data.table".to_owned(), "rineq".to_owned()];
        let run = Command::Run {
            cell: "load-data",
            width: 7.0,
            height: 4.3,
        };
        assert_eq!(run.line(), "run load-data 7 4.3\n");
        assert_eq!(
            Command::Install(&names).line(),
            "install data.table,rineq\n"
        );
    }

    #[test]
    fn versions_are_compared_by_number() {
        assert!(is_supported("4.10.0") && is_supported("5.0.0") && is_supported("4.1.0"));
        assert!(!is_supported("4.0.5") && !is_supported("3.6.3") && !is_supported(""));
        let paths = ["R-4.9.1", "R-4.10.0", "R-4.5.2", "library"].map(PathBuf::from);
        assert_eq!(newest_first(paths.to_vec())[0], PathBuf::from("R-4.10.0"));
    }

    #[test]
    fn earlier_steps_run_when_they_are_needed() {
        let sheet = sheet();
        let original = |label: &str| sheet.step(label).expect("known").code.clone();
        let mut trace = Trace::default();
        assert_eq!(trace.plan(&sheet, &original, "c"), ["a", "b", "c"]);
        trace.note(&sheet, "a", &original("a"));
        trace.note(&sheet, "b", &original("b"));
        assert_eq!(trace.plan(&sheet, &original, "t"), ["t"]);
        assert_eq!(trace.plan(&sheet, &original, "own"), ["c", "own"]);
        assert_eq!(trace.plan(&sheet, &original, "a"), ["a"]);

        // A change in the first step affects everything after it.
        let changed = |label: &str| {
            if label == "a" {
                "a <- 2".to_owned()
            } else {
                original(label)
            }
        };
        assert_eq!(trace.plan(&sheet, &changed, "t"), ["a", "b", "t"]);

        // Running the first step again makes the second one outdated.
        trace.note(&sheet, "a", &original("a"));
        assert_eq!(trace.plan(&sheet, &original, "t"), ["b", "t"]);
    }
}
