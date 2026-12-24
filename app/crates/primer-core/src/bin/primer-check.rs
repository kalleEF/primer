//! Checks package folders from the command line: `primer-check [--draft] <folder>…`

use primer_core::Issue;
use primer_core::package::{Stage, validate_folder};
use std::path::Path;
use std::process::ExitCode;

fn main() -> ExitCode {
    let mut stage = Stage::Sealed;
    let mut folders = Vec::new();
    for argument in std::env::args().skip(1) {
        match argument.as_str() {
            "--draft" => stage = Stage::Draft,
            _ => folders.push(argument),
        }
    }
    if folders.is_empty() {
        eprintln!("Usage: primer-check [--draft] <package folder>…");
        return ExitCode::from(2);
    }

    let mut failed = false;
    for folder in folders {
        let issues = validate_folder(Path::new(&folder), stage);
        let count = issues.len();
        if issues.is_empty() {
            println!("{folder}: valid");
        } else if issues.iter().all(Issue::is_lock) {
            println!("{folder}: locked, {count} important sources are missing");
        } else {
            failed = true;
            println!("{folder}: {count} problems");
        }
        for issue in issues {
            println!("  {issue}");
        }
    }
    if failed {
        ExitCode::FAILURE
    } else {
        ExitCode::SUCCESS
    }
}
