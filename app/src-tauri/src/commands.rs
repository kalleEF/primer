//! Commands of the interface.
//!
//! Most of them only pass on what the shared crate does. The rest belongs to the program alone: the
//! tutor, Git, dialogs and the folders of the computer.

// Tauri hands over owned values, whether a command needs them or not.
#![expect(
    clippy::needless_pass_by_value,
    reason = "the signatures follow the rules of Tauri"
)]

use crate::git;
use crate::practice::{self, Practice};
use crate::tutor::{self, Status};
use primer_commands::commands::{self, Start};
use primer_commands::practice::{Status as RStatus, StepResult, Update as RunUpdate};
use primer_commands::tree::PlaceView;
use primer_commands::views::{
    self, CompletionView, ConversationView, LibraryView, MessageView, PackageView, PracticeView,
    SessionView, SheetView, TaskView,
};
use primer_commands::{AppState, Kind, Problem, Result};
use primer_core::library::{ImportError, import_zip};
use primer_core::package::Part;
use primer_core::practice::StepKind;
use primer_core::quiz::{Answer, AnswerError, Confidence, CriterionResult, Mode};
use primer_core::remarks::{Entry, Remark};
use primer_core::settings::Settings;
use primer_core::storage;
use primer_core::tutor::{Conversation, Situation};
use serde::Serialize;
use std::collections::BTreeSet;
use std::path::PathBuf;
use tauri::ipc::Channel;
use tauri::{AppHandle, State, WebviewWindow};
use tauri_plugin_dialog::{DialogExt, FilePath};
use tauri_plugin_opener::OpenerExt;
use uuid::Uuid;

type App<'a> = State<'a, AppState>;

/// Returns settings and version.
#[tauri::command]
pub fn start(state: App<'_>) -> Start {
    commands::start(&state)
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

// Library and packages ----------------------------------------------------------------------------

/// Returns the library.
#[tauri::command]
pub fn library(state: App<'_>) -> Result<LibraryView> {
    commands::library(&state)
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
        library: commands::library(&state)?,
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
        ImportError::Io(error) => error.into(),
        other => Problem::new(Kind::Package, other),
    })?;
    state.scan();
    commands::library(&state).map(Some)
}

/// Opens a package.
#[tauri::command]
pub fn open_package(state: App<'_>, id: String) -> Result<PackageView> {
    commands::open_package(&state, &id)
}

/// Says how far a package is on the way to its entry on the cheat sheet, and what it opens.
#[tauri::command]
pub fn completion(state: App<'_>, id: String) -> Result<CompletionView> {
    commands::completion(&state, &id)
}

/// Returns the cheat sheet of a section.
#[tauri::command]
pub fn cheat_sheet(state: App<'_>, section: String) -> Result<SheetView> {
    commands::cheat_sheet(&state, &section)
}

/// Says where a primer stands in the skill tree, also if it has no package yet.
#[tauri::command]
pub fn place(state: App<'_>, id: String) -> Result<PlaceView> {
    commands::place(&state, &id)
}

/// Notes that the learner has begun with a primer.
#[tauri::command]
pub fn open_part(state: App<'_>, id: String, part: Part) -> Result<()> {
    commands::open_part(&state, &id, part)
}

/// Marks a part as done or takes the mark back.
#[tauri::command]
pub fn mark_part(state: App<'_>, id: String, part: Part, done: bool) -> Result<Vec<Part>> {
    commands::mark_part(&state, &id, part, done)
}

/// Stores which parts the learner wants to work through.
#[tauri::command]
pub fn choose_plan(state: App<'_>, id: String, parts: BTreeSet<Part>) -> Result<BTreeSet<Part>> {
    commands::choose_plan(&state, &id, parts)
}

// Quiz and refresher ------------------------------------------------------------------------------

/// Continues the latest quiz or refresher, or starts a new one.
#[tauri::command]
pub fn open_session(state: App<'_>, id: String, mode: Mode, fresh: bool) -> Result<SessionView> {
    commands::open_session(&state, &id, mode, fresh)
}

