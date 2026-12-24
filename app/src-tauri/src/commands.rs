//! Commands of the interface.

// Tauri hands over owned values, whether a command needs them or not.
#![expect(
    clippy::needless_pass_by_value,
    reason = "the signatures follow the rules of Tauri"
)]

use crate::error::{Kind, Problem, Result};
use crate::state::AppState;
use crate::tutor::{self, Status, Update};
use crate::views::{self, LibraryView, MessageView, PackageView, SessionView};
use crate::{git, protocol};
use primer_core::library::import_zip;
use primer_core::package::Part;
use primer_core::progress::{self, EventKind};
use primer_core::quiz::{
    self, Answer, AnswerError, Confidence, CriterionResult, Marker, Marking, Mode, Session,
};
use primer_core::settings::Settings;
use primer_core::tutor::{Conversation, Situation};
use primer_core::{Package, library as core_library};
use serde::Serialize;
use tauri::ipc::Channel;
use tauri::{AppHandle, State, WebviewWindow};
use tauri_plugin_dialog::DialogExt;
use tauri_plugin_opener::OpenerExt;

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
    toy_origin: String,
}

/// Returns settings and version.
#[tauri::command]
pub fn start(state: App<'_>) -> Start {
    Start {
        settings: state.settings(),
        version: env!("CARGO_PKG_VERSION"),
        data_folder: state.data.root().display().to_string(),
        toy_origin: protocol::address("", ""),
    }
}

/// Shows the window as soon as the interface is ready, which avoids an empty flash.
#[tauri::command]
pub fn show_window(window: WebviewWindow) {
    let _ = window.show();
    let _ = window.set_focus();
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
    if changed {
        state.scan();
    }
    Ok(LibraryUpdate {
        changed,
        library: views::library(&state)?,
    })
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
    let Some(file) = receiver.await.ok().flatten() else {
        return Ok(None);
    };
    let path = file
        .into_path()
        .map_err(|error| Problem::new(Kind::Input, error))?;
    import_zip(&path, &state.data.imported()).map_err(|error| match error {
        core_library::ImportError::Io(error) => error.into(),
        other => Problem::new(Kind::Package, other),
    })?;
    state.scan();
    views::library(&state).map(Some)
}

/// Opens a package.
#[tauri::command]
pub fn open_package(state: App<'_>, id: String) -> Result<PackageView> {
    let package = state.package(&id)?;
    Ok(views::package(&package, &state.history(&id)?))
}

/// Marks a part as done or takes the mark back.
#[tauri::command]
pub fn mark_part(state: App<'_>, id: String, part: Part, done: bool) -> Result<Vec<Part>> {
    let package = state.package(&id)?;
    state.note(&package, EventKind::PartMarked { part, done })?;
    Ok(state.history(&id)?.parts.into_keys().collect())
}

/// Continues the latest quiz or refresher, or starts a new one. With `fresh`, it always starts a
/// new one.
#[tauri::command]
pub fn open_session(state: App<'_>, id: String, mode: Mode, fresh: bool) -> Result<SessionView> {
    let package = state.package(&id)?;
    if !fresh && let Some(session) = state.session(&package, mode) {
        return Ok(views::session(&package, &session));
    }
    let mut rng = fastrand::Rng::new();
    let questions = match mode {
        Mode::Quiz => quiz::quiz_questions(&package),
        Mode::Refresh => quiz::refresher_questions(&package, &state.history(&id)?, &mut rng),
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
    Ok(views::session(&package, &session))
}

fn running(state: &AppState, package: &Package, mode: Mode) -> Result<Session> {
    state
        .session(package, mode)
        .ok_or_else(|| Problem::new(Kind::Input, "This session no longer exists."))
}

/// Opens the next hint.
#[tauri::command]
pub fn open_hint(state: App<'_>, id: String, mode: Mode, question: String) -> Result<SessionView> {
    let package = state.package(&id)?;
    let mut session = running(&state, &package, mode)?;
    session.open_hint(&package, &question)?;
    state.save_session(&session)?;
    Ok(views::session(&package, &session))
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
    let mut session = running(&state, &package, mode)?;
    session.answer(&package, &question, answer, confidence)?;
    complete(&state, &package, &session, &question)
}

/// Lets the tutor mark a text answer. The text stays stored if the tutor cannot be reached.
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
    let mut session = running(&state, &package, mode)?;
    session.draft(&package, &question, &text, confidence, false)?;
    state.save_session(&session)?;
    let definition = package
        .question(&question)
        .ok_or(AnswerError::UnknownQuestion)?;
    let marking = tutor::mark(&state, definition, &text).await?;

    // The learner may have continued elsewhere in the meantime, so the session is read again.
    let mut session = running(&state, &package, mode)?;
    session.mark_draft(&package, &question, marking)?;
    complete(&state, &package, &session, &question)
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
    let mut session = running(&state, &package, mode)?;
    session.draft(&package, &question, &text, confidence, true)?;
    state.save_session(&session)?;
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
    let mut session = running(&state, &package, mode)?;
    let marking = Marking {
        by: Marker::Learner,
        criteria,
        advice: String::new(),
    };
    session.mark_draft(&package, &question, marking)?;
    complete(&state, &package, &session, &question)
}

/// Stores an answered question and, after the last one, the result of the session.
fn complete(
    state: &AppState,
    package: &Package,
    session: &Session,
    question: &str,
) -> Result<SessionView> {
    let item = session.items.iter().find(|item| item.question == question);
    let item = item.ok_or(AnswerError::UnknownQuestion)?;
    let outcome = item.outcome.as_ref().ok_or(AnswerError::UnknownQuestion)?;
    state.save_session(session)?;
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

/// Stores what the learner remembers at the start of a refresher.
#[tauri::command]
pub fn save_recall(state: App<'_>, id: String, text: String) -> Result<()> {
    let package = state.package(&id)?;
    let text = text.trim().to_owned();
    if text.is_empty() {
        Ok(())
    } else {
        state.note(&package, EventKind::Recalled { text })
    }
}

/// Checks the connection to Claude Code.
#[tauri::command]
pub async fn tutor_status(state: App<'_>) -> Result<Status> {
    tutor::status(&state).await
}

/// Returns the conversation about a package.
#[tauri::command]
pub fn conversation(state: App<'_>, id: String) -> Result<Vec<MessageView>> {
    state.package(&id)?;
    Ok(state
        .conversation(&id)
        .messages
        .iter()
        .map(MessageView::new)
        .collect())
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
    let report = move |update| {
        let _ = updates.send(update);
    };
    let reply = tutor::ask(&state, &package, situation, text.trim().to_owned(), report).await?;
    Ok(MessageView::new(&reply))
}

/// Stops the running reply.
#[tauri::command]
pub fn stop_tutor(state: App<'_>, id: String) {
    state.stop_reply(&id);
}

/// Deletes the conversation about a package.
#[tauri::command]
pub fn clear_conversation(state: App<'_>, id: String) -> Result<()> {
    state.package(&id)?;
    state.save_conversation(&id, &Conversation::default())
}

/// Stores the settings.
#[tauri::command]
pub fn save_settings(state: App<'_>, settings: Settings) -> Result<Settings> {
    state.save_settings(settings)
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
