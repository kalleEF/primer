//! Starting Claude Code and passing its replies on to the window.

use crate::error::{Kind, Problem, Result};
use crate::process;
use crate::state::AppState;
use primer_core::Package;
use primer_core::markdown::render_reply;
use primer_core::package::Question;
use primer_core::quiz::{Marking, Mode};
use primer_core::settings::Settings;
use primer_core::storage;
use primer_core::tutor::command::{self, Abilities, REMOVED_VARIABLES, Session};
use primer_core::tutor::{
    self, Author, Conversation, Failure, Message, Situation, StreamEvent, StreamReader, WebUse,
    Work,
};
use serde::Serialize;
use serde_json::Value;
use std::path::{Path, PathBuf};
use std::process::{Output, Stdio};
use std::time::{Duration, Instant};
use tokio::io::{AsyncBufReadExt, AsyncReadExt, AsyncWriteExt, BufReader};
use tokio::process::{Child, Command};
use tokio::sync::Notify;
use tokio::time::timeout;
use uuid::Uuid;

/// Longest duration of a short query, such as the version.
const QUERY_LIMIT: Duration = Duration::from_secs(30);

/// Longest duration of a marking.
const MARKING_LIMIT: Duration = Duration::from_mins(3);

/// Smallest distance between two updates of the window while a reply is written.
const UPDATE_DISTANCE: Duration = Duration::from_millis(80);

/// State of the connection.
#[derive(Debug, Clone, Serialize)]
pub struct Status {
    /// Path of the program.
    pub path: String,
    /// Version as reported by the program.
    pub version: String,
    /// Account or type of sign-in.
    pub account: String,
}

/// Progress of a reply.
#[derive(Debug, Clone, Serialize)]
pub struct Update {
    /// The reply so far as HTML.
    pub html: String,
    /// Searches and pages so far.
    pub web: Vec<WebUse>,
}

/// Claude Code, ready to be started.
struct Program {
    path: PathBuf,
    abilities: Abilities,
}

/// Checks the connection: program, version and sign-in.
pub async fn status(state: &AppState) -> Result<Status> {
    let program = locate(&state.settings()).await?;
    let version = query(&program.path, &["--version"]).await?;
    let output = query_output(&program.path, &["auth", "status"]).await?;
    let report: Value = serde_json::from_slice(&output.stdout).unwrap_or_default();
    if !output.status.success() || report["loggedIn"] == false {
        return Err(sign_in());
    }
    let account = ["email", "orgName", "authMethod"]
        .iter()
        .find_map(|name| report[*name].as_str())
        .unwrap_or("signed in")
        .to_owned();
    Ok(Status {
        path: program.path.display().to_string(),
        version,
        account,
    })
}

fn sign_in() -> Problem {
    Problem::new(Kind::TutorSignIn, "Claude Code is not signed in.")
}

/// Finds the program and checks its options.
async fn locate(settings: &Settings) -> Result<Program> {
    let path = if settings.claude_path.is_empty() {
        process::find(
            command::program_names(cfg!(windows)),
            command::usual_places(process::variable),
        )
        .ok_or_else(|| {
            Problem::new(
                Kind::TutorMissing,
                "Claude Code was not found on this computer.",
            )
        })?
    } else {
        let path = PathBuf::from(&settings.claude_path);
        if !path.is_file() {
            return Err(Problem::new(
                Kind::TutorMissing,
                format!("There is no program at {}.", path.display()),
            ));
        }
        path
    };
    if !command::is_valid_model(&settings.model) {
        return Err(Problem::new(
            Kind::Input,
            "The name of the model contains unusual characters.",
        ));
    }
    let help = query(&path, &["--help"]).await?;
    let abilities = Abilities::from_help(&help).map_err(|option| {
        Problem::new(
            Kind::TutorOutdated,
            format!("This version of Claude Code lacks the option {option}."),
        )
    })?;
    Ok(Program { path, abilities })
}

async fn query(program: &Path, arguments: &[&str]) -> Result<String> {
    let output = query_output(program, arguments).await?;
    Ok(String::from_utf8_lossy(&output.stdout).trim().to_owned())
}

async fn query_output(program: &Path, arguments: &[&str]) -> Result<Output> {
    let mut command = process::command(program, arguments);
    prepare(&mut command);
    timeout(QUERY_LIMIT, command.stdin(Stdio::null()).output())
        .await
        .map_err(|_| Problem::new(Kind::Tutor, "Claude Code did not answer in time."))?
        .map_err(|error| start_problem(&error))
}

fn start_problem(error: &std::io::Error) -> Problem {
    Problem::new(
        Kind::Tutor,
        format!("Claude Code could not be started: {error}"),
    )
}

/// Applies the environment that all calls share.
fn prepare(command: &mut Command) {
    for name in REMOVED_VARIABLES {
        command.env_remove(name);
    }
}

