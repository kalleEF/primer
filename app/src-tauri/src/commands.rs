//! Commands of the interface.

// Tauri hands over owned values, whether a command needs them or not.
#![expect(
    clippy::needless_pass_by_value,
    reason = "the signatures follow the rules of Tauri"
)]

use crate::error::{Kind, Problem, Result};
use crate::git;
use crate::practice;
use crate::state::AppState;
use crate::tutor::{self, Status, Update};
use crate::views::{
    self, CompletionView, ConversationView, LibraryView, MessageView, PackageView, PracticeView,
    SessionView, SheetView, TaskView,
};
use primer_core::library::import_zip;
use primer_core::package::Part;
use primer_core::practice::{Attempt, Step, StepKind};
use primer_core::progress::{self, EventKind};
use primer_core::quiz::{
    self, Answer, AnswerError, Confidence, CriterionResult, Marker, Marking, Mode, Session,
};
use primer_core::remarks::{self, Entry, Remark};
use primer_core::settings::Settings;
use primer_core::tutor::{Conversation, Situation};
use primer_core::{Package, library as core_library};
use serde::Serialize;
use std::collections::BTreeSet;
use std::path::PathBuf;
use tauri::ipc::Channel;
use tauri::{AppHandle, State, WebviewWindow};
use tauri_plugin_dialog::{DialogExt, FilePath};
use tauri_plugin_opener::OpenerExt;
use uuid::Uuid;

type App<'a> = State<'a, AppState>;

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
    data_folder: String,
}

/// Returns settings and version.
#[tauri::command]
pub fn start(state: App<'_>) -> Start {
    Start {
        settings: state.settings(),
        version: env!("CARGO_PKG_VERSION"),
        data_folder: state.data.root().display().to_string(),
    }
}

/// Shows the window as soon as the interface is ready, which avoids an empty flash.
#[tauri::command]
pub fn show_window(window: WebviewWindow) {
    let _ = window.show();
    let _ = window.set_focus();
}

/// Returns messages that no command could deliver, for example about a damaged file. Each appears
/// once.
#[tauri::command]
pub fn take_notices(state: App<'_>) -> Vec<String> {
    state.take_notices()
}

/// Returns the library.
#[tauri::command]
pub fn library(state: App<'_>) -> Result<LibraryView> {
    views::library(&state)
}

/// Result of an update.
#[derive(Debug, Serialize)]
pub struct LibraryUpdate {
    changed: bool,
    library: LibraryView,
}

/// Fetches new packages from GitHub.
#[tauri::command]
pub async fn update_library(state: App<'_>) -> Result<LibraryUpdate> {
    let changed = git::update(&state).await?;
    Ok(LibraryUpdate {
        changed,
        library: views::library(&state)?,
    })
}

/// Waits for the choice in a dialog. The result is `None` after "Cancel".
async fn chosen(
    receiver: tokio::sync::oneshot::Receiver<Option<FilePath>>,
) -> Result<Option<PathBuf>> {
    match receiver.await.ok().flatten() {
        Some(file) => file
            .into_path()
            .map(Some)
            .map_err(|error| Problem::new(Kind::Input, error)),
        None => Ok(None),
    }
}

/// Lets the learner choose a ZIP file and imports it. The result is `None` after "Cancel".
#[tauri::command]
pub async fn import_package(app: AppHandle, state: App<'_>) -> Result<Option<LibraryView>> {
    let (sender, receiver) = tokio::sync::oneshot::channel();
    app.dialog()
        .file()
        .set_title("Import a package")
        .add_filter("Package", &["zip"])
        .pick_file(move |file| {
            let _ = sender.send(file);
        });
    let Some(path) = chosen(receiver).await? else {
        return Ok(None);
    };
    import_zip(&path, &state.data.shelves().imported).map_err(|error| match error {
        core_library::ImportError::Io(error) => error.into(),
        other => Problem::new(Kind::Package, other),
    })?;
    state.scan();
    views::library(&state).map(Some)
}

