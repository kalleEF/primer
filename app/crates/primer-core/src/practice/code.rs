//! Rules for the R code of a package. The code runs on the learner's computer, so it stays within
//! its folder, and it is meant to be read, so it explains itself.
//!
//! The rules catch mistakes and simple tricks. They cannot make foreign code safe, so the script that
//! runs the code also blocks the refused functions.

use regex::Regex;
use std::collections::BTreeMap;
use std::fmt::Write as _;
use std::sync::LazyLock;

/// Longest line in characters.
const LINE_LIMIT: usize = 100;

/// Largest number of lines of code that follow each other without a comment.
const LINES_WITHOUT_COMMENT: usize = 8;

/// Packages that belong to every R installation and need no entry in `tasks.json`.
const BASE_PACKAGES: [&str; 7] = [
    "base",
    "datasets",
    "grDevices",
    "graphics",
    "methods",
    "stats",
    "utils",
];

/// Names that no code of a package may use, each with the reason, and packages. The Python validator
/// reads a copy of this file.
const REFUSED: &str = include_str!("refused.txt");

struct Refused {
    names: BTreeMap<&'static str, &'static str>,
    packages: Vec<&'static str>,
}

static REFUSED_LISTS: LazyLock<Refused> = LazyLock::new(|| {
    let mut lists = Refused {
        names: BTreeMap::new(),
        packages: Vec::new(),
    };
    let mut group = "";
    for line in REFUSED.lines() {
        if let Some(title) = line.strip_suffix(':') {
            group = title;
        } else if group.starts_with("packages") {
            lists.packages.extend(line.split_whitespace());
        } else {
            let reason = group.trim_start_matches("names that ");
            let names = line.split_whitespace().map(|name| (name, reason));
            lists.names.extend(names);
        }
    }
    lists
});

