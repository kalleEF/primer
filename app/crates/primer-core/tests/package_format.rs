//! Tests of the Rust validator with the shared examples in `fixtures/`.

use primer_core::package::{Seal, validate_folder};
use primer_core::{IssueCode, Package};
use serde::Deserialize;
use serde_json::Value;
use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};

#[derive(Deserialize)]
struct Shared {
    base: String,
    faults: Vec<Fault>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Fault {
    name: String,
    expect: Vec<String>,
    edits: Vec<Edit>,
    #[serde(default)]
    seal: bool,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Edit {
    file: String,
    write: Option<String>,
    append: Option<String>,
    find: Option<String>,
    replace: Option<String>,
    set: Option<Vec<Value>>,
    value: Option<Value>,
    unset: Option<Vec<Value>>,
    #[serde(default)]
    delete: bool,
    hex: Option<String>,
    repeat: Option<String>,
    times: Option<usize>,
}

fn fixtures() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../fixtures")
}

fn shared() -> Shared {
    let text = fs::read_to_string(fixtures().join("faults.json")).expect("faults.json is readable");
    serde_json::from_str(&text).expect("faults.json is valid")
}

fn copy_folder(from: &Path, to: &Path) {
    fs::create_dir_all(to).expect("folder can be created");
    for entry in fs::read_dir(from).expect("folder is readable").flatten() {
        let target = to.join(entry.file_name());
        if entry.path().is_dir() {
            copy_folder(&entry.path(), &target);
        } else {
            fs::copy(entry.path(), target).expect("file can be copied");
        }
    }
}

fn step<'a>(value: &'a mut Value, key: &Value) -> &'a mut Value {
    match key {
        Value::String(name) => &mut value[name.as_str()],
        Value::Number(index) => {
            &mut value[usize::try_from(index.as_u64().expect("index")).expect("small index")]
        }
        _ => panic!("a path contains names and numbers"),
    }
}

fn apply(folder: &Path, edit: &Edit) {
    let path = folder.join(&edit.file);
    fs::create_dir_all(path.parent().expect("a file has a folder")).expect("folder can be created");
    let read = || fs::read_to_string(&path).expect("file is readable");
    let write = |text: String| fs::write(&path, text).expect("file is writable");
    let json = || serde_json::from_str::<Value>(&read()).expect("valid JSON");

    if edit.delete {
        fs::remove_file(&path).expect("file can be deleted");
    } else if let Some(text) = &edit.write {
        write(text.clone());
    } else if let Some(text) = &edit.append {
        write(read() + text);
    } else if let Some(find) = &edit.find {
        let text = read();
        assert!(text.contains(find), "{find:?} is not in {}", edit.file);
        write(text.replace(find, edit.replace.as_deref().expect("replacement")));
    } else if let Some(hex) = &edit.hex {
        let bytes: Vec<u8> = (0..hex.len())
            .step_by(2)
            .map(|start| u8::from_str_radix(&hex[start..start + 2], 16).expect("hexadecimal"))
            .collect();
        fs::write(&path, bytes).expect("file is writable");
    } else if let Some(text) = &edit.repeat {
        write(text.repeat(edit.times.expect("number of repetitions")));
    } else if let Some(keys) = &edit.set {
        let mut value = json();
        let target = keys.iter().fold(&mut value, step);
        *target = edit.value.clone().expect("new value");
        write(value.to_string());
    } else if let Some(keys) = &edit.unset {
        let mut value = json();
        let (last, parents) = keys.split_last().expect("path");
        let target = parents.iter().fold(&mut value, step);
        match (target, last) {
            (Value::Object(map), Value::String(name)) => {
                map.remove(name).expect("the field exists");
            }
            (Value::Array(entries), Value::Number(index)) => {
                entries
                    .remove(usize::try_from(index.as_u64().expect("index")).expect("small index"));
            }
            _ => panic!("the path does not fit"),
        }
        write(value.to_string());
    }
}

#[test]
fn the_example_is_valid() {
    let folder = fixtures().join(shared().base);
    assert_eq!(validate_folder(&folder, true), []);
    let package = Package::load(&folder).expect("the example can be read");
    assert!(matches!(package.seal, Seal::Intact { .. }));
}

#[test]
fn every_fault_leads_to_the_expected_codes() {
    let shared = shared();
    let base = fixtures().join(&shared.base);
    let mut failures = Vec::new();
    for fault in &shared.faults {
        let workspace = tempfile::tempdir().expect("temporary folder");
        let folder = workspace.path().join("arithmetic-mean");
        copy_folder(&base, &folder);
        for edit in &fault.edits {
            apply(&folder, edit);
        }
        let issues = validate_folder(&folder, fault.seal);
        let found: BTreeSet<&str> = issues.iter().map(|issue| issue.code.as_str()).collect();
        let expected: BTreeSet<&str> = fault.expect.iter().map(String::as_str).collect();
        if found != expected {
            failures.push(format!(
                "{}: expected {expected:?}, found {issues:#?}",
                fault.name
            ));
        }
    }
    assert!(failures.is_empty(), "{}", failures.join("\n\n"));
}

#[test]
fn every_code_is_covered_by_a_fault() {
    let covered: BTreeSet<String> = shared()
        .faults
        .into_iter()
        .flat_map(|fault| fault.expect)
        .collect();
    let missing: Vec<&str> = IssueCode::ALL
        .iter()
        .map(|code| code.as_str())
        .filter(|code| !covered.contains(*code))
        .collect();
    assert!(missing.is_empty(), "no fault for {missing:?}");
}
