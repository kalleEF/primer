//! Commands that work in the same way in the program and in the web app.

use crate::error::{Kind, Problem, Result};
use crate::state::{AppState, Place};
use crate::views::{
    self, CompletionView, LibraryView, PackageView, PracticeView, SessionView, SheetView, TaskView,
};
use primer_core::Package;
use primer_core::package::Part;
use primer_core::practice::{Attempt, Step};
use primer_core::progress::{self, EventKind};
use primer_core::quiz::{
    self, Answer, AnswerError, Confidence, CriterionResult, Marker, Marking, Mode, Session,
};
use primer_core::remarks::{self, Entry, Remark};
use primer_core::settings::Settings;
use primer_core::tutor::Conversation;
use serde::Serialize;
use std::collections::BTreeSet;
use uuid::Uuid;

impl From<AnswerError> for Problem {
    fn from(error: AnswerError) -> Self {
        Self::new(Kind::Input, error)
    }
}

/// First information for the interface.
#[derive(Debug, Serialize)]
pub struct Start {
    settings: Settings,
    version: &'static str,
    place: Place,
    data_folder: String,
}

/// Returns settings and version.
pub fn start(state: &AppState) -> Start {
    Start {
        settings: state.settings(),
        version: env!("CARGO_PKG_VERSION"),
        place: state.place,
        data_folder: state.data.root().display().to_string(),
    }
}

// Library and packages ----------------------------------------------------------------------------

/// Returns the library.
pub fn library(state: &AppState) -> Result<LibraryView> {
    views::library(state)
}

/// Opens a package.
pub fn open_package(state: &AppState, id: &str) -> Result<PackageView> {
    views::package(state, &*state.package(id)?)
}

/// Says how far a package is on the way to its section of the cheat sheet.
pub fn completion(state: &AppState, id: &str) -> Result<CompletionView> {
    views::completion(state, &*state.package(id)?)
}

/// Returns the cheat sheet of an area.
pub fn cheat_sheet(state: &AppState, area: &str) -> Result<SheetView> {
    views::sheet(state, area)
}

/// Marks a part as done or takes the mark back.
pub fn mark_part(state: &AppState, id: &str, part: Part, done: bool) -> Result<Vec<Part>> {
    let package = state.package(id)?;
    state.note(&package, EventKind::PartMarked { part, done })?;
    Ok(state.history(id)?.parts.into_keys().collect())
}

/// Stores which parts the learner wants to work through. The other parts stay open.
pub fn choose_plan(state: &AppState, id: &str, parts: BTreeSet<Part>) -> Result<BTreeSet<Part>> {
    if parts.is_empty() {
        return Err(Problem::new(Kind::Input, "Choose at least one part."));
    }
    let package = state.package(id)?;
    state.note(
        &package,
        EventKind::PlanChosen {
            parts: parts.clone(),
        },
    )?;
    Ok(parts)
}

// Quiz and refresher ------------------------------------------------------------------------------

/// Name under which the marking of an answer by the tutor is registered.
pub fn marking_name(package: &str) -> String {
    format!("marking/{package}")
}

/// Continues the latest quiz or refresher, or starts a new one. With `fresh`, it always starts a
/// new one.
pub fn open_session(state: &AppState, id: &str, mode: Mode, fresh: bool) -> Result<SessionView> {
    let package = state.package(id)?;
    if !fresh && let Some(session) = state.session(&package, mode)? {
        return Ok(views::session(state, &package, &session));
    }
    // A marking belongs to the earlier session
    state.stop(&marking_name(id));
    let history = state.history(id)?;
    let mut rng = fastrand::Rng::new();
    let questions = match mode {
        Mode::Quiz => quiz::quiz_questions(&package),
        Mode::Refresh => quiz::refresher_questions(&package, &history, &mut rng),
    };
    let session = Session::start(&package, mode, &questions, &mut rng);
    state.save_session(&session)?;
    state.note(
        &package,
        EventKind::SessionStarted {
            session: session.id,
            mode,
        },
    )?;
    if history.has_answers() {
        // The tutor may have discussed the answers of an earlier quiz with the learner
        state.change_conversation(id, Conversation::forget)?;
    }
    Ok(views::session(state, &package, &session))
}

