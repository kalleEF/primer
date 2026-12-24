//! Checks package folders from the command line: `primer-check [--no-seal] <folder>…`

use primer_core::package::validate_folder;
use std::path::Path;
use std::process::ExitCode;

fn main() -> ExitCode {
    let mut with_seal = true;
    let mut folders = Vec::new();
    for argument in std::env::args().skip(1) {
        match argument.as_str() {
            "--no-seal" => with_seal = false,
            _ => folders.push(argument),
        }
    }
    if folders.is_empty() {
        eprintln!("Usage: primer-check [--no-seal] <package folder>…");
        return ExitCode::from(2);
    }

    let mut failed = false;
    for folder in folders {
        let issues = validate_folder(Path::new(&folder), with_seal);
        if issues.is_empty() {
            println!("{folder}: valid");
        } else {
            failed = true;
            println!("{folder}: {} problems", issues.len());
            for issue in issues {
                println!("  {issue}");
            }
        }
    }
    if failed {
        ExitCode::FAILURE
    } else {
        ExitCode::SUCCESS
    }
}