// The patterns work on a text in which every string is replaced by its number.
static NAME: LazyLock<Regex> = LazyLock::new(|| pattern(r"[^\W\d_][\w.]*|\.[^\W\d][\w.]*"));
static LIBRARY: LazyLock<Regex> = LazyLock::new(|| {
    pattern(r#"(?:^|[^\w.])(library|require)\b(?:\s*\(\s*(?:"(\d+)"|([A-Za-z][\w.]*)))?"#)
});
static NAMESPACE: LazyLock<Regex> = LazyLock::new(|| pattern(r"([A-Za-z][\w.]*)\s*:::?"));
static READER: LazyLock<Regex> = LazyLock::new(|| {
    pattern(concat!(
        r"(?:^|[^\w.])(fread|read[._]\w+|readLines|scan)\s*\(",
        r#"(?:\s*((?:file|input|con)\s*=\s*)?(?:"(\d+)"|(my_file)\b))?"#,
    ))
});
static FILE_ARGUMENT: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"(?:^|[^\w.])(?:file|input|con)\s*=(?:[^=]|$)"));
static PROGRAM_ARGUMENT: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"(?:^|[^\w.])cmd\s*=(?:[^=]|$)"));
static RAW_STRING: LazyLock<Regex> = LazyLock::new(|| pattern(r#"(?:^|[^\w.])[rR]["']-*[(\[{]"#));
static PLOT: LazyLock<Regex> = LazyLock::new(|| {
    pattern(concat!(
        r"(?:^|[^\w.])(?:plot|barplot|hist|boxplot|curve|matplot|pie|pairs|image|contour|persp|coplot|",
        r"dotchart|stripchart|mosaicplot|ggplot|qplot)\s*\(",
    ))
});

fn pattern(source: &str) -> Regex {
    Regex::new(source).expect("the pattern is a constant and was tested")
}

/// What the code may use.
#[derive(Debug, Clone, Copy)]
pub struct Allowed<'a> {
    /// Packages from `tasks.json`.
    pub packages: &'a [String],
    /// Paths of the data files, or `None` if the learner names the file.
    pub files: Option<&'a [String]>,
}

/// Whether the code calls a function that starts a plot.
pub fn draws_a_plot(code: &str) -> bool {
    PLOT.is_match(&split(code).0)
}

/// Whether a package reaches beyond R, so that no practice may use it.
pub fn is_refused_package(name: &str) -> bool {
    REFUSED_LISTS.packages.contains(&name)
}

/// Lists what makes the code hard to read.
pub fn style_problems(code: &str) -> Vec<String> {
    let mut problems = Vec::new();
    if !code.trim_start().starts_with('#') {
        problems.push("The code has to begin with a comment.".to_owned());
    }
    if let Some(line) = code.lines().find(|line| line.chars().count() > LINE_LIMIT) {
        let start: String = line.trim_start().chars().take(40).collect();
        problems.push(format!(
            "A line is longer than {LINE_LIMIT} characters: {start}…"
        ));
    }
    if longest_stretch(code) > LINES_WITHOUT_COMMENT {
        problems.push(format!(
            "More than {LINES_WITHOUT_COMMENT} lines of code follow each other without a comment."
        ));
    }
    problems
}

/// Lists everything that reaches beyond the practice or hides what the code does.
pub fn safety_problems(code: &str, allowed: Allowed<'_>) -> Vec<String> {
    let (skeleton, strings) = split(code);
    let mut found = check_names(&skeleton);
    for text in &strings {
        if REFUSED_LISTS.names.contains_key(text.as_str()) {
            found.push(format!(
                "\"{text}\" is the name of a function that the practice does not use."
            ));
        }
        if text.contains("://") {
            let start: String = text.chars().take(60).collect();
            found.push(format!("The code contains an address: {start}"));
        }
    }
    if RAW_STRING.is_match(code) {
        found.push(
            "Raw strings such as r\"(…)\" are hard to check. Use ordinary quotation marks."
                .to_owned(),
        );
    }
    if PROGRAM_ARGUMENT.is_match(&skeleton) {
        found.push("cmd = … starts a program.".to_owned());
    }
    found.extend(check_packages(&skeleton, &strings, allowed.packages));
    found.extend(check_readers(&skeleton, &strings, allowed.files));

    let mut problems: Vec<String> = Vec::new();
    for problem in found {
        if !problems.contains(&problem) {
            problems.push(problem);
        }
    }
    problems
}

/// Finds refused names, also where they are only passed on, as in `lapply("dir", system)`.
fn check_names(skeleton: &str) -> Vec<String> {
    NAME.find_iter(skeleton)
        .filter_map(|name| {
            let reason = REFUSED_LISTS.names.get(name.as_str())?;
            let before = skeleton[..name.start()].trim_end();
            let after = skeleton[name.end()..].trim_start();
            // `x$load` is a column, and `load = 1` names an argument
            let element = before.ends_with(['$', '@']);
            let argument = after.starts_with('=') && !after.starts_with("==");
            (!element && !argument)
                .then(|| format!("{} belongs to the functions that {reason}.", name.as_str()))
        })
        .collect()
}

fn check_packages(skeleton: &str, strings: &[String], packages: &[String]) -> Vec<String> {
    let mut problems = Vec::new();
    let mut named: Vec<String> = NAMESPACE
        .captures_iter(skeleton)
        .map(|found| found[1].to_owned())
        .collect();
    for found in LIBRARY.captures_iter(skeleton) {
        let quoted = found.get(2).and_then(|number| string_at(strings, number));
        match quoted.or(found.get(3).map(|name| name.as_str())) {
            Some(name) if !name.is_empty() => named.push(name.to_owned()),
            _ => problems.push(format!("{} needs the name of a package.", &found[1])),
        }
    }
    problems.extend(named.iter().filter_map(|name| {
        if is_refused_package(name) {
            Some(format!("The package {name} reaches beyond R."))
        } else if packages.contains(name) || BASE_PACKAGES.contains(&name.as_str()) {
            None
        } else {
            Some(format!(
                "The package {name} is missing in the list of packages."
            ))
        }
    }));
    problems
}

/// Functions that read data have to name a file from `data.json` directly.
fn check_readers(skeleton: &str, strings: &[String], files: Option<&[String]>) -> Vec<String> {
    let mut problems = Vec::new();
    let mut arguments = 0;
    for found in READER.captures_iter(skeleton) {
        arguments += usize::from(found.get(2).is_some());
        let path = found.get(3).and_then(|number| string_at(strings, number));
        let known = match (path, files) {
            (Some(path), Some(files)) => files.iter().any(|file| file == path),
            (Some(_), None) => true,
            (None, files) => found.get(4).is_some() && files.is_none(),
        };
        if !known {
            let place = path.map_or_else(
                || "a file that is not named directly".to_owned(),
                |path| format!("\"{path}\""),
            );
            problems.push(format!(
                "{}() reads {place}. Name a file from data.json in quotation marks.",
                &found[1]
            ));
        }
    }
    if FILE_ARGUMENT.find_iter(skeleton).count() > arguments {
        problems
            .push("file = … may only name the data file of a function that reads data.".to_owned());
    }
    problems
}

fn string_at<'a>(strings: &'a [String], number: regex::Match<'_>) -> Option<&'a str> {
    let index: usize = number.as_str().parse().ok()?;
    strings.get(index).map(String::as_str)
}

/// Largest number of lines of code in a row without a comment. Empty lines do not count.
fn longest_stretch(code: &str) -> usize {
    let mut longest = 0;
    let mut current = 0;
    for (line, bare) in code.lines().zip(split(code).0.lines()) {
        if line.trim().is_empty() {
            continue;
        }
        // The skeleton keeps the sign of a comment and drops its text.
        current = if bare.contains('#') { 0 } else { current + 1 };
        longest = longest.max(current);
    }
    longest
}

/// Separates code and strings.
///
/// In the first result, comments have no text, and each string is replaced by its number, as in
/// `fread("0")`. The number of lines stays the same.
fn split(code: &str) -> (String, Vec<String>) {
    let mut out = String::with_capacity(code.len());
    let mut strings: Vec<String> = Vec::new();
    let mut characters = code.chars();
    while let Some(character) = characters.next() {
        match character {
            '#' => {
                out.push('#');
                if characters.by_ref().any(|next| next == '\n') {
                    out.push('\n');
                }
            }
            '"' | '\'' => {
                let mut text = String::new();
                let mut escaped = false;
                for next in characters.by_ref() {
                    if next == character && !escaped {
                        break;
                    }
                    escaped = next == '\\' && !escaped;
                    text.push(next);
                }
                let _ = write!(out, "\"{}\"", strings.len());
                out.extend(text.chars().filter(|&next| next == '\n'));
                strings.push(text);
            }
            // A name in backticks is still a name.
            '`' => {}
            other => out.push(other),
        }
    }
    (out, strings)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn problems(code: &str, allowed: Allowed<'_>) -> Vec<String> {
        [safety_problems(code, allowed), style_problems(code)].concat()
    }

    fn check(code: &str) -> Vec<String> {
        let packages = ["data.table".to_owned()];
        let files = ["data/a.csv".to_owned()];
        problems(
            code,
            Allowed {
                packages: &packages,
                files: Some(&files),
            },
        )
    }

    #[test]
    fn ordinary_code_is_accepted() {
        let code = r#"# Load
library(data.table)
survey <- fread("data/a.csv")  # a "quoted" word and system() in a comment
survey[, label := "download.file(x)"]
survey[, .(mean = stats::weighted.mean(x, w)), by = group]
quantile(survey$x)
"#;
        assert_eq!(check(code), Vec::<String>::new());
    }

    #[test]
    fn dangerous_or_hidden_actions_are_found() {
        for code in [
            "# A\nsystem(\"dir\")",
            "# A\nx <- utils::download.file(\"a\", \"b\")",
            "# A\n`system`(\"dir\")",
            "# A\nunlink (\"x\")",
            "# A\neval(parse(text = y))",
            "# A\nlibrary(survey)",
            "# A\nx <- survey::svymean(y)",
            "# A\nlibrary(\"survey\")",
            "# A\nlibrary(processx)",
            "# A\nfread(cmd = \"dir\")",
            "# A\nx <- pipe(\"dir\")",
            "# A\ndo.call(\"system\", list(\"dir\"))",
            "# A\nlapply(\"dir\", system)",
            "# A\nlapply(\"dir\", \"system\")",
            "# A\ntools::Rcmd(\"check\")",
            "# A\nbase :: system(\"dir\")",
            "# A\naddress <- \"https://example.org/a.csv\"",
            "# A\npath <- \"data/a.csv\"\nfread(path)",
            "# A\ncat(\"x\", file = \"~/.Rprofile\")",
            "# A\nwriteLines(\"x\", \"notes.txt\")",
            "# A\nx <- r\"(\")\"; system(\"dir\") # \"",
            "# A\nfread(\"C:/other.csv\")",
            "# A\nfread(file = 'data/b.csv')",
            "x <- 1",
        ] {
            assert!(!check(code).is_empty(), "{code}");
        }
        for code in [
            "# A\nrequired(x)\nmy.system(1)\nsource_data(2)",
            "# A\nx$load <- 1\nlist(file_name = 1, source = 2)",
            "# A\nfread(file = \"data/a.csv\")\nread.csv('data/a.csv')",
        ] {
            assert_eq!(check(code), Vec::<String>::new(), "{code}");
        }
    }

    #[test]
    fn comments_have_to_accompany_the_code() {
        let lines = |count: usize| format!("# A\n{}", "x <- 1\n".repeat(count));
        assert!(check(&lines(8)).is_empty());
        assert_eq!(check(&lines(9)).len(), 1);
        assert!(
            check(&format!(
                "{}x <- 2  # why\n{}",
                lines(8),
                "x <- 1\n".repeat(8)
            ))
            .is_empty()
        );
        assert_eq!(check(&format!("# A\n{}", "x".repeat(101))).len(), 1);
    }

    #[test]
    fn learners_may_read_their_own_files() {
        let packages = ["data.table".to_owned()];
        let allowed = Allowed {
            packages: &packages,
            files: None,
        };
        assert!(problems("# A\nfread(\"C:/study.csv\")", allowed).is_empty());
        assert!(problems("# A\nfread(my_file)", allowed).is_empty());
        assert!(!problems("# A\nfread(other_file)", allowed).is_empty());
    }
}
