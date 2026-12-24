//! Checksums that reveal changes to a reviewed or released package.

use super::load::FileMap;
use super::model::SealFile;
use serde::Serialize;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, BTreeSet};
use std::fmt::Write as _;

/// Checksum of every file.
pub(super) type Checksums = BTreeMap<String, String>;

/// Records about the package. They change after the reviewers have judged the content.
const RECORDS: [&str; 3] = ["verification.json", "reviews.json", "seal.json"];

/// Comparison of a package with its seal.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
#[serde(tag = "state", rename_all = "snake_case")]
pub enum Seal {
    /// All files match.
    Intact {
        /// Date of the seal.
        sealed: String,
    },
    /// At least one file differs.
    Changed {
        /// Date of the seal.
        sealed: String,
        /// All differences.
        differences: Vec<SealDifference>,
    },
    /// There is no seal.
    Missing,
}

/// A difference between the files and the seal.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
#[serde(tag = "kind", content = "file", rename_all = "snake_case")]
pub enum SealDifference {
    /// The content of the file has changed.
    Modified(String),
    /// The file is not listed in the seal.
    Added(String),
    /// The file is listed in the seal and missing in the folder.
    Removed(String),
}

impl std::fmt::Display for SealDifference {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Modified(file) => write!(formatter, "{file} was changed after sealing"),
            Self::Added(file) => write!(formatter, "{file} was added after sealing"),
            Self::Removed(file) => write!(formatter, "{file} was removed after sealing"),
        }
    }
}

/// Checksum in lower-case hexadecimal notation.
pub(crate) fn checksum(content: &[u8]) -> String {
    Sha256::digest(content)
        .iter()
        .fold(String::with_capacity(64), |mut text, byte| {
            let _ = write!(text, "{byte:02x}");
            text
        })
}

/// Checksums of all files of a package.
pub(super) fn checksums(files: &FileMap) -> Checksums {
    files
        .iter()
        .map(|(name, content)| (name.clone(), checksum(content)))
        .collect()
}

/// One checksum for everything that the reviewers judge. It is the checksum of the output that
/// `sha256sum` gives for these files in the order of their names.
pub(super) fn content(checksums: &Checksums) -> String {
    let lines: Vec<String> = checksums
        .iter()
        .filter(|(name, _)| !RECORDS.contains(&name.as_str()))
        .map(|(name, checksum)| format!("{checksum}  {name}\n"))
        .collect();
    checksum(lines.concat().as_bytes())
}

/// Compares the files of a package with its seal.
pub(super) fn compare(checksums: &Checksums, seal: Option<&SealFile>) -> Seal {
    let Some(seal) = seal else {
        return Seal::Missing;
    };
    let present: BTreeSet<&str> = checksums
        .keys()
        .map(String::as_str)
        .filter(|name| *name != "seal.json")
        .collect();
    let sealed: BTreeSet<&str> = seal.files.keys().map(String::as_str).collect();

    let mut differences: Vec<SealDifference> = Vec::new();
    for name in present.union(&sealed) {
        match (
            checksums.get(*name).filter(|_| present.contains(name)),
            seal.files.get(*name),
        ) {
            (Some(found), Some(expected)) if *found != expected.to_lowercase() => {
                differences.push(SealDifference::Modified((*name).to_owned()));
            }
            (Some(_), None) => differences.push(SealDifference::Added((*name).to_owned())),
            (None, Some(_)) => differences.push(SealDifference::Removed((*name).to_owned())),
            _ => {}
        }
    }
    if differences.is_empty() {
        Seal::Intact {
            sealed: seal.sealed.clone(),
        }
    } else {
        Seal::Changed {
            sealed: seal.sealed.clone(),
            differences,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn seal(files: &[(&str, &[u8])]) -> SealFile {
        SealFile {
            format: "primer-seal".into(),
            algorithm: "sha256".into(),
            sealed: "2026-12-24".into(),
            files: files
                .iter()
                .map(|(name, text)| ((*name).into(), checksum(text)))
                .collect(),
        }
    }

    fn files(entries: &[(&str, &[u8])]) -> Checksums {
        checksums(
            &entries
                .iter()
                .map(|(name, text)| ((*name).to_owned(), text.to_vec()))
                .collect(),
        )
    }

    #[test]
    fn checksum_matches_the_published_test_value() {
        // Test value from FIPS 180-2, appendix B.1.
        assert_eq!(
            checksum(b"abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
    }

    #[test]
    fn unchanged_files_are_intact() {
        let entries: &[(&str, &[u8])] = &[("a.md", b"one"), ("b.md", b"two")];
        assert_eq!(
            compare(&files(entries), Some(&seal(entries))),
            Seal::Intact {
                sealed: "2026-12-24".into()
            }
        );
    }

    #[test]
    fn every_kind_of_change_is_reported() {
        let before: &[(&str, &[u8])] = &[("a.md", b"one"), ("b.md", b"two")];
        let after: &[(&str, &[u8])] = &[("a.md", b"One"), ("c.md", b"new")];
        let Seal::Changed { differences, .. } = compare(&files(after), Some(&seal(before))) else {
            panic!("the change has to be found");
        };
        assert_eq!(
            differences,
            [
                SealDifference::Modified("a.md".into()),
                SealDifference::Removed("b.md".into()),
                SealDifference::Added("c.md".into()),
            ]
        );
    }

    #[test]
    fn records_do_not_belong_to_the_content() {
        let content_of = |entries: &[(&str, &[u8])]| content(&files(entries));
        let before = content_of(&[("a.md", b"one")]);
        // printf one > a.md; sha256sum a.md | sha256sum
        assert_eq!(
            before,
            "bd97db37603d09a76c49f292d0595c914c11f1b24e3384a3b1b645ae311d5f95"
        );
        assert_eq!(
            before,
            content_of(&[("a.md", b"one"), ("reviews.json", b"{}")])
        );
        assert_ne!(before, content_of(&[("a.md", b"two")]));
        assert_ne!(before, content_of(&[("b.md", b"one")]));
    }

    #[test]
    fn missing_seal_is_reported() {
        assert_eq!(compare(&files(&[("a.md", b"one")]), None), Seal::Missing);
    }
}