/// Opens the next hint.
#[tauri::command]
pub fn open_hint(state: App<'_>, id: String, mode: Mode, question: String) -> Result<SessionView> {
    commands::open_hint(&state, &id, mode, &question)
}

/// Keeps what the learner has entered so far.
#[tauri::command]
pub fn save_draft(
    state: App<'_>,
    id: String,
    mode: Mode,
    question: String,
    text: String,
    confidence: Option<Confidence>,
) -> Result<()> {
    commands::save_draft(&state, &id, mode, &question, text, confidence)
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
    commands::answer(&state, &id, mode, &question, answer, confidence)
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
        commands::complete(&state, &package, &session, &question)
    } else {
        Ok(views::session(&state, &package, &session))
    }
}

/// Stops the running marking of an answer.
#[tauri::command]
pub fn stop_marking(state: App<'_>, id: String) {
    state.stop(&commands::marking_name(&id));
}

/// Shows rubric and model answer, so that the learner can mark the text.
#[tauri::command]
pub fn reveal_rubric(
    state: App<'_>,
    id: String,
    mode: Mode,
    question: String,
    text: String,
    confidence: Confidence,
) -> Result<SessionView> {
    commands::reveal_rubric(&state, &id, mode, &question, &text, confidence)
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
    commands::mark_own_text(&state, &id, mode, &question, criteria)
}

/// Keeps what the learner remembers at the start of a refresher.
#[tauri::command]
pub fn save_recall(
    state: App<'_>,
    id: String,
    text: String,
    compared: bool,
) -> Result<SessionView> {
    commands::save_recall(&state, &id, text, compared)
}

// Practice ----------------------------------------------------------------------------------------

/// Returns the R practice with the learner's code.
#[tauri::command]
pub fn open_practice(state: App<'_>, id: String) -> Result<PracticeView> {
    commands::open_practice(&state, &id)
}

/// Stores the learner's code of a step.
#[tauri::command]
pub fn save_code(state: App<'_>, id: String, label: String, code: String) -> Result<()> {
    commands::save_code(&state, &id, &label, &code)
}

/// Allows the code of an imported package.
#[tauri::command]
pub fn trust_package(state: App<'_>, id: String) -> Result<()> {
    commands::trust_package(&state, &id)
}

/// Starts R for a package and returns its version and the packages that the practice needs.
#[tauri::command]
pub async fn practice_status(
    state: App<'_>,
    practice: State<'_, Practice>,
    id: String,
) -> Result<RStatus> {
    practice.status(&state, &*state.package(&id)?).await
}

/// Installs the packages that the practice needs and that are missing.
#[tauri::command]
pub async fn install_packages(
    state: App<'_>,
    practice: State<'_, Practice>,
    id: String,
    updates: Channel<RunUpdate>,
) -> Result<RStatus> {
    let package = state.package(&id)?;
    let report = move |update| {
        let _ = updates.send(update);
    };
    practice.install(&state, &package, report).await
}

/// Stores the code of a step and runs it. The channel receives the output.
#[tauri::command]
pub async fn run_step(
    state: App<'_>,
    practice: State<'_, Practice>,
    id: String,
    label: String,
    code: String,
    updates: Channel<RunUpdate>,
) -> Result<StepResult> {
    let report = move |update| {
        let _ = updates.send(update);
    };
    practice.run_step(&state, &id, &label, &code, report).await
}

/// Stops the running code. R starts again with the next step.
#[tauri::command]
pub fn stop_step(state: App<'_>) {
    state.stop(primer_commands::practice::PRACTICE);
}

/// Ends the R session, so that the next step starts with an empty workspace.
#[tauri::command]
pub async fn restart_r(state: App<'_>, practice: State<'_, Practice>) -> Result<()> {
    practice.close(&state).await;
    Ok(())
}

