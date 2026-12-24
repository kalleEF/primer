//! Tests of the library: reading folders and importing ZIP files.

use primer_core::library::{self, ImportError, Origin};
use std::fs::{self, File};
use std::io::Write;
use std::path::{Path, PathBuf};
use tempfile::TempDir;
use zip::ZipWriter;
use zip::write::SimpleFileOptions;

fn example() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../fixtures/valid/arithmetic-mean")
}

/// Paths and contents of files.
type Files = Vec<(String, Vec<u8>)>;

/// All files of the example with their paths.
fn files() -> Files {
    fn collect(folder: &Path, prefix: &str, out: &mut Files) {
        for entry in fs::read_dir(folder).expect("readable").flatten() {
            let name = format!("{prefix}{}", entry.file_name().to_string_lossy());
            if entry.path().is_dir() {
                collect(&entry.path(), &format!("{name}/"), out);
            } else {
                out.push((name, fs::read(entry.path()).expect("readable")));
            }
        }
    }
    let mut out = Vec::new();
    collect(&example(), "", &mut out);
    out
}

fn write_package(target: &Path, version: &str) {
    for (name, content) in files() {
        let path = target.join("arithmetic-mean").join(&name);
        fs::create_dir_all(path.parent().expect("folder")).expect("writable");
        let content = if name == "package.json" {
            String::from_utf8(content)
                .expect("text")
                .replace(
                    "\"version\": \"1.0.0\"",
                    &format!("\"version\": \"{version}\""),
                )
                .into_bytes()
        } else {
            content
        };
        fs::write(path, content).expect("writable");
    }
}

fn write_zip(folder: &TempDir, entries: &[(String, Vec<u8>)]) -> PathBuf {
    let path = folder.path().join("package.zip");
    let mut archive = ZipWriter::new(File::create(&path).expect("writable"));
    for (name, content) in entries {
        archive
            .start_file(name.as_str(), SimpleFileOptions::default())
            .expect("entry");
        archive.write_all(content).expect("content");
    }
    archive.finish().expect("complete");
    path
}

fn in_folder(prefix: &str) -> Files {
    files()
        .into_iter()
        .map(|(name, content)| (format!("{prefix}{name}"), content))
        .collect()
}

#[test]
fn the_higher_version_is_used() {
    let folder = tempfile::tempdir().expect("temporary folder");
    let (library, imported) = (
        folder.path().join("library"),
        folder.path().join("imported"),
    );
    assert!(library::scan(&library, &imported).is_empty());

    write_package(&library.join("packages"), "1.2.0");
    write_package(&imported, "1.10.0");
    let entries = library::scan(&library, &imported);
    assert_eq!(entries.len(), 1);
    assert_eq!(entries[0].origin, Origin::Imported);

    write_package(&library.join("packages"), "1.10.0");
    assert_eq!(library::scan(&library, &imported)[0].origin, Origin::GitHub);
}

#[test]
fn damaged_packages_stay_visible() {
    let folder = tempfile::tempdir().expect("temporary folder");
    write_package(&folder.path().join("packages"), "1.0.0");
    fs::remove_file(folder.path().join("packages/arithmetic-mean/quiz.json")).expect("removable");
    fs::create_dir_all(folder.path().join("packages/Not a package")).expect("writable");
    let entries = library::scan(folder.path(), &folder.path().join("imported"));
    assert_eq!(entries.len(), 1);
    assert!(entries[0].package.is_err());
}

#[test]
fn zip_files_with_and_without_folder_are_imported() {
    for prefix in ["", "arithmetic-mean/", "download/arithmetic-mean/"] {
        let folder = tempfile::tempdir().expect("temporary folder");
        let imported = folder.path().join("imported");
        let archive = write_zip(&folder, &in_folder(prefix));
        for _ in 0..2 {
            // The second import replaces the first.
            assert_eq!(
                library::import_zip(&archive, &imported).expect("importable"),
                "arithmetic-mean"
            );
        }
        let names: Vec<String> = fs::read_dir(&imported)
            .expect("readable")
            .flatten()
            .map(|entry| entry.file_name().to_string_lossy().into_owned())
            .collect();
        assert_eq!(names, ["arithmetic-mean"], "no temporary folders remain");
        assert!(library::scan(folder.path(), &imported)[0].package.is_ok());
    }
}

#[test]
fn files_of_the_operating_system_are_skipped() {
    let folder = tempfile::tempdir().expect("temporary folder");
    let mut entries = in_folder("arithmetic-mean/");
    entries.push(("__MACOSX/arithmetic-mean/._package.json".into(), vec![0]));
    entries.push(("arithmetic-mean/desktop.ini".into(), vec![0]));
    let archive = write_zip(&folder, &entries);
    assert!(library::import_zip(&archive, &folder.path().join("imported")).is_ok());
}

#[test]
fn dangerous_or_unsuitable_zip_files_are_rejected() {
    let reject = |change: &dyn Fn(&mut Files)| {
        let folder = tempfile::tempdir().expect("temporary folder");
        let imported = folder.path().join("imported");
        let mut entries = in_folder("arithmetic-mean/");
        change(&mut entries);
        let archive = write_zip(&folder, &entries);
        let error = library::import_zip(&archive, &imported).expect_err("has to be rejected");
        assert!(!folder.path().join("evil.txt").exists());
        assert!(library::scan(folder.path(), &imported).is_empty());
        error
    };

    let outside = reject(&|entries| entries.push(("../evil.txt".into(), b"x".to_vec())));
    assert!(matches!(outside, ImportError::Path(_)), "{outside}");
    let foreign =
        reject(&|entries| entries.push(("arithmetic-mean/run.exe".into(), b"x".to_vec())));
    assert!(matches!(foreign, ImportError::Path(_)), "{foreign}");
    let two = reject(&|entries| entries.extend(in_folder("second/")));
    assert!(matches!(two, ImportError::PackageCount(2)), "{two}");
    let none = reject(&|entries| entries.retain(|(name, _)| !name.ends_with("package.json")));
    assert!(matches!(none, ImportError::PackageCount(0)), "{none}");
    let large = reject(&|entries| {
        entries.push((
            "arithmetic-mean/figures/big.svg".into(),
            vec![b'x'; 1024 * 1024 + 1],
        ));
    });
    assert!(matches!(large, ImportError::Size), "{large}");
    let damaged = reject(&|entries| entries.retain(|(name, _)| !name.ends_with("quiz.json")));
    assert!(matches!(damaged, ImportError::Invalid(_)), "{damaged}");
}

#[test]
fn a_file_that_is_no_zip_is_rejected() {
    let folder = tempfile::tempdir().expect("temporary folder");
    let path = folder.path().join("package.zip");
    fs::write(&path, "text").expect("writable");
    let error = library::import_zip(&path, &folder.path().join("imported"));
    assert!(matches!(error, Err(ImportError::Archive(_))));
}
