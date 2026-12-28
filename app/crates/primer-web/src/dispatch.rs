//! The commands that the interface can call in the browser, by name.

use crate::json;
use crate::r::Browser;
use js_sys::Function;
use primer_commands::commands;
use primer_commands::practice::{Bench, PRACTICE, Update};
use primer_commands::{AppState, Kind, Problem, Result};
use primer_core::package::Part;
use primer_core::quiz::{Answer, Confidence, CriterionResult, Mode};
use primer_core::remarks::Entry;
use primer_core::settings::Settings;
use serde::Serialize;
use serde::de::DeserializeOwned;
use std::collections::BTreeSet;
use uuid::Uuid;
use wasm_bindgen::JsValue;

/// The learner's progress, for the page to save.
#[derive(Serialize)]
struct ProgressFile {
    name: String,
    content: String,
}

fn read<T: DeserializeOwned>(arguments: &str) -> Result<T> {
    serde_json::from_str(arguments).map_err(|error| Problem::new(Kind::Input, error))
}

/// Reads the named arguments and turns the result of the work into JSON.
macro_rules! with {
    ($arguments:expr, $($name:ident: $kind:ty),+ => $work:expr) => {{
        #[derive(serde::Deserialize)]
        struct Arguments {
            $($name: $kind),+
        }
        let Arguments { $($name),+ } = read($arguments)?;
        json(&$work?)
    }};
}

/// Carries out a command.
pub async fn run(
    state: &AppState,
    practice: &Bench<Browser>,
    command: &str,
    arguments: &str,
    report: Option<&Function>,
) -> Result<String> {
    let show = |update: Update| {
        if let Some(report) = report {
            let _ = report.call1(&JsValue::NULL, &json(&update).into());
        }
    };
    Ok(match command {
        "start" => json(&commands::start(state)),
        "take_notices" => json(&state.take_notices()),
        "library" => json(&commands::library(state)?),
        "open_package" => with!(arguments, id: String => commands::open_package(state, &id)),
        "completion" => with!(arguments, id: String => commands::completion(state, &id)),
        "cheat_sheet" => {
            with!(arguments, section: String => commands::cheat_sheet(state, &section))
        }
        "place" => with!(arguments, id: String => commands::place(state, &id)),
        "open_part" => with!(arguments, id: String, part: Part =>
            commands::open_part(state, &id, part)),
        "mark_part" => with!(arguments, id: String, part: Part, done: bool =>
            commands::mark_part(state, &id, part, done)),
        "choose_plan" => with!(arguments, id: String, parts: BTreeSet<Part> =>
            commands::choose_plan(state, &id, parts)),

        "open_session" => with!(arguments, id: String, mode: Mode, fresh: bool =>
            commands::open_session(state, &id, mode, fresh)),
        "open_hint" => with!(arguments, id: String, mode: Mode, question: String =>
            commands::open_hint(state, &id, mode, &question)),
        "save_draft" => with!(arguments,
            id: String, mode: Mode, question: String, text: String, confidence: Option<Confidence> =>
            commands::save_draft(state, &id, mode, &question, text, confidence)),
        "answer" => with!(arguments,
            id: String, mode: Mode, question: String, answer: Answer, confidence: Confidence =>
            commands::answer(state, &id, mode, &question, answer, confidence)),
        "reveal_rubric" => with!(arguments,
            id: String, mode: Mode, question: String, text: String, confidence: Confidence =>
            commands::reveal_rubric(state, &id, mode, &question, &text, confidence)),
        "mark_own_text" => with!(arguments,
            id: String, mode: Mode, question: String, criteria: Vec<CriterionResult> =>
            commands::mark_own_text(state, &id, mode, &question, criteria)),
        "save_recall" => with!(arguments, id: String, text: String, compared: bool =>
            commands::save_recall(state, &id, text, compared)),

        "open_practice" => with!(arguments, id: String => commands::open_practice(state, &id)),
        "save_code" => with!(arguments, id: String, label: String, code: String =>
            commands::save_code(state, &id, &label, &code)),
        "practice_status" => with!(arguments, id: String =>
            practice.status(state, &*state.package(&id)?).await),
        "run_step" => with!(arguments, id: String, label: String, code: String =>
            practice.run_step(state, &id, &label, &code, show).await),
        "stop_step" => json(&state.stop(PRACTICE)),
        "restart_r" => json(&practice.close(state).await),
        "trust_package" => with!(arguments, id: String => commands::trust_package(state, &id)),
        "open_task_hint" => with!(arguments, id: String, label: String =>
            commands::open_task_hint(state, &id, &label)),
        "open_solution" => with!(arguments, id: String, label: String =>
            commands::open_solution(state, &id, &label)),

        "remarks" => json(&state.remarks()?),
        "add_remark" => with!(arguments, entry: Entry => commands::add_remark(state, entry)),
        "delete_remark" => with!(arguments, id: Uuid => commands::delete_remark(state, id)),
        "remarks_message" => with!(arguments, ids: Vec<Uuid> =>
            commands::remarks_message(state, &ids)),
        "note_copied" => with!(arguments, ids: Vec<Uuid> => commands::note_copied(state, &ids)),

        "progress_file" => json(&ProgressFile {
            name: commands::progress_file_name(),
            content: commands::progress_file(state)?,
        }),
        "load_progress" => with!(arguments, text: String =>
            commands::load_progress(state, &text)),
        "save_settings" => with!(arguments, settings: Settings => state.save_settings(settings)),
        _ => {
            return Err(Problem::new(
                Kind::Input,
                format!("The web app has no command {command}."),
            ));
        }
    })
}
