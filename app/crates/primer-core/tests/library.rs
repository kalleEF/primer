//! Tests of the library: reading folders and importing ZIP files.

use primer_core::Package;
use primer_core::library::{self, Entry, ImportError, Origin, Shelves};
use primer_core::package::Release;
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::fmt::Write as _;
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

#[test]
fn a_package_can_come_from_memory() {
    let from_folder = Package::load(&example()).expect("readable");
    let content = files().into_iter().collect();
    let package = Package::from_files("arithmetic-mean", content).expect("readable");
    assert_eq!(package.content, from_folder.content);
    assert!(package.release().is_open());
    let name = "practice/data/visits.csv";
    let read = |package: &Package| package.read(name).expect("part of the package");
    assert_eq!(read(&package), read(&from_folder));
    assert!(package.read("practice/data/other.csv").is_err());

    let other_name = Package::from_files("other", files().into_iter().collect());
    assert!(other_name.is_err(), "the name has to be the identifier");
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

fn change_json(path: &Path, change: impl FnOnce(&mut Value)) {
    let mut value: Value =
        serde_json::from_slice(&fs::read(path).expect("readable")).expect("JSON");
    change(&mut value);
    fs::write(path, value.to_string()).expect("writable");
}

/// Writes the example with another version number, approved and sealed.
fn release(target: &Path, version: &str) {
    write_package(target, version);
    let folder = target.join("arithmetic-mean");
    let content = Package::load(&folder).expect("readable").content;
    change_json(&folder.join("reviews.json"), |reviews| {
        for reviewer in reviews["reviewers"].as_array_mut().expect("list") {
            reviewer["content"] = content.clone().into();
        }
    });
    change_json(&folder.join("seal.json"), |seal| {
        for (name, checksum) in seal["files"].as_object_mut().expect("object") {
            let digest = Sha256::digest(fs::read(folder.join(name)).expect("readable"));
            let mut text = String::new();
            for byte in digest {
                write!(text, "{byte:02x}").expect("a string takes everything");
            }
            *checksum = text.into();
        }
    });
    let package = Package::load(&folder).expect("readable");
    assert!(package.release().is_open(), "{:?}", package.release());
}

/// Writes the example with another version number, waiting for an important text.
fn prepare(target: &Path, version: &str) {
    write_package(target, version);
    change_json(&target.join("arithmetic-mean/sources.json"), |sources| {
        sources["sources"][3]["key"] = true.into();
    });
}

fn shelves(folder: &TempDir) -> Shelves {
    Shelves {
        library: folder.path().join("library"),
        kept: folder.path().join("kept"),
        imported: folder.path().join("imported"),
    }
}

fn version(entry: &Entry) -> &str {
    &entry.card.as_ref().expect("readable").version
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
    let shelves = shelves(&folder);
    assert!(library::scan(&shelves).is_empty());

    write_package(&shelves.library.join("packages"), "1.2.0");
    write_package(&shelves.imported, "1.10.0");
    let entries = library::scan(&shelves);
    assert_eq!(entries.len(), 1);
    assert_eq!(entries[0].origin, Origin::Imported);

    write_package(&shelves.library.join("packages"), "1.10.0");
    assert_eq!(library::scan(&shelves)[0].origin, Origin::GitHub);
}

#[test]
fn a_released_version_stays_open_while_a_newer_one_is_prepared() {
    let folder = tempfile::tempdir().expect("temporary folder");
    let shelves = shelves(&folder);
    let packages = shelves.library.join("packages");
    release(&packages, "1.0.0");
    library::keep_released(&shelves).expect("writable");
    let entries = library::scan(&shelves);
    assert_eq!(
        (version(&entries[0]), &entries[0].upcoming),
        ("1.0.0", &None)
    );

    // GitHub delivers the next version, which waits for a text
    fs::remove_dir_all(&packages).expect("removable");
    prepare(&packages, "1.1.0");
    library::drop_superseded(&shelves).expect("removable");
    let entries = library::scan(&shelves);
    assert_eq!(entries.len(), 1);
    assert_eq!(version(&entries[0]), "1.0.0");
    let upcoming = entries[0].upcoming.as_ref().expect("the new version");
    assert_eq!(upcoming.version.as_deref(), Some("1.1.0"));
    assert!(matches!(
        upcoming.release,
        Some(Release::MissingSources { .. })
    ));

    // A version for a later program does not hide the open one either
    change_json(&packages.join("arithmetic-mean/package.json"), |manifest| {
        manifest["format_version"] = 99.into();
    });
    let entries = library::scan(&shelves);
    assert_eq!(version(&entries[0]), "1.0.0");
    let upcoming = entries[0].upcoming.as_ref().expect("the new version");
    assert!(
        upcoming.issues[0]
            .message
            .contains("newer version of Primer")
    );

    // Once the new version is released, it takes the place
    fs::remove_dir_all(&packages).expect("removable");
    release(&packages, "1.1.0");
    library::drop_superseded(&shelves).expect("removable");
    let entries = library::scan(&shelves);
    assert_eq!(
        (version(&entries[0]), &entries[0].upcoming),
        ("1.1.0", &None)
    );
    assert!(!shelves.kept.join("arithmetic-mean").exists());
}

#[test]
fn a_kept_version_leaves_with_its_package() {
    let folder = tempfile::tempdir().expect("temporary folder");
    let shelves = shelves(&folder);
    release(&shelves.library.join("packages"), "1.0.0");
    library::keep_released(&shelves).expect("writable");
    fs::remove_dir_all(shelves.library.join("packages/arithmetic-mean")).expect("removable");
    library::drop_superseded(&shelves).expect("removable");
    assert!(library::scan(&shelves).is_empty());
}

#[test]
fn a_file_that_changes_later_is_not_handed_over() {
    let folder = tempfile::tempdir().expect("temporary folder");
    write_package(folder.path(), "1.0.0");
    let package = Package::load(&folder.path().join("arithmetic-mean")).expect("readable");
    assert!(package.read("toy/index.html").is_ok());
    fs::write(package.folder.join("toy/index.html"), "other").expect("writable");
    assert!(package.read("toy/index.html").is_err());
    fs::write(package.folder.join("figures/new.svg"), "<svg/>").expect("writable");
    assert!(package.read("figures/new.svg").is_err());
}

#[test]
fn damaged_packages_stay_visible() {
    let folder = tempfile::tempdir().expect("temporary folder");
    let shelves = shelves(&folder);
    let packages = shelves.library.join("packages");
    write_package(&packages, "1.0.0");
    fs::remove_file(packages.join("arithmetic-mean/quiz.json")).expect("removable");
    fs::create_dir_all(packages.join("Not a package")).expect("writable");
    let entries = library::scan(&shelves);
    assert_eq!(entries.len(), 1);
    assert!(entries[0].card.is_err());
}

#[test]
fn zip_files_with_and_without_folder_are_imported() {
    for prefix in ["", "arithmetic-mean/", "download/arithmetic-mean/"] {
        let folder = tempfile::tempdir().expect("temporary folder");
        let shelves = shelves(&folder);
        let imported = &shelves.imported;
        let archive = write_zip(&folder, &in_folder(prefix));
        for _ in 0..2 {
            // The second import replaces the first.
            assert_eq!(
                library::import_zip(&archive, imported).expect("importable"),
                "arithmetic-mean"
            );
        }
        let names: Vec<String> = fs::read_dir(imported)
            .expect("readable")
            .flatten()
            .map(|entry| entry.file_name().to_string_lossy().into_owned())
            .collect();
        assert_eq!(names, ["arithmetic-mean"], "no temporary folders remain");
        assert!(library::scan(&shelves)[0].package.is_some());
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
        let shelves = shelves(&folder);
        let mut entries = in_folder("arithmetic-mean/");
        change(&mut entries);
        let archive = write_zip(&folder, &entries);
        let error =
            library::import_zip(&archive, &shelves.imported).expect_err("has to be rejected");
        assert!(!folder.path().join("evil.txt").exists());
        assert!(library::scan(&shelves).is_empty());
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