/// Opens the next hint of a task.
#[tauri::command]
pub fn open_task_hint(state: App<'_>, id: String, label: String) -> Result<TaskView> {
    commands::open_task_hint(&state, &id, &label)
}

/// Opens the solution of a task.
#[tauri::command]
pub fn open_solution(state: App<'_>, id: String, label: String) -> Result<TaskView> {
    commands::open_solution(&state, &id, &label)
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
pub async fn r_status(state: App<'_>) -> Result<RStatus> {
    practice::installation(&state).await
}

// Tutor -------------------------------------------------------------------------------------------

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
    updates: Channel<tutor::Update>,
) -> Result<MessageView> {
    if text.trim().is_empty() {
        return Err(Problem::new(Kind::Input, "Please write a question first."));
    }
    let package = state.package(&id)?;
    let own_step = match &situation.step {
        Some(attached) => commands::step(&package, &attached.label)?.kind == StepKind::OwnData,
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

// Remarks -----------------------------------------------------------------------------------------

/// Returns all remarks.
#[tauri::command]
pub fn remarks(state: App<'_>) -> Result<Vec<Remark>> {
    state.remarks()
}

/// Stores a remark on a passage or a page of a package.
#[tauri::command]
pub fn add_remark(state: App<'_>, entry: Entry) -> Result<Vec<Remark>> {
    commands::add_remark(&state, entry)
}

/// Deletes a remark.
#[tauri::command]
pub fn delete_remark(state: App<'_>, id: Uuid) -> Result<Vec<Remark>> {
    commands::delete_remark(&state, id)
}

/// Writes the message for Claude with the chosen remarks.
#[tauri::command]
pub fn remarks_message(state: App<'_>, ids: Vec<Uuid>) -> Result<String> {
    commands::remarks_message(&state, &ids)
}

/// Notes that the learner has copied the message with these remarks.
#[tauri::command]
pub fn note_copied(state: App<'_>, ids: Vec<Uuid>) -> Result<Vec<Remark>> {
    commands::note_copied(&state, &ids)
}

// Settings and the computer -----------------------------------------------------------------------

/// Saves the learner's progress in a file for another device. The result is its place, or `None` after
/// "Cancel".
#[tauri::command]
pub async fn save_progress(app: AppHandle, state: App<'_>) -> Result<Option<String>> {
    let content = commands::progress_file(&state)?;
    let (sender, receiver) = tokio::sync::oneshot::channel();
    app.dialog()
        .file()
        .set_title("Save my progress as a file")
        .set_file_name(commands::progress_file_name())
        .add_filter("Progress", &["json"])
        .save_file(move |file| {
            let _ = sender.send(file);
        });
    let Some(path) = chosen(receiver).await? else {
        return Ok(None);
    };
    storage::write_file(&path, content.as_bytes())?;
    Ok(Some(path.display().to_string()))
}

/// Adds the progress from a file. The result is the number of new entries, or `None` after "Cancel".
#[tauri::command]
pub async fn load_progress(app: AppHandle, state: App<'_>) -> Result<Option<usize>> {
    let (sender, receiver) = tokio::sync::oneshot::channel();
    app.dialog()
        .file()
        .set_title("Load progress from a file")
        .add_filter("Progress", &["json"])
        .pick_file(move |file| {
            let _ = sender.send(file);
        });
    let Some(path) = chosen(receiver).await? else {
        return Ok(None);
    };
    let text = String::from_utf8_lossy(&std::fs::read(path)?).into_owned();
    commands::load_progress(&state, &text).map(Some)
}

/// Stores the settings.
#[tauri::command]
pub async fn save_settings(
    state: App<'_>,
    practice: State<'_, Practice>,
    settings: Settings,
) -> Result<Settings> {
    let before = state.settings().r_path;
    let settings = state.save_settings(settings)?;
    if settings.r_path != before {
        // The next step has to start the other installation.
        practice.close(&state).await;
    }
    Ok(settings)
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