/// Opens a package.
#[tauri::command]
pub fn open_package(state: App<'_>, id: String) -> Result<PackageView> {
    views::package(&state, &state.package(&id)?)
}

/// Says how far a package is on the way to its section of the cheat sheet.
#[tauri::command]
pub fn completion(state: App<'_>, id: String) -> Result<CompletionView> {
    views::completion(&state, &state.package(&id)?)
}

/// Returns the cheat sheet of an area.
#[tauri::command]
pub fn cheat_sheet(state: App<'_>, area: String) -> Result<SheetView> {
    views::sheet(&state, &area)
}

/// Marks a part as done or takes the mark back.
#[tauri::command]
pub fn mark_part(state: App<'_>, id: String, part: Part, done: bool) -> Result<Vec<Part>> {
    let package = state.package(&id)?;
    state.note(&package, EventKind::PartMarked { part, done })?;
    Ok(state.history(&id)?.parts.into_keys().collect())
}

/// Stores which parts the learner wants to work through. The other parts stay open.
#[tauri::command]
pub fn choose_plan(state: App<'_>, id: String, parts: BTreeSet<Part>) -> Result<BTreeSet<Part>> {
    if parts.is_empty() {
        return Err(Problem::new(Kind::Input, "Choose at least one part."));
    }
    let package = state.package(&id)?;
    state.note(
        &package,
        EventKind::PlanChosen {
            parts: parts.clone(),
        },
    )?;
    Ok(parts)
}

/// Continues the latest quiz or refresher, or starts a new one. With `fresh`, it always starts a
/// new one.
#[tauri::command]
pub fn open_session(state: App<'_>, id: String, mode: Mode, fresh: bool) -> Result<SessionView> {
    let package = state.package(&id)?;
    if !fresh && let Some(session) = state.session(&package, mode)? {
        return Ok(views::session(&package, &session));
    }
    // A marking belongs to the earlier session
    tutor::stop_marking(&state, &id);
    let history = state.history(&id)?;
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
        state.change_conversation(&id, Conversation::forget)?;
    }
    Ok(views::session(&package, &session))
}

/// Opens the next hint.
#[tauri::command]
pub fn open_hint(state: App<'_>, id: String, mode: Mode, question: String) -> Result<SessionView> {
    let package = state.package(&id)?;
    let session = state.change_session(&package, mode, |session| {
        session.open_hint(&package, &question)?;
        Ok(())
    })?;
    Ok(views::session(&package, &session))
}

/// Keeps what the learner has entered so far, so that it survives a restart.
#[tauri::command]
pub fn save_draft(
    state: App<'_>,
    id: String,
    mode: Mode,
    question: String,
    text: String,
    confidence: Option<Confidence>,
) -> Result<()> {
    let package = state.package(&id)?;
    state.change_session(&package, mode, |session| {
        Ok(session.keep_draft(&question, text, confidence)?)
    })?;
    Ok(())
}

/// Marks the answer to a choice or number question.
#[tauri::command]
pub fn answer(
    state: App<'_>,
    id: String,
    mode: Mode,
    question: String,
    answer: Answer,
    confidence: Confidence,
) -> Result<SessionView> {
    let package = state.package(&id)?;
    let session = state.change_session(&package, mode, |session| {
        session.answer(&package, &question, answer, confidence)?;
        Ok(())
    })?;
    complete(&state, &package, &session, &question)
}

/// Lets the tutor mark a text answer. The text stays stored if the tutor cannot be reached or the
/// learner stops the marking.
#[tauri::command]
pub async fn answer_text(
    state: App<'_>,
    id: String,
    mode: Mode,
    question: String,
    text: String,
    confidence: Confidence,
) -> Result<SessionView> {
    let package = state.package(&id)?;
    let submitted = state.change_session(&package, mode, |session| {
        Ok(session.submit_text(&package, &question, &text, confidence, false)?)
    })?;
    let definition = package
        .question(&question)
        .ok_or(AnswerError::UnknownQuestion)?;
    let marking = tutor::mark(&state, &package, definition, &text).await?;

    let mut marked = false;
    let session = state.change_session(&package, mode, |session| {
        // The learner may have started a new quiz in the meantime
        if let Some(marking) = marking
            && session.id == submitted.id
        {
            session.mark_draft(&package, &question, marking)?;
            marked = true;
        }
        Ok(())
    })?;
    if marked {
        complete(&state, &package, &session, &question)
    } else {
        Ok(views::session(&package, &session))
    }
}

