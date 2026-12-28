//! Commands that work in the same way in the program and in the web app.

use crate::error::{Kind, Problem, Result};
use crate::state::{AppState, Place};
use crate::tree::PlaceView;
use crate::views::{
    self, CompletionView, LibraryView, PackageView, PracticeView, SessionView, SheetView, TaskView,
};
use primer_core::Package;
use primer_core::package::Part;
use primer_core::practice::{Attempt, Step, Workbook};
use primer_core::progress::{self, EventKind};
use primer_core::quiz::{
    self, Answer, AnswerError, Confidence, CriterionResult, Marker, Marking, Mode, Session,
};
use primer_core::remarks::{self, Entry, Remark};
use primer_core::settings::Settings;
use primer_core::transfer::{self, Progress};
use primer_core::tutor::Conversation;
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet};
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

/// Says how far a package is on the way to its entry on the cheat sheet, and what it opens.
pub fn completion(state: &AppState, id: &str) -> Result<CompletionView> {
    views::completion(state, &*state.package(id)?)
}

/// Returns the cheat sheet of a section.
pub fn cheat_sheet(state: &AppState, section: &str) -> Result<SheetView> {
    views::sheet(state, section)
}

/// Says where a primer stands in the skill tree, also if it has no package yet.
pub fn place(state: &AppState, id: &str) -> Result<PlaceView> {
    views::place(state, id)
}