/// Starts the program in its empty working folder and hands over the message.
fn start(
    state: &AppState,
    program: &Program,
    arguments: &[String],
    message: &str,
) -> Result<Child> {
    let folder = state.data.tutor();
    std::fs::create_dir_all(&folder)?;
    let mut command = process::command(&program.path, arguments);
    prepare(&mut command);
    command
        .current_dir(folder)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    let mut child = process::spawn(&mut command).map_err(|error| start_problem(&error))?;
    if let Some(mut input) = child.stdin.take() {
        // Writing runs beside the reading of the reply, so neither side can block the other. If
        // the program ends early, its own message explains the reason better than this error.
        let message = message.to_owned();
        tauri::async_runtime::spawn(async move {
            let _ = input.write_all(message.as_bytes()).await;
        });
    }
    Ok(child)
}

/// Sends a message to the tutor. `report` receives the growing reply. Question and reply are
/// stored together; without a reply, the conversation stays as it was.
pub async fn ask(
    state: &AppState,
    package: &Package,
    situation: Situation,
    text: String,
    report: impl Fn(Update) + Send,
) -> Result<Message> {
    let id = &package.manifest.id;
    let version = &package.manifest.version;
    let running = state
        .begin(&reply_name(id))
        .ok_or_else(|| Problem::new(Kind::Tutor, "The tutor is still answering."))?;

    let conversation = state.conversation(id)?;
    let quiz = match &situation.question {
        Some(question) => open_session(state, package, question)?,
        None => None,
    };
    let workbook = state.workbook(id)?;
    let work = Work {
        quiz: quiz.as_ref(),
        practice: Some(&workbook),
    };
    let message = tutor::message(package, &situation, work, &text);
    let question = Message {
        author: Author::Learner,
        text,
        selection: about(package, &situation),
        web: Vec::new(),
        at: jiff::Timestamp::now(),
    };

    let (session, reader) = answer(
        state,
        package,
        &conversation,
        &message,
        &running.stop,
        &report,
    )
    .await
    .map_err(Trouble::into_problem)?;
    let reply = Message {
        author: Author::Tutor,
        text: reader.text().trim().to_owned(),
        selection: None,
        web: reader.web().to_vec(),
        at: jiff::Timestamp::now(),
    };
    if !reply.text.is_empty() {
        state.change_conversation(id, |current| {
            current.complete(
                &conversation,
                Some(session),
                version,
                [question, reply.clone()],
            );
        })?;
    }
    Ok(reply)
}

/// Continues the session of a conversation, or starts a new one that receives the last messages.
async fn answer(
    state: &AppState,
    package: &Package,
    conversation: &Conversation,
    message: &str,
    stop: &Notify,
    report: &(impl Fn(Update) + Send),
) -> std::result::Result<(Uuid, StreamReader), Trouble> {
    let id = &package.manifest.id;
    let settings = state.settings();
    let program = tokio::select! {
        () = stop.notified() => return Ok((Uuid::nil(), StreamReader::chat())),
        program = locate(&settings) => program?,
    };
    let instructions = state.data.instructions(id);
    storage::write_file(&instructions, tutor::instructions(package).as_bytes())
        .map_err(Problem::from)?;
    let arguments = |session| {
        command::chat(
            program.abilities,
            &instructions,
            session,
            &settings.model,
            settings.web_search,
        )
    };

    if let Some(known) = conversation.resumable(&package.manifest.version) {
        let child = start(state, &program, &arguments(Session::Resume(known)), message)?;
        match follow(child, StreamReader::chat(), stop, report).await {
            // The session no longer exists, so a new one follows
            Err(Trouble::SessionLost) => {}
            other => return Ok((known, other?.0)),
        }
    }
    let new = Uuid::new_v4();
    let message = tutor::resumed_message(conversation.known(), message);
    let child = start(state, &program, &arguments(Session::New(new)), &message)?;
    let (reader, _) = follow(child, StreamReader::chat(), stop, report).await?;
    Ok((new, reader))
}

/// What a question refers to: the selected passage or the attached step.
fn about(package: &Package, situation: &Situation) -> Option<String> {
    let selection = situation
        .selection
        .clone()
        .filter(|selection| !selection.trim().is_empty());
    selection.or_else(|| {
        let step = situation.step.as_ref()?;
        let title = package.practice.task(&step.label).map(|task| &task.title);
        Some(format!("R step: {}", title.unwrap_or(&step.label)))
    })
}

/// Name under which a reply about a package is registered.
fn reply_name(package: &str) -> String {
    format!("tutor/{package}")
}

/// Name under which the marking of an answer is registered.
fn marking_name(package: &str) -> String {
    format!("marking/{package}")
}

/// Stops the running reply about a package.
pub fn stop(state: &AppState, package: &str) {
    state.stop(&reply_name(package));
}

/// Stops the running marking of an answer.
pub fn stop_marking(state: &AppState, package: &str) {
    state.stop(&marking_name(package));
}

/// The session in which a question is on screen.
fn open_session(
    state: &AppState,
    package: &Package,
    question: &str,
) -> Result<Option<primer_core::quiz::Session>> {
    let mut latest: Option<primer_core::quiz::Session> = None;
    for mode in [Mode::Refresh, Mode::Quiz] {
        if let Some(session) = state.session(package, mode)?
            && session.items.iter().any(|item| item.question == question)
            && latest
                .as_ref()
                .is_none_or(|known| known.started < session.started)
        {
            latest = Some(session);
        }
    }
    Ok(latest)
}