/// Stops the running marking of an answer.
#[tauri::command]
pub fn stop_marking(state: App<'_>, id: String) {
    tutor::stop_marking(&state, &id);
}

/// Shows rubric and model answer, so that the learner can mark the text. The text is fixed then.
#[tauri::command]
pub fn reveal_rubric(
    state: App<'_>,
    id: String,
    mode: Mode,
    question: String,
    text: String,
    confidence: Confidence,
) -> Result<SessionView> {
    let package = state.package(&id)?;
    let session = state.change_session(&package, mode, |session| {
        Ok(session.submit_text(&package, &question, &text, confidence, true)?)
    })?;
    Ok(views::session(&package, &session))
}

/// Stores the learner's own marking.
#[tauri::command]
pub fn mark_own_text(
    state: App<'_>,
    id: String,
    mode: Mode,
    question: String,
    criteria: Vec<CriterionResult>,
) -> Result<SessionView> {
    let package = state.package(&id)?;
    let marking = Marking {
        by: Marker::Learner,
        criteria,
        advice: String::new(),
    };
    let session = state.change_session(&package, mode, |session| {
        session.mark_draft(&package, &question, marking)?;
        Ok(())
    })?;
    complete(&state, &package, &session, &question)
}

/// Records an answered question and, after the last one, the result of the session.
fn complete(
    state: &AppState,
    package: &Package,
    session: &Session,
    question: &str,
) -> Result<SessionView> {
    let item = session.items.iter().find(|item| item.question == question);
    let item = item.ok_or(AnswerError::UnknownQuestion)?;
    let outcome = item.outcome.as_ref().ok_or(AnswerError::UnknownQuestion)?;
    state.note_all(&[progress::answered(session, question, outcome, item.hints)])?;
    let view = views::session(package, session);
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
#[tauri::command]
pub fn save_recall(
    state: App<'_>,
    id: String,
    text: String,
    compared: bool,
) -> Result<SessionView> {
    let package = state.package(&id)?;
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
    Ok(views::session(&package, &session))
}

/// Returns the R practice with the learner's code.
#[tauri::command]
pub fn open_practice(state: App<'_>, id: String) -> Result<PracticeView> {
    let package = state.package(&id)?;
    Ok(views::practice(&package, &state.workbook(&id)?))
}

fn step<'a>(package: &'a Package, label: &str) -> Result<&'a Step> {
    package
        .practice
        .worksheet
        .step(label)
        .ok_or_else(|| Problem::new(Kind::Input, "This step does not exist."))
}

/// Stores the learner's code of a step.
#[tauri::command]
pub fn save_code(state: App<'_>, id: String, label: String, code: String) -> Result<()> {
    let package = state.package(&id)?;
    let step = step(&package, &label)?;
    state.change_workbook(&id, |workbook| {
        workbook.write(step, &code);
        Ok(())
    })?;
    Ok(())
}

/// Allows the code of an imported package. A changed package has to be allowed again.
#[tauri::command]
pub fn trust_package(state: App<'_>, id: String) -> Result<()> {
    let package = state.package(&id)?;
    state.change_workbook(&id, |workbook| {
        workbook.trusted = Some(package.content.clone());
        Ok(())
    })?;
    Ok(())
}

/// Starts R for a package and returns its version and the packages that the practice needs.
#[tauri::command]
pub async fn practice_status(state: App<'_>, id: String) -> Result<practice::Status> {
    let package = state.package(&id)?;
    practice::status(&state, &package).await
}