/// Notes that the learner has begun with a primer, when a part of it is opened for the first time. Whoever
/// has begun can always go on, also when a primer is released on which this one builds.
pub fn open_part(state: &AppState, id: &str, part: Part) -> Result<()> {
    let package = state.package(id)?;
    if state.history(id)?.last_activity.is_none() {
        state.note(&package, EventKind::PartOpened { part })?;
    }
    Ok(())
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
    let event = progress::answered(session, question, outcome, item.hints);
    state.note(package, event.kind)?;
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

/// Allows the code of an imported package, and code that has come with a file. A changed package and
/// further code from a file have to be allowed again.
pub fn trust_package(state: &AppState, id: &str) -> Result<()> {
    let package = state.package(id)?;
    state.change_workbook(id, |workbook| {
        workbook.trusted = Some(package.content.clone());
        workbook.from_file = false;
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

// Progress on several devices ---------------------------------------------------------------------

/// The learner's progress, code and remarks as a file for another device.
pub fn progress_file(state: &AppState) -> Result<String> {
    let (events, _) = state.events()?;
    let listed = state.with_library(|entries| {
        let ids = entries.iter().map(|entry| entry.id.clone());
        ids.collect::<Vec<_>>()
    });
    // Learning can have begun with a package that is no longer in the library
    let known = events.iter().map(|event| event.package.clone());
    let packages: BTreeSet<String> = known.chain(listed).collect();

    let mut sessions = Vec::new();
    let mut practices = BTreeMap::new();
    for package in packages {
        for mode in [Mode::Quiz, Mode::Refresh] {
            sessions.extend(state.stored_session(&package, mode)?);
        }
        let workbook = state.workbook(&package)?;
        if workbook != Workbook::default() {
            practices.insert(package, workbook);
        }
    }
    let progress = Progress {
        events,
        sessions,
        practices,
        remarks: state.remarks()?,
    };
    let text = progress.write();
    text.map_err(|error| Problem::new(Kind::Storage, error))
}

/// Name of the file with the progress. It contains the day, because learners keep several of them.
pub fn progress_file_name() -> String {
    let day = jiff::Timestamp::now().strftime("%Y-%m-%d");
    format!("primer-progress-{day}.json")
}

/// Adds the content of such a file and returns the number of new entries.
pub fn load_progress(state: &AppState, text: &str) -> Result<usize> {
    let other = Progress::read(text).map_err(|error| Problem::new(Kind::Input, error))?;
    let events = transfer::new_events(&state.events()?.0, other.events);
    state.note_all(&events)?;
    let mut added = events.len();
    for session in other.sessions {
        let known = state.stored_session(&session.package, session.mode)?;
        if known.is_none_or(|known| session.is_ahead_of(&known)) {
            state.save_session(&session)?;
            added += 1;
        }
    }
    for (package, workbook) in other.practices {
        state.change_workbook(&package, |known| {
            added += known.add(workbook);
            Ok(())
        })?;
    }
    state.change_remarks(|known| added += transfer::add_remarks(known, other.remarks))?;
    Ok(added)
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
            "The step with your own data stays on this device, so its code and output cannot be part of a remark.",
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

#[cfg(test)]
mod tests {
    use super::*;
    use primer_core::library::Entry as Listed;
    use primer_core::package::Part;
    use std::path::Path;

    /// Primer on a device of its own, with the example package.
    struct Device {
        state: AppState,
        _folder: tempfile::TempDir,
    }

    impl Device {
        fn new() -> Self {
            let folder = tempfile::tempdir().expect("temporary folder");
            let state = AppState::open(folder.path().to_owned(), Place::Browser);
            let example = Path::new(env!("CARGO_MANIFEST_DIR"))
                .join("../../../fixtures/valid/arithmetic-mean");
            let package = Package::load(&example).expect("the example can be read");
            let card = primer_core::library::Card::of(&package);
            let id = package.manifest.id.clone();
            state.set_library(
                vec![Listed::listed(id, card)],
                primer_core::tree::Tree::default(),
            );
            state.add_content(package);
            Self {
                state,
                _folder: folder,
            }
        }
    }

    const ID: &str = "arithmetic-mean";

    #[test]
    fn progress_moves_between_devices() {
        let (phone, computer) = (Device::new(), Device::new());
        mark_part(&phone.state, ID, Part::Explainer, true).expect("stored");
        save_code(&phone.state, ID, "load-data", "visits <- 1").expect("a step of the example");
        open_session(&phone.state, ID, Mode::Quiz, false).expect("started");
        mark_part(&computer.state, ID, Part::Toy, true).expect("stored");

        let file = progress_file(&phone.state).expect("writable");
        let added = load_progress(&computer.state, &file).expect("readable");
        assert_eq!(added, 4, "two events, a quiz and a changed step");
        let parts = |device: &Device| {
            let history = device.state.history(ID).expect("readable");
            history.parts.into_keys().collect::<Vec<_>>()
        };
        assert_eq!(parts(&computer), [Part::Explainer, Part::Toy]);
        let session = |device: &Device| {
            let session = device.state.stored_session(ID, Mode::Quiz);
            session.expect("readable").expect("there").id
        };
        assert_eq!(session(&computer), session(&phone));
        assert_eq!(
            load_progress(&computer.state, &file),
            Ok(0),
            "nothing is new"
        );

        let back = progress_file(&computer.state).expect("writable");
        assert_eq!(load_progress(&phone.state, &back), Ok(1));
        assert_eq!(parts(&phone), parts(&computer));
        assert!(load_progress(&phone.state, "{}").is_err());
    }

    #[test]
    fn whoever_opens_a_part_or_writes_code_has_started() {
        let started = |device: &Device| place(&device.state, ID).expect("known").primer.started;
        let reader = Device::new();
        assert!(!started(&reader));
        open_part(&reader.state, ID, Part::Explainer).expect("stored");
        assert!(started(&reader));
        open_part(&reader.state, ID, Part::Toy).expect("stored");
        let (events, _) = reader.state.events().expect("readable");
        assert_eq!(events.len(), 1, "one event is enough");

        // Code leaves no event, and in earlier versions nothing else did
        let writer = Device::new();
        save_code(&writer.state, ID, "load-data", "visits <- 1").expect("a step of the example");
        assert!(writer.state.events().expect("readable").0.is_empty());
        assert!(started(&writer));
    }

    #[test]
    fn a_quiz_that_was_only_opened_replaces_nothing() {
        let (phone, computer) = (Device::new(), Device::new());
        let session = |device: &Device| {
            let session = device.state.stored_session(ID, Mode::Quiz);
            session.expect("readable").expect("there")
        };
        open_session(&computer.state, ID, Mode::Quiz, false).expect("started");
        let first = session(&computer).items[0].question.clone();
        save_draft(&computer.state, ID, Mode::Quiz, &first, "3".into(), None).expect("stored");
        open_session(&phone.state, ID, Mode::Quiz, false).expect("started later");

        let begun = session(&computer).id;
        let file = progress_file(&phone.state).expect("writable");
        load_progress(&computer.state, &file).expect("readable");
        assert_eq!(session(&computer).id, begun);

        let file = progress_file(&computer.state).expect("writable");
        load_progress(&phone.state, &file).expect("readable");
        assert_eq!(session(&phone).id, begun);
    }

    #[test]
    fn code_from_a_file_has_to_be_allowed() {
        let (phone, computer) = (Device::new(), Device::new());
        save_code(&phone.state, ID, "load-data", "visits <- 1").expect("stored");
        let file = progress_file(&phone.state).expect("writable");
        let asks = |device: &Device| device.state.workbook(ID).expect("readable").from_file;

        load_progress(&computer.state, &file).expect("readable");
        assert!(asks(&computer) && !asks(&phone));
        trust_package(&computer.state, ID).expect("stored");
        load_progress(&computer.state, &file).expect("readable");
        assert!(!asks(&computer), "nothing is new");
        load_progress(
            &phone.state,
            &progress_file(&computer.state).expect("writable"),
        )
        .expect("readable");
        assert!(!asks(&phone), "this code is the phone's own");
    }

    #[test]
    fn what_happens_now_counts_even_if_a_clock_was_wrong() {
        let device = Device::new();
        let package = device.state.package(ID).expect("the example");
        let done = |done| EventKind::PartMarked {
            part: Part::Toy,
            done,
        };
        let day = jiff::SignedDuration::from_hours(24);
        device
            .state
            .note_all(&[primer_core::progress::Event {
                at: jiff::Timestamp::now() + day,
                package: ID.into(),
                version: package.manifest.version.clone(),
                kind: done(false),
            }])
            .expect("stored");
        mark_part(&device.state, ID, Part::Toy, true).expect("stored");
        let history = device.state.history(ID).expect("readable");
        assert!(history.parts.contains_key(&Part::Toy));
    }

    #[test]
    fn a_package_without_content_is_named() {
        let device = Device::new();
        let listed = device.state.with_library(|entries| entries[0].card.clone());
        let card = listed.expect("the example can be read");
        device.state.set_library(
            vec![Listed::listed(ID.to_owned(), card)],
            primer_core::tree::Tree::default(),
        );
        assert_eq!(library(&device.state).expect("listed").packages.len(), 1);
        let problem = open_package(&device.state, ID).expect_err("not there yet");
        assert_eq!(
            (problem.kind, problem.message.as_str()),
            (Kind::NotLoaded, ID)
        );
    }
}