/// Reason why a reply ended early.
enum Trouble {
    /// The earlier session no longer exists.
    SessionLost,
    /// Anything the learner should know about.
    Problem(Problem),
}

impl From<Problem> for Trouble {
    fn from(problem: Problem) -> Self {
        Self::Problem(problem)
    }
}

impl Trouble {
    fn into_problem(self) -> Problem {
        match self {
            Self::SessionLost => Problem::new(
                Kind::Tutor,
                "The earlier conversation could not be continued.",
            ),
            Self::Problem(problem) => problem,
        }
    }

    fn failed(reason: Failure, message: &str) -> Self {
        let message = if message.trim().is_empty() {
            "Claude Code gave no reason."
        } else {
            message.trim()
        };
        Self::Problem(match reason {
            Failure::SessionLost => return Self::SessionLost,
            Failure::NotSignedIn => sign_in(),
            Failure::Limit => Problem::new(Kind::TutorLimit, message),
            Failure::Other => Problem::new(Kind::Tutor, message),
        })
    }
}

/// Reads a reply until it is complete, fails or is stopped. A stopped reply keeps its text. The
/// result also tells whether the reply is complete.
async fn follow(
    mut child: Child,
    mut reader: StreamReader,
    stop: &Notify,
    report: &(impl Fn(Update) + Send),
) -> std::result::Result<(StreamReader, bool), Trouble> {
    let missing = || {
        Trouble::Problem(Problem::new(
            Kind::Tutor,
            "The reply of Claude Code cannot be read.",
        ))
    };
    let output = child.stdout.take().ok_or_else(missing)?;
    let mut errors = child.stderr.take().ok_or_else(missing)?;
    let errors = tauri::async_runtime::spawn(async move {
        let mut text = String::new();
        let _ = errors.read_to_string(&mut text).await;
        text
    });

    let mut lines = BufReader::new(output).lines();
    let mut last_update: Option<Instant> = None;
    let mut complete = false;
    loop {
        let line = tokio::select! {
            () = stop.notified() => {
                process::end(&mut child).await;
                return Ok((reader, false));
            }
            line = lines.next_line() => line,
        };
        let Ok(Some(line)) = line else { break };
        for event in reader.read(&line) {
            match event {
                StreamEvent::Started { .. } => {}
                StreamEvent::Text => {
                    if last_update.is_none_or(|time| time.elapsed() >= UPDATE_DISTANCE) {
                        report(update(&reader));
                        last_update = Some(Instant::now());
                    }
                }
                StreamEvent::Web(_) => report(update(&reader)),
                StreamEvent::Finished => complete = true,
                StreamEvent::Forbidden { tools } => {
                    process::end(&mut child).await;
                    return Err(Trouble::Problem(Problem::new(
                        Kind::Tutor,
                        format!(
                            "Claude Code started with tools that the tutor must not have ({}). The reply was stopped.",
                            tools.join(", ")
                        ),
                    )));
                }
                StreamEvent::Failed { reason, message } => {
                    process::end(&mut child).await;
                    return Err(Trouble::failed(reason, &message));
                }
            }
        }
    }
    let _ = child.wait().await;
    if complete {
        return Ok((reader, true));
    }
    let message = errors.await.unwrap_or_default();
    Err(Trouble::failed(Failure::from_message(&message), &message))
}

fn update(reader: &StreamReader) -> Update {
    Update {
        html: render_reply(reader.text()),
        web: reader.web().to_vec(),
    }
}

/// Lets the tutor mark a text answer. The result is `None` if the learner has stopped it.
pub async fn mark(
    state: &AppState,
    package: &Package,
    question: &Question,
    answer: &str,
) -> Result<Option<Marking>> {
    let running = state
        .begin(&marking_name(&package.manifest.id))
        .ok_or_else(|| Problem::new(Kind::Tutor, "The tutor is still marking an answer."))?;
    let settings = state.settings();
    let program = tokio::select! {
        () = running.stop.notified() => return Ok(None),
        program = locate(&settings) => program?,
    };
    let instructions = state.data.instructions("marking");
    storage::write_file(&instructions, tutor::marking_instructions().as_bytes())?;
    let schema = tutor::marking_schema(question);
    let child = start(
        state,
        &program,
        &command::marking(program.abilities, &instructions, &schema, &settings.model),
        &tutor::marking_message(question, answer),
    )?;
    let reply = follow(child, StreamReader::marking(), &running.stop, &|_| {});
    let (reader, complete) = timeout(MARKING_LIMIT, reply)
        .await
        .map_err(|_| Problem::new(Kind::Tutor, "The tutor did not finish the marking in time."))?
        .map_err(Trouble::into_problem)?;
    if !complete {
        return Ok(None);
    }
    tutor::read_marking(question, reader.structured())
        .map(Some)
        .map_err(|error| Problem::new(Kind::Tutor, error))
}