/// Installs the packages that the practice needs and that are missing.
#[tauri::command]
pub async fn install_packages(
    state: App<'_>,
    id: String,
    updates: Channel<practice::Update>,
) -> Result<practice::Status> {
    let package = state.package(&id)?;
    let report = move |update| {
        let _ = updates.send(update);
    };
    practice::install(&state, &package, report).await
}

/// Result of a run with the new state of the task.
#[derive(Debug, Serialize)]
pub struct StepResult {
    #[serde(flatten)]
    outcome: practice::Outcome,
    task: Option<TaskView>,
}

/// Stores the code of a step and runs it. The channel receives the output.
#[tauri::command]
pub async fn run_step(
    state: App<'_>,
    id: String,
    label: String,
    code: String,
    updates: Channel<practice::Update>,
) -> Result<StepResult> {
    let package = state.package(&id)?;
    let step = step(&package, &label)?;
    state.change_workbook(&id, |workbook| {
        workbook.write(step, &code);
        Ok(())
    })?;
    let report = move |update| {
        let _ = updates.send(update);
    };
    let outcome = practice::run(&state, &package, &label, report).await?;
    Ok(StepResult {
        outcome,
        task: views::task(&package, step, &state.workbook(&id)?),
    })
}

/// Stops the running code. R starts again with the next step.
#[tauri::command]
pub fn stop_step(state: App<'_>) {
    state.stop(practice::PRACTICE);
}

