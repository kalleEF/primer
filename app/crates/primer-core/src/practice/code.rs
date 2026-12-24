//! Rules for the R code of a practice. The code runs on the learner's computer, so it stays within
//! its folder, and it is meant to be read, so it explains itself.

use regex::Regex;
use std::sync::LazyLock;

/// Longest line in characters.
const LINE_LIMIT: usize = 100;

/// Largest number of lines of code that follow each other without a comment.
const LINES_WITHOUT_COMMENT: usize = 8;

/// Packages that belong to every R installation and need no entry in `tasks.json`.
const BASE_PACKAGES: [&str; 8] = [
    "base",
    "datasets",
    "grDevices",
    "graphics",
    "methods",
    "stats",
    "tools",
    "utils",
];

/// Functions that reach beyond the folder of the practice or hide what the code does.
static FORBIDDEN: LazyLock<Regex> = LazyLock::new(|| {
    pattern(concat!(
        r"(?:^|[^\w.])((?:install|remove|update)\.packages|download\.file|url|socketConnection|browseURL|",
        r"system2?|shell|shell\.exec|setwd|unlink|file\.(?:remove|rename|copy|create)|dir\.create|",
        r"source|sys\.source|eval|parse|load|readRDS|dyn\.load|library\.dynam|quit|q|Sys\.setenv|sink|",
        r"save\.image)\s*\(",
    ))
});
static LIBRARY: LazyLock<Regex> =
    LazyLock::new(|| pattern(r"(?:^|[^\w.])(?:library|require)\(\s*([A-Za-z][\w.]*)"));
static NAMESPACE: LazyLock<Regex> = LazyLock::new(|| pattern(r"([A-Za-z][\w.]*):::?"));
static FILE: LazyLock<Regex> = LazyLock::new(|| {
    pattern(r#"(?:^|[^\w.])(?:fread|read\.\w+|readLines|scan|file)\(\s*(?:file\s*=\s*)?"([^"]*)""#)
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

/// Lists all violations.
pub fn problems(code: &str, allowed: Allowed<'_>) -> Vec<String> {
    let mut problems = Vec::new();
    let skeleton = skeleton(code);

    for found in FORBIDDEN.captures_iter(&skeleton) {
        problems.push(format!(
            "{}() reaches beyond the folder of the practice or hides what the code does.",
            &found[1]
        ));
    }
    for name in LIBRARY
        .captures_iter(&skeleton)
        .chain(NAMESPACE.captures_iter(&skeleton))
        .map(|found| found.get(1).map_or("", |name| name.as_str()).to_owned())
    {
        let known = allowed.packages.contains(&name) || BASE_PACKAGES.contains(&name.as_str());
        let problem = format!("The package {name} is missing in the list of packages.");
        if !known && !problems.contains(&problem) {
            problems.push(problem);
        }
    }
    if let Some(files) = allowed.files {
        for found in FILE.captures_iter(&without_comments(code)) {
            if !files.iter().any(|file| file == &found[1]) {
                problems.push(format!(
                    "The code reads \"{}\", which data.json does not list.",
                    &found[1]
                ));
            }
        }
    }

    if !code.trim_start().starts_with('#') {
        problems.push("The code has to begin with a comment.".to_owned());
    }
    if let Some(line) = code.lines().find(|line| line.chars().count() > LINE_LIMIT) {
        let start: String = line.trim_start().chars().take(40).collect();
        problems.push(format!(
            "A line is longer than {LINE_LIMIT} characters: {start}…"
        ));
    }
    if longest_stretch(code, &skeleton) > LINES_WITHOUT_COMMENT {
        problems.push(format!(
            "More than {LINES_WITHOUT_COMMENT} lines of code follow each other without a comment."
        ));
    }
    problems
}

/// Largest number of lines of code in a row without a comment. Empty lines do not count.
fn longest_stretch(code: &str, skeleton: &str) -> usize {
    let mut longest = 0;
    let mut current = 0;
    for (line, bare) in code.lines().zip(skeleton.lines()) {
        if line.trim().is_empty() {
            continue;
        }
        // The skeleton keeps the sign of a comment and drops its text.
        current = if bare.contains('#') { 0 } else { current + 1 };
        longest = longest.max(current);
    }
    longest
}

/// The code without the text of comments and strings. The number of lines stays the same.
fn skeleton(code: &str) -> String {
    reduce(code, false)
}

/// The code without the text of comments.
fn without_comments(code: &str) -> String {
    reduce(code, true)
}

fn reduce(code: &str, keep_strings: bool) -> String {
    let mut out = String::with_capacity(code.len());
    let mut characters = code.chars();
    while let Some(character) = characters.next() {
        match character {
            '#' => {
                out.push('#');
                for next in characters.by_ref() {
                    if next == '\n' {
                        out.push('\n');
                        break;
                    }
                }
            }
            '"' | '\'' => {
                out.push('"');
                let mut escaped = false;
                for next in characters.by_ref() {
                    if next == character && !escaped {
                        break;
                    }
                    escaped = next == '\\' && !escaped;
                    if keep_strings || next == '\n' {
                        out.push(next);
                    }
                }
                out.push('"');
            }
            // A name in backticks is still a name.
            '`' => {}
            other => out.push(other),
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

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
            "# A\nfread(\"C:/other.csv\")",
            "# A\nfread(file = 'data/b.csv')",
            "x <- 1",
        ] {
            assert!(!check(code).is_empty(), "{code}");
        }
        assert_eq!(
            check("# A\nrequired(x)\nmy.system(1)\nsource_data(2)"),
            Vec::<String>::new()
        );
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
    }
}
