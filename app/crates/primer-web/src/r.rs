//! R inside the page as the engine of the practices.
//!
//! The page starts R in a thread of its own and hands over the lines that it writes. This module sorts
//! them into printed text and reports.

use js_sys::{Array, Map, Uint8Array};
use primer_commands::practice::{End, Engine, Signal, Started};
use primer_commands::{AppState, Kind, Problem, Result};
use primer_core::Package;
use primer_core::practice::{Command, Console, Line, Piece, Printed, RUNNER, Report};
use std::collections::VecDeque;
use tokio::sync::Notify;
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
extern "C" {
    /// The part of the page that runs R: `web/ui/js/r.js`.
    #[derive(Clone)]
    pub type Machine;

    /// Loads R and the named packages, writes the files into the working folder and starts the script.
    #[wasm_bindgen(method, catch)]
    async fn start(
        this: &Machine,
        packages: Array,
        files: Map,
        script: String,
    ) -> std::result::Result<JsValue, JsValue>;

    /// Whether R can take commands.
    #[wasm_bindgen(method, js_name = isAlive)]
    fn is_alive(this: &Machine) -> bool;

    /// Writes a file into the folder for the exchange with R.
    #[wasm_bindgen(method, catch)]
    async fn put(
        this: &Machine,
        name: String,
        content: String,
    ) -> std::result::Result<JsValue, JsValue>;

    /// Passes a command on to the script.
    #[wasm_bindgen(method)]
    fn send(this: &Machine, command: &str);

    /// Waits for new lines. The result is `null` when R is gone.
    #[wasm_bindgen(method, catch)]
    async fn lines(this: &Machine) -> std::result::Result<JsValue, JsValue>;

    /// Reads a picture in the exchange folder and removes its file.
    #[wasm_bindgen(method, catch)]
    async fn picture(this: &Machine, file: String) -> std::result::Result<JsValue, JsValue>;

    /// Ends R, whatever it is doing.
    #[wasm_bindgen(method)]
    fn end(this: &Machine);
}

/// The running R of the page.
pub struct Browser {
    machine: Machine,
    console: Console,
    /// Lines that have arrived and were not read yet.
    lines: VecDeque<String>,
    /// Text that the running command prints.
    printed: Option<Printed>,
}

impl Engine for Browser {
    type Starter = Machine;

    async fn start(
        machine: &Machine,
        _state: &AppState,
        package: &Package,
        stop: &Notify,
    ) -> std::result::Result<Started<Self>, End> {
        let files = Map::new();
        for file in &package.practice.data.files {
            let content = package.read(&format!("practice/{}", file.file))?;
            let content = Uint8Array::from(content.as_slice());
            files.set(&file.file.as_str().into(), &content);
        }
        let packages = &package.practice.tasks.packages;
        let packages: Array = packages
            .iter()
            .map(|name| JsValue::from_str(name))
            .collect();
        let mut engine = Self {
            machine: machine.clone(),
            console: Console::default(),
            lines: VecDeque::new(),
            printed: None,
        };
        let ready = async {
            engine
                .machine
                .start(packages, files, RUNNER.to_owned())
                .await
                .map_err(|error| End::Failed(Problem::new(Kind::R, message(&error))))?;
            loop {
                match engine.next().await {
                    Signal::Report(Report::Ready { version, home }) => break Ok((version, home)),
                    Signal::Gone => break Err(End::Failed(engine.gone())),
                    Signal::Report(_) | Signal::Look => {}
                }
            }
        };
        let ready = tokio::select! {
            () = stop.notified() => Err(End::Stopped),
            ready = ready => ready,
        };
        match ready {
            Ok((version, home)) => Ok(Started {
                engine,
                version,
                home,
            }),
            Err(end) => {
                engine.end().await;
                Err(end)
            }
        }
    }

    fn is_alive(&mut self) -> bool {
        self.machine.is_alive()
    }

    async fn put(&mut self, name: &str, content: &str) -> Result<()> {
        let done = self.machine.put(name.to_owned(), content.to_owned()).await;
        done.map(|_| ()).map_err(|_| self.gone())
    }

    async fn send(&mut self, command: &Command<'_>) -> Result<()> {
        self.machine.send(command.line().trim_end());
        Ok(())
    }

    /// Text that stands before a report is announced first, so that everything appears in order.
    async fn next(&mut self) -> Signal {
        if self.lines.is_empty() {
            let Ok(lines) = self.machine.lines().await else {
                return Signal::Gone;
            };
            let Ok(lines) = lines.dyn_into::<Array>() else {
                return Signal::Gone;
            };
            self.lines
                .extend(lines.iter().filter_map(|line| line.as_string()));
        }
        let mut has_text = false;
        while let Some(line) = self.lines.pop_front() {
            if has_text && Console::is_report(&line) {
                self.lines.push_front(line);
                break;
            }
            match self.console.read(&line) {
                Line::Report(report) => return Signal::Report(report),
                Line::Text(text) => {
                    has_text = true;
                    if let Some(printed) = &mut self.printed {
                        printed.push(&text);
                    }
                }
            }
        }
        Signal::Look
    }

    fn open_text(&mut self, _name: &str) {
        self.printed = Some(Printed::in_memory());
    }

    fn printed(&mut self, end: Option<u64>) -> Piece {
        self.printed
            .as_mut()
            .and_then(|printed| printed.next(end).ok())
            .unwrap_or_default()
    }

    fn close_text(&mut self) {
        self.printed = None;
    }

    async fn picture(&mut self, file: &str) -> Option<Vec<u8>> {
        let content = self.machine.picture(file.to_owned()).await.ok()?;
        Some(content.dyn_into::<Uint8Array>().ok()?.to_vec())
    }

    fn gone(&self) -> Problem {
        Problem::new(
            Kind::R,
            "R has ended, perhaps because this device has too little memory for the step. The next run starts it again.",
        )
    }

    async fn end(self) {
        self.machine.end();
    }
}

/// Text of an error in JavaScript.
fn message(error: &JsValue) -> String {
    error.dyn_ref::<js_sys::Error>().map_or_else(
        || error.as_string().unwrap_or_default(),
        |error| error.message().into(),
    )
}