/// Opens the next hint.
pub fn open_hint(state: &AppState, id: &str, mode: Mode, question: &str) -> Result<SessionView> {
    let package = state.package(id)?;
    let session = state.change_session(&package, mode, |session| {
        session.open_hint(&package, question)?;
        Ok(())
    })?;
    Ok(views::session(state, &package, &session))
}

/// Keeps what the learner has entered so far, so that it survives a restart.
pub fn save_draft(
    state: &AppState,
    id: &str,
    mode: Mode,
    question: &str,
    text: String,
    confidence: Option<Confidence>,
) -> Result<()> {
    let package = state.package(id)?;
    state.change_session(&package, mode, |session| {
        Ok(session.keep_draft(question, text, confidence)?)
    })?;
    Ok(())
}

/// Marks the answer to a choice or number question.
pub fn answer(
    state: &AppState,
    id: &str,
    mode: Mode,
    question: &str,
    answer: Answer,
    confidence: Confidence,
) -> Result<SessionView> {
    let package = state.package(id)?;
    let session = state.change_session(&package, mode, |session| {
        session.answer(&package, question, answer, confidence)?;
        Ok(())
    })?;
    complete(state, &package, &session, question)
}

/// Shows rubric and model answer, so that the learner can mark the text. The text is fixed then.
pub fn reveal_rubric(
    state: &AppState,
    id: &str,
    mode: Mode,
    question: &str,
    text: &str,
    confidence: Confidence,
) -> Result<SessionView> {
    let package = state.package(id)?;
    let session = state.change_session(&package, mode, |session| {
        Ok(session.submit_text(&package, question, text, confidence, true)?)
    })?;
    Ok(views::session(state, &package, &session))
}

/// Stores the learner's own marking.
pub fn mark_own_text(
    state: &AppState,
    id: &str,
    mode: Mode,
    question: &str,
    criteria: Vec<CriterionResult>,
) -> Result<SessionView> {
    let package = state.package(id)?;
    let marking = Marking {
        by: Marker::Learner,
        criteria,
        advice: String::new(),
    };
    let session = state.change_session(&package, mode, |session| {
        session.mark_draft(&package, question, marking)?;
        Ok(())
    })?;
    complete(state, &package, &session, question)
}

/// Records an answered question and, after the last one, the result of the session.
pub fn complete(
    state: &AppState,
    package: &Package,
    session: &Session,
    question: &str,
) -> Result<SessionView> {
    let item = session.items.iter().find(|item| item.question == question);
    let item = item.ok_or(AnswerError::UnknownQuestion)?;
    let outcome = item.outcome.as_ref().ok_or(AnswerError::UnknownQuestion)?;
    state.note_all(&[progress::answered(session, question, outcome, item.hints)])?;
    let view = views::session(state, package, session);
    if let Some(summary) = &view.summary {
        state.note(
            package,
            EventKind::SessionFinished {
                session: session.id,
                mode: session.mode,
                score: summary.score,
                total: summary.total,
            },
        )?;
    }
    Ok(view)
}

/// Keeps what the learner remembers at the start of a refresher. With `compared`, the learner sees
/// the goals from now on, and the text goes into the record.
pub fn save_recall(
    state: &AppState,
    id: &str,
    text: String,
    compared: bool,
) -> Result<SessionView> {
    let package = state.package(id)?;
    let mut first = false;
    let session = state.change_session(&package, Mode::Refresh, |session| {
        first = compared && !session.recall.compared;
        session.keep_recall(text, compared);
        Ok(())
    })?;
    let text = session.recall.text.trim().to_owned();
    if first && !text.is_empty() {
        state.note(&package, EventKind::Recalled { text })?;
    }
    Ok(views::session(state, &package, &session))
}

// Practice ----------------------------------------------------------------------------------------

/// Returns the R practice with the learner's code.
pub fn open_practice(state: &AppState, id: &str) -> Result<PracticeView> {
    let package = state.package(id)?;
    Ok(views::practice(&package, &state.workbook(id)?))
}

