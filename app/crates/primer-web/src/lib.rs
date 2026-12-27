//! Primer in the browser.
//!
//! The page of the web app calls [`Primer::call`] where the interface of the program calls a command.
//! The rules are the same; only the surroundings differ: the learner's files lie in memory, and the page
//! copies every change into the storage of the browser. R runs inside the page, and there is no tutor.

#![cfg(target_family = "wasm")]

mod dispatch;
mod r;

use base64::Engine as _;
use base64::engine::general_purpose::STANDARD as BASE64;
use js_sys::{Function, Map, Uint8Array};
use primer_commands::practice::{Bench, copy};
use primer_commands::{AppState, Kind, Place, Problem};
use primer_core::Package;
use primer_core::areas::Areas;
use primer_core::files;
use primer_core::library::{Card, Entry};
use primer_core::package::FileMap;
use r::{Browser, Machine};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::io::{Cursor, Write};
use std::path::PathBuf;
use wasm_bindgen::prelude::*;
use zip::ZipWriter;
use zip::write::SimpleFileOptions;

#[wasm_bindgen]
extern "C" {
    #[wasm_bindgen(js_namespace = console, js_name = error)]
    fn log(text: &str);
}

/// Primer for one page.
#[wasm_bindgen]
pub struct Primer {
    state: AppState,
    practice: Bench<Browser>,
}

/// The packages of the site as its index lists them.
#[derive(Deserialize)]
struct Index {
    areas: Areas,
    packages: Vec<Listed>,
}

#[derive(Deserialize)]
struct Listed {
    id: String,
    card: Card,
}

/// All files of a package in one, as the site delivers them.
#[derive(Deserialize)]
struct Bundle {
    /// Texts by path.
    texts: BTreeMap<String, String>,
    /// Pictures by path, in base64.
    #[serde(default)]
    pictures: BTreeMap<String, String>,
}

impl Bundle {
    fn read(text: &str) -> Result<FileMap, Problem> {
        let broken = |error: &dyn std::fmt::Display| {
            Problem::new(
                Kind::Package,
                format!("The package has arrived incomplete: {error}"),
            )
        };
        let bundle: Self = serde_json::from_str(text).map_err(|error| broken(&error))?;
        let mut files: FileMap = bundle
            .texts
            .into_iter()
            .map(|(name, text)| (name, text.into_bytes()))
            .collect();
        for (name, content) in bundle.pictures {
            let content = BASE64.decode(content).map_err(|error| broken(&error))?;
            files.insert(name, content);
        }
        Ok(files)
    }
}

fn package(id: &str, bundle: &str) -> Result<Package, Problem> {
    Package::from_files(id, Bundle::read(bundle)?).map_err(|issues| {
        let first = issues.first().map(ToString::to_string).unwrap_or_default();
        Problem::new(Kind::Package, first)
    })
}

#[wasm_bindgen]
impl Primer {
    /// Starts with the learner's files from earlier visits, by path.
    #[wasm_bindgen(constructor)]
    pub fn new(stored: &Map, machine: Machine) -> Self {
        let mut content = BTreeMap::new();
        stored.for_each(&mut |file, path| {
            if let Some(path) = path.as_string() {
                content.insert(PathBuf::from(path), Uint8Array::new(&file).to_vec());
            }
        });
        files::fill(content);
        // Without this, the console would only say that the core has ended
        std::panic::set_hook(Box::new(|fault| log(&fault.to_string())));
        Self {
            state: AppState::open(PathBuf::new(), Place::Browser),
            practice: Bench::new(machine),
        }
    }

    /// Takes over the index of the site: the cards of all packages, and the roadmap.
    #[wasm_bindgen(js_name = setLibrary)]
    pub fn set_library(&self, index: &str) -> Result<(), JsValue> {
        let index: Index = serde_json::from_str(index)
            .map_err(|error| failure(&Problem::new(Kind::Package, error)))?;
        let entries = index
            .packages
            .into_iter()
            .map(|listed| Entry::listed(listed.id, listed.card))
            .collect();
        self.state.set_library(entries, index.areas);
        Ok(())
    }

    /// Takes over the content of a package that is in the index.
    #[wasm_bindgen(js_name = addPackage)]
    pub fn add_package(&self, id: &str, bundle: &str) -> Result<(), JsValue> {
        let package = package(id, bundle).map_err(|problem| failure(&problem))?;
        self.state.add_content(package);
        Ok(())
    }

    /// Runs a command of the interface. Arguments and result are JSON, and a failure is a problem as
    /// JSON. `report` receives the output of R while it is working.
    pub async fn call(
        &self,
        command: String,
        arguments: String,
        report: Option<Function>,
    ) -> Result<String, JsValue> {
        dispatch::run(
            &self.state,
            &self.practice,
            &command,
            &arguments,
            report.as_ref(),
        )
        .await
        .map_err(|problem| failure(&problem))
    }

    /// The practice with the learner's code as a ZIP file, for `RStudio`.
    #[wasm_bindgen(js_name = practiceCopy)]
    pub fn practice_copy(&self, id: &str) -> Result<Vec<u8>, JsValue> {
        self.zip_practice(id).map_err(|problem| failure(&problem))
    }

    fn zip_practice(&self, id: &str) -> Result<Vec<u8>, Problem> {
        let package = self.state.package(id)?;
        let failed = |error: zip::result::ZipError| Problem::new(Kind::Storage, error);
        let mut archive = ZipWriter::new(Cursor::new(Vec::new()));
        for (name, content) in copy(&package, &self.state.workbook(id)?)? {
            archive
                .start_file(
                    format!("{id}-practice/{name}"),
                    SimpleFileOptions::default(),
                )
                .map_err(failed)?;
            archive.write_all(&content)?;
        }
        Ok(archive.finish().map_err(failed)?.into_inner())
    }

    /// Hands over all files that have changed since the last call: the content by path, or `null` for
    /// a file that no longer exists.
    #[wasm_bindgen(js_name = takeChanges)]
    pub fn take_changes(&self) -> Map {
        let changes = Map::new();
        for (path, content) in files::take_changes() {
            let content = content.map_or(JsValue::NULL, |content| {
                Uint8Array::from(content.as_slice()).into()
            });
            changes.set(&path.to_string_lossy().as_ref().into(), &content);
        }
        changes
    }
}

/// The card of a package for the index of the site. The build asks for it.
#[wasm_bindgen]
pub fn card(id: &str, bundle: &str) -> Result<String, JsValue> {
    let package = package(id, bundle).map_err(|problem| failure(&problem))?;
    Ok(json(&Card::of(&package)))
}

fn json(value: &impl Serialize) -> String {
    serde_json::to_string(value).unwrap_or_default()
}

/// A problem as the page receives it.
fn failure(problem: &Problem) -> JsValue {
    json(problem).into()
}
