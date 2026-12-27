//! Exchange with the R process that runs the code of a practice.

use super::tasks::Calculated;
use super::worksheet::{StepKind, Worksheet};
use serde::Deserialize;
use std::collections::{BTreeMap, BTreeSet};
use std::path::PathBuf;

/// Script that R runs. It carries out the commands of [`Command`] and answers with [`Report`].
pub const RUNNER: &str = include_str!("runner.R");

/// Oldest version of R that the script supports.
const OLDEST_VERSION: (u32, u32) = (4, 1);

/// Start of every line that comes from the script. All other lines were printed by programs that R
/// has called.
pub(super) const MARKER: &str = "@primer ";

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
    /// Printed text up to this position in its file comes before the next report.
    Printed {
        /// Number of bytes.
        size: u64,
    },
    /// Text of a program that R has started, or text that the code printed past the file.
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
        /// Whether the code changed something in the common workspace that was there before.
        touched: bool,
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
        /// Whether the objects of the cell stay out of the common workspace.
        own_area: bool,
        /// Whether the code is the one of the package. The learner's own code may do more.
        delivered: bool,
        /// Name of the file for printed text.
        text: &'a str,
    },
    /// Calculates the expressions in the value file of the cell that ran last.
    Values(&'a str),
    /// Asks for the versions of packages.
    Packages(&'a [String]),
    /// Installs packages from CRAN.
    Install {
        /// Names of the packages.
        packages: &'a [String],
        /// Name of the file for printed text.
        text: &'a str,
    },
}

impl Command<'_> {
    /// Line that is written to the script.
    pub fn line(&self) -> String {
        match self {
            Self::Run {
                cell,
                width,
                height,
                own_area,
                delivered,
                text,
            } => {
                let area = if *own_area { "own" } else { "shared" };
                let origin = if *delivered { "delivered" } else { "changed" };
                format!("run {cell} {width} {height} {area} {origin} {text}\n")
            }
            Self::Values(cell) => format!("values {cell}\n"),
            Self::Packages(names) => format!("packages {}\n", names.join(",")),
            Self::Install { packages, text } => {
                format!("install {} {text}\n", packages.join(","))
            }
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

/// What has run in the current R session.
///
/// Worked steps share a workspace. Tasks and the step for own data have a separate one, so their
/// objects do not get in the way. Such a step can still change a table of an earlier step, because
/// `:=` works in place. R reports this, and the worked steps then run again before anything uses them.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Trace {
    /// Worked steps whose results are in the workspace, in order.
    steps: Vec<Ran>,
    /// Label and code of the steps whose output the learner has on screen.
    shown: BTreeSet<(String, String)>,
}

#[derive(Debug, Clone, PartialEq, Eq)]
struct Ran {
    label: String,
    code: String,
    /// Whether the step changed results of earlier steps.
    touched: bool,
}

impl Trace {
    /// Notes that a step has run without an error.
    pub fn note(&mut self, worksheet: &Worksheet, label: &str, code: &str, touched: bool) {
        self.shown.insert((label.to_owned(), code.to_owned()));
        if worksheet
            .step(label)
            .is_some_and(|step| step.kind == StepKind::Worked)
        {
            // Results of later steps may rest on an older state now
            self.forget_from(worksheet, label);
            self.steps.push(Ran {
                label: label.to_owned(),
                code: code.to_owned(),
                touched,
            });
        } else if touched {
            self.steps.clear();
        }
    }

    /// Notes that a step has failed. What it did before the error is unknown.
    pub fn note_failure(&mut self, worksheet: &Worksheet, label: &str, touched: bool) {
        if touched {
            self.steps.clear();
        } else {
            self.forget_from(worksheet, label);
        }
    }

    /// Whether the output of a step with this code is on screen already.
    pub fn is_shown(&self, label: &str, code: &str) -> bool {
        self.shown.contains(&(label.to_owned(), code.to_owned()))
    }

    /// Forgets a worked step and all later ones.
    fn forget_from(&mut self, worksheet: &Worksheet, label: &str) {
        let limit = position(worksheet, label);
        self.steps
            .retain(|ran| position(worksheet, &ran.label) < limit);
    }

    /// Steps that have to run, in order: all worked steps before the wanted one, starting with the
    /// first that is new or was changed, and then the wanted step itself.
    pub fn plan(
        &self,
        worksheet: &Worksheet,
        code: &dyn Fn(&str) -> String,
        wanted: &str,
    ) -> Vec<String> {
        // If this step or a later one has changed earlier results, the wanted step would find them
        // in another state than the first time
        let limit = position(worksheet, wanted);
        let spoiled = self
            .steps
            .iter()
            .any(|ran| ran.touched && position(worksheet, &ran.label) >= limit);
        let mut plan: Vec<String> = Vec::new();
        for step in worksheet
            .steps()
            .take_while(|step| step.label != wanted)
            .filter(|step| step.kind == StepKind::Worked)
        {
            let known = !spoiled
                && self
                    .steps
                    .iter()
                    .any(|ran| ran.label == step.label && ran.code == code(&step.label));
            if !plan.is_empty() || !known {
                plan.push(step.label.clone());
            }
        }
        plan.push(wanted.to_owned());
        plan
    }
}

fn position(worksheet: &Worksheet, label: &str) -> Option<usize> {
    worksheet.steps().position(|step| step.label == label)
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
            read_report(r#"@primer {"type":"message","text":"\u00e4 \"q\"\n"}"#),
            Report::Message {
                text: "ä \"q\"\n".into()
            }
        );
        assert_eq!(
            read_report(r#"@primer {"type":"printed","size":12}"#),
            Report::Printed { size: 12 }
        );
        assert_eq!(
            read_report(r#"@primer {"type":"done","ok":true,"touched":false}"#),
            Report::Done {
                ok: true,
                touched: false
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
            own_area: true,
            delivered: false,
            text: "printed-1.txt",
        };
        assert_eq!(
            run.line(),
            "run load-data 7 4.3 own changed printed-1.txt\n"
        );
        let install = Command::Install {
            packages: &names,
            text: "printed-2.txt",
        };
        assert_eq!(install.line(), "install data.table,rineq printed-2.txt\n");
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
        trace.note(&sheet, "a", &original("a"), false);
        trace.note(&sheet, "b", &original("b"), false);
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
        trace.note(&sheet, "a", &original("a"), false);
        assert_eq!(trace.plan(&sheet, &original, "t"), ["b", "t"]);
        assert!(trace.is_shown("b", &original("b")) && !trace.is_shown("b", "b <- 2"));
    }

    #[test]
    fn a_changed_workspace_is_built_again() {
        let sheet = sheet();
        let original = |label: &str| sheet.step(label).expect("known").code.clone();
        let fresh = || {
            let mut trace = Trace::default();
            trace.note(&sheet, "a", &original("a"), false);
            trace.note(&sheet, "b", &original("b"), false);
            trace
        };

        // A task leaves the workspace alone, or it changes a table in place.
        let mut trace = fresh();
        trace.note(&sheet, "t", "x", false);
        assert_eq!(trace.plan(&sheet, &original, "t"), ["t"]);
        trace.note(&sheet, "t", "x", true);
        assert_eq!(trace.plan(&sheet, &original, "t"), ["a", "b", "t"]);

        // A worked step that has changed an earlier table must not work on it twice.
        let mut trace = fresh();
        trace.note(&sheet, "c", &original("c"), true);
        assert_eq!(trace.plan(&sheet, &original, "own"), ["own"]);
        assert_eq!(trace.plan(&sheet, &original, "c"), ["a", "b", "c"]);
        assert_eq!(trace.plan(&sheet, &original, "t"), ["a", "b", "t"]);

        let mut trace = fresh();
        trace.note_failure(&sheet, "t", false);
        assert_eq!(trace.plan(&sheet, &original, "c"), ["c"]);
        trace.note_failure(&sheet, "t", true);
        assert_eq!(trace.plan(&sheet, &original, "c"), ["a", "b", "c"]);
        let mut trace = fresh();
        trace.note_failure(&sheet, "b", false);
        assert_eq!(trace.plan(&sheet, &original, "c"), ["b", "c"]);
    }
}