/// Finds a step of the practice.
pub fn step<'a>(package: &'a Package, label: &str) -> Result<&'a Step> {
    package
        .practice
        .worksheet
        .step(label)
        .ok_or_else(|| Problem::new(Kind::Input, "This step does not exist."))
}

/// Stores the learner's code of a step.
pub fn save_code(state: &AppState, id: &str, label: &str, code: &str) -> Result<()> {
    let package = state.package(id)?;
    let step = step(&package, label)?;
    state.change_workbook(id, |workbook| {
        workbook.write(step, code);
        Ok(())
    })?;
    Ok(())
}

/// Allows the code of an imported package. A changed package has to be allowed again.
pub fn trust_package(state: &AppState, id: &str) -> Result<()> {
    let package = state.package(id)?;
    state.change_workbook(id, |workbook| {
        workbook.trusted = Some(package.content.clone());
        Ok(())
    })?;
    Ok(())
}

/// Changes the state of a task and returns its view. The change receives the number of hints and
/// whether the solution may be opened.
fn change_task(
    state: &AppState,
    id: &str,
    label: &str,
    change: impl FnOnce(&mut Attempt, usize, bool) -> Result<()>,
) -> Result<TaskView> {
    let package = state.package(id)?;
    let step = step(&package, label)?;
    let unknown = || Problem::new(Kind::Input, "This task does not exist.");
    let hints = package
        .practice
        .task(label)
        .ok_or_else(unknown)?
        .hints
        .len();
    let workbook = state.change_workbook(id, |workbook| {
        let allowed = workbook.may_see_solution(label, hints);
        change(workbook.attempt_mut(label), hints, allowed)
    })?;
    views::task(&package, step, &workbook).ok_or_else(unknown)
}

/// Opens the next hint of a task.
pub fn open_task_hint(state: &AppState, id: &str, label: &str) -> Result<TaskView> {
    change_task(state, id, label, |attempt, hints, _| {
        attempt.hints = (attempt.hints + 1).min(hints);
        Ok(())
    })
}

/// Opens the solution of a task. The learner has to try the task first.
pub fn open_solution(state: &AppState, id: &str, label: &str) -> Result<TaskView> {
    change_task(state, id, label, |attempt, _, allowed| {
        if !allowed {
            return Err(Problem::new(
                Kind::Input,
                "Try the task first or open all hints.",
            ));
        }
        attempt.solution = true;
        Ok(())
    })
}

// Remarks -----------------------------------------------------------------------------------------

/// Stores a remark on a passage or a page of a package.
pub fn add_remark(state: &AppState, entry: Entry) -> Result<Vec<Remark>> {
    let package = state.package(&entry.package)?;
    // Remarks are made to be passed on, so they cannot contain the learner's own data.
    if let Some(passage) = &entry.passage
        && state.contains_own_data(&package, passage)?
    {
        return Err(Problem::new(
            Kind::Input,
            "The step with your own data stays on this computer, so its code and output cannot be part of a remark.",
        ));
    }
    let manifest = &package.manifest;
    let remark = Remark::new(&manifest.title, &manifest.version, entry)
        .map_err(|error| Problem::new(Kind::Input, error))?;
    state.change_remarks(|remarks| remarks.push(remark))
}

/// Deletes a remark.
pub fn delete_remark(state: &AppState, id: Uuid) -> Result<Vec<Remark>> {
    state.change_remarks(|remarks| remarks.retain(|remark| remark.id != id))
}

/// Writes the message for Claude with the chosen remarks.
pub fn remarks_message(state: &AppState, ids: &[Uuid]) -> Result<String> {
    let remarks = state.remarks()?;
    let chosen: Vec<&Remark> = remarks
        .iter()
        .filter(|remark| ids.contains(&remark.id))
        .collect();
    Ok(remarks::message(&chosen))
}

/// Notes that the learner has copied the message with these remarks.
pub fn note_copied(state: &AppState, ids: &[Uuid]) -> Result<Vec<Remark>> {
    let now = jiff::Timestamp::now();
    state.change_remarks(|remarks| {
        for remark in remarks.iter_mut().filter(|remark| ids.contains(&remark.id)) {
            remark.copied = Some(now);
        }
    })
}