/// Ends the R session, so that the next step starts with an empty workspace.
#[tauri::command]
pub async fn restart_r(state: App<'_>) -> Result<()> {
    end_r(&state).await;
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
#[tauri::command]
pub fn open_task_hint(state: App<'_>, id: String, label: String) -> Result<TaskView> {
    change_task(&state, &id, &label, |attempt, hints, _| {
        attempt.hints = (attempt.hints + 1).min(hints);
        Ok(())
    })
}

/// Opens the solution of a task. The learner has to try the task first.
#[tauri::command]
pub fn open_solution(state: App<'_>, id: String, label: String) -> Result<TaskView> {
    change_task(&state, &id, &label, |attempt, _, allowed| {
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

/// Lets the learner choose a folder and saves the practice with the learner's code there. The
/// result is the new folder, or `None` after "Cancel".
#[tauri::command]
pub async fn save_practice(app: AppHandle, state: App<'_>, id: String) -> Result<Option<String>> {
    let package = state.package(&id)?;
    let (sender, receiver) = tokio::sync::oneshot::channel();
    app.dialog()
        .file()
        .set_title("Folder for the copy of the practice")
        .pick_folder(move |folder| {
            let _ = sender.send(folder);
        });
    let Some(parent) = chosen(receiver).await? else {
        return Ok(None);
    };
    let folder = practice::save_copy(&package, &state.workbook(&id)?, &parent)?;
    let text = folder.display().to_string();
    let _ = app.opener().open_path(text.clone(), None::<&str>);
    Ok(Some(text))
}

/// Lets the learner choose a data file and returns its path as R expects it.
#[tauri::command]
pub async fn choose_data_file(app: AppHandle) -> Result<Option<String>> {
    let (sender, receiver) = tokio::sync::oneshot::channel();
    app.dialog()
        .file()
        .set_title("Choose your data file")
        .pick_file(move |file| {
            let _ = sender.send(file);
        });
    let path = chosen(receiver).await?;
    Ok(path.map(|path| path.display().to_string().replace('\\', "/")))
}

/// Finds R and returns its version, for the settings.
#[tauri::command]
pub async fn r_status(state: App<'_>) -> Result<practice::Status> {
    practice::installation(&state).await
}

/// Checks the connection to Claude Code.
#[tauri::command]
pub async fn tutor_status(state: App<'_>) -> Result<Status> {
    tutor::status(&state).await
}

/// Returns the conversation about a package.
#[tauri::command]
pub fn conversation(state: App<'_>, id: String) -> Result<ConversationView> {
    state.package(&id)?;
    Ok(ConversationView::new(&state.conversation(&id)?))
}

/// Sends a message to the tutor. The channel receives the growing reply.
#[tauri::command]
pub async fn ask_tutor(
    state: App<'_>,
    id: String,
    situation: Situation,
    text: String,
    updates: Channel<Update>,
) -> Result<MessageView> {
    if text.trim().is_empty() {
        return Err(Problem::new(Kind::Input, "Please write a question first."));
    }
    let package = state.package(&id)?;
    let own_step = match &situation.step {
        Some(attached) => step(&package, &attached.label)?.kind == StepKind::OwnData,
        None => false,
    };
    let own_lines = match &situation.selection {
        Some(selection) => state.contains_own_data(&package, selection)?,
        None => false,
    };
    if own_step || own_lines {
        return Err(Problem::new(
            Kind::Input,
            "The step with your own data stays on this computer, so its code and output are not sent to the tutor.",
        ));
    }
    let report = move |update| {
        let _ = updates.send(update);
    };
    let reply = tutor::ask(&state, &package, situation, text.trim().to_owned(), report).await?;
    Ok(MessageView::new(&reply))
}

/// Stops the running reply.
#[tauri::command]
pub fn stop_tutor(state: App<'_>, id: String) {
    tutor::stop(&state, &id);
}

/// Deletes the conversation about a package.
#[tauri::command]
pub fn clear_conversation(state: App<'_>, id: String) -> Result<()> {
    state.package(&id)?;
    state.change_conversation(&id, Conversation::clear)
}

/// Returns all remarks.
#[tauri::command]
pub fn remarks(state: App<'_>) -> Result<Vec<Remark>> {
    state.remarks()
}

/// Stores a remark on a passage or a page of a package.
#[tauri::command]
pub fn add_remark(state: App<'_>, entry: Entry) -> Result<Vec<Remark>> {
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
#[tauri::command]
pub fn delete_remark(state: App<'_>, id: Uuid) -> Result<Vec<Remark>> {
    state.change_remarks(|remarks| remarks.retain(|remark| remark.id != id))
}

/// Writes the message for Claude with the chosen remarks.
#[tauri::command]
pub fn remarks_message(state: App<'_>, ids: Vec<Uuid>) -> Result<String> {
    let remarks = state.remarks()?;
    let chosen: Vec<&Remark> = remarks
        .iter()
        .filter(|remark| ids.contains(&remark.id))
        .collect();
    Ok(remarks::message(&chosen))
}

/// Notes that the learner has copied the message with these remarks.
#[tauri::command]
pub fn note_copied(state: App<'_>, ids: Vec<Uuid>) -> Result<Vec<Remark>> {
    let now = jiff::Timestamp::now();
    state.change_remarks(|remarks| {
        for remark in remarks.iter_mut().filter(|remark| ids.contains(&remark.id)) {
            remark.copied = Some(now);
        }
    })
}

/// Stores the settings.
#[tauri::command]
pub async fn save_settings(state: App<'_>, settings: Settings) -> Result<Settings> {
    let before = state.settings().r_path;
    let settings = state.save_settings(settings)?;
    if settings.r_path != before {
        // The next step has to start the other installation.
        end_r(&state).await;
    }
    Ok(settings)
}

async fn end_r(state: &AppState) {
    state.stop(practice::PRACTICE);
    practice::end(&mut *state.practice.lock().await).await;
}

/// Opens an address in the browser. Only encrypted addresses are allowed.
#[tauri::command]
pub fn open_link(app: AppHandle, address: String) -> Result<()> {
    if !address.starts_with("https://") {
        return Err(Problem::new(
            Kind::Input,
            "Only addresses with https:// can be opened.",
        ));
    }
    app.opener()
        .open_url(address, None::<&str>)
        .map_err(|error| Problem::new(Kind::Storage, error))
}

/// Opens the folder with the learner's data.
#[tauri::command]
pub fn open_data_folder(app: AppHandle, state: App<'_>) -> Result<()> {
    std::fs::create_dir_all(state.data.root())?;
    let folder = state.data.root().display().to_string();
    app.opener()
        .open_path(folder, None::<&str>)
        .map_err(|error| Problem::new(Kind::Storage, error))
}
