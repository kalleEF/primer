//! What the interface receives. All HTML in these structures comes from the renderer of the core
//! and is safe to insert.

use crate::error::Result;
use crate::protocol::address;
use crate::state::AppState;
use primer_core::library::{Origin, Upcoming, git};
use primer_core::markdown::{Section, render_fragment, render_reply};
use primer_core::package::{
    Basis, ClaimKind, Goal, Manifest, Part, ReadDepth, Release, Seal, Source, SourceKind, Variable,
};
use primer_core::practice::{Block, Step, StepKind, Workbook};
use primer_core::progress::{History, SessionRecord};
use primer_core::quiz::{self, Mode, QuestionView, Recall, Session, Summary};
use primer_core::tutor::{Author, Conversation, Message, WebUse};
use primer_core::{Issue, Package};
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet};
use uuid::Uuid;

/// Library with its packages and ideas for new ones.
#[derive(Debug, Clone, Serialize)]
pub struct LibraryView {
    /// Whether the library was fetched from GitHub before.
    pub fetched: bool,
    /// All packages.
    pub packages: Vec<PackageCard>,
    /// Follow-up topics that are not in the library yet.
    pub topics: Vec<Topic>,
    /// Number of unreadable lines in the record of learning events.
    pub damaged_events: usize,
}

/// Package in the library.
#[derive(Debug, Clone, Serialize)]
pub struct PackageCard {
    /// Identifier.
    pub id: String,
    /// Title, or the identifier if the package cannot be read.
    pub title: String,
    /// Subtitle.
    pub subtitle: String,
    /// Field of the concept.
    pub field: String,
    /// Expected duration of the first session in minutes.
    pub minutes: u32,
    /// Expected duration of the R practice in minutes.
    pub practice_minutes: u32,
    /// Origin of the package.
    pub origin: Origin,
    /// Whether the package is open for learning, or `None` if it cannot be read.
    pub release: Option<Release>,
    /// Parts that are done.
    pub parts: BTreeSet<Part>,
    /// Latest quiz or refresher.
    pub last_session: Option<SessionRecord>,
    /// Time of the last activity.
    pub last_activity: Option<jiff::Timestamp>,
    /// Reasons why the package cannot be read.
    pub issues: Vec<Issue>,
    /// Newer version that is not open yet.
    pub upcoming: Option<Upcoming>,
}

/// Idea for a new package.
#[derive(Debug, Clone, Serialize)]
pub struct Topic {
    /// Name of the topic.
    pub title: String,
    /// Why it is a useful next topic.
    pub why: String,
    /// Package that suggests it.
    pub from: String,
}

/// Creates the view of the library.
pub fn library(state: &AppState) -> Result<LibraryView> {
    let (events, damaged_events) = state.events()?;
    Ok(state.with_library(|entries| {
        let packages: Vec<PackageCard> = entries
            .iter()
            .map(|entry| {
                let history = History::of(&events, &entry.id);
                let package = entry.package.as_ref().ok();
                PackageCard {
                    id: entry.id.clone(),
                    title: package.map_or_else(
                        || entry.id.clone(),
                        |package| package.manifest.title.clone(),
                    ),
                    subtitle: package
                        .map(|package| package.manifest.subtitle.clone())
                        .unwrap_or_default(),
                    field: package
                        .map(|package| package.manifest.field.clone())
                        .unwrap_or_default(),
                    minutes: package.map_or(0, |package| package.manifest.minutes.first_session()),
                    practice_minutes: package
                        .map_or(0, |package| package.manifest.minutes.practice),
                    origin: entry.origin,
                    release: package.map(|package| package.release()),
                    parts: history.parts.keys().copied().collect(),
                    last_session: history.sessions.last().cloned(),
                    last_activity: history.last_activity,
                    issues: entry.package.as_ref().err().cloned().unwrap_or_default(),
                    upcoming: entry.upcoming.clone(),
                }
            })
            .collect();

        let known: BTreeSet<String> = packages
            .iter()
            .map(|package| package.title.to_lowercase())
            .collect();
        let mut topics: BTreeMap<String, Topic> = BTreeMap::new();
        for package in entries
            .iter()
            .filter_map(|entry| entry.package.as_ref().ok())
            .filter(|package| package.release().is_open())
        {
            for topic in &package.manifest.follow_ups {
                let key = topic.title.to_lowercase();
                if !known.contains(&key) {
                    topics.entry(key).or_insert_with(|| Topic {
                        title: topic.title.clone(),
                        why: topic.why.clone(),
                        from: package.manifest.title.clone(),
                    });
                }
            }
        }
        LibraryView {
            fetched: git::is_copy(&state.data.shelves().library),
            packages,
            topics: topics.into_values().collect(),
            damaged_events,
        }
    }))
}

/// Complete package.
#[derive(Debug, Clone, Serialize)]
pub struct PackageView {
    /// Contents of `package.json`.
    pub manifest: Manifest,
    /// Explainer.
    pub explainer: DocumentView,
    /// Real-world example.
    pub case: DocumentView,
    /// Toy example.
    pub toy: ToyView,
    /// Checked statements.
    pub claims: Vec<ClaimView>,
    /// Sources.
    pub sources: Vec<SourceView>,
    /// Data of the R practice.
    pub data: Vec<DataView>,
    /// What remains uncertain.
    pub open_points: Vec<String>,
    /// Date of the release.
    pub released: String,
    /// Parts that are done.
    pub parts: BTreeSet<Part>,
    /// Completed quizzes and refreshers.
    pub sessions: Vec<SessionRecord>,
}

/// Text as HTML.
#[derive(Debug, Clone, Serialize)]
pub struct DocumentView {
    /// HTML.
    pub html: String,
    /// Sections.
    pub sections: Vec<Section>,
}

/// Toy example.
#[derive(Debug, Clone, Serialize)]
pub struct ToyView {
    /// Address of the interactive figure.
    pub address: String,
    /// R script.
    pub script: String,
}

/// Checked statement.
#[derive(Debug, Clone, Serialize)]
pub struct ClaimView {
    /// Identifier.
    pub id: String,
    /// Statement as HTML.
    pub text: String,
    /// Type of statement.
    pub kind: ClaimKind,
    /// What the check relied on.
    pub basis: Basis,
    /// Condition, limit or calculation, as HTML.
    pub note: Option<String>,
    /// Date of the check.
    pub checked: String,
    /// Sources and places.
    pub support: Vec<SupportView>,
}

/// Place in a source.
#[derive(Debug, Clone, Serialize)]
pub struct SupportView {
    /// Identifier of the source.
    pub source: String,
    /// Page, section, equation or table.
    pub locator: String,
}

/// Source.
#[derive(Debug, Clone, Serialize)]
pub struct SourceView {
    /// Identifier.
    pub id: String,
    /// Short form, for example `O'Donnell 2007`.
    pub short: String,
    /// Type of source.
    pub kind: SourceKind,
    /// Full reference.
    pub reference: String,
    /// Address for the browser.
    pub address: Option<String>,
    /// Whether everyone can read it free of charge.
    pub open: bool,
    /// How much of it was read.
    pub read: ReadDepth,
    /// Role in the package.
    pub used_for: String,
    /// Corrections or other notices.
    pub notice: Option<String>,
}

impl SourceView {
    fn new(source: &Source) -> Self {
        Self {
            id: source.id.clone(),
            short: source.short(),
            kind: source.kind,
            reference: source.reference(),
            address: source.address(),
            open: source.open,
            read: source.read,
            used_for: source.used_for.clone(),
            notice: source.notice.clone(),
        }
    }
}

/// Creates the view of a package.
pub fn package(package: &Package, history: &History) -> PackageView {
    let id = &package.manifest.id;
    let figure = |path: &str| address(id, path);
    let document = |rendered: primer_core::markdown::Rendered| DocumentView {
        html: rendered.html,
        sections: rendered.sections,
    };
    PackageView {
        manifest: package.manifest.clone(),
        explainer: document(package.render_explainer(&figure)),
        case: document(package.render_case(&figure)),
        toy: ToyView {
            address: address(id, "toy/index.html"),
            script: package.toy_script.clone(),
        },
        claims: package
            .claims
            .iter()
            .map(|claim| ClaimView {
                id: claim.id.clone(),
                text: render_fragment(&claim.text).html,
                kind: claim.kind,
                basis: claim.basis,
                note: claim.note.as_deref().map(|note| render_fragment(note).html),
                checked: claim.checked.clone(),
                support: claim
                    .support
                    .iter()
                    .map(|support| SupportView {
                        source: support.source.clone(),
                        locator: support.locator.clone(),
                    })
                    .collect(),
            })
            .collect(),
        sources: package.sources.iter().map(SourceView::new).collect(),
        data: data(package),
        open_points: package.manifest.open_points.clone(),
        released: match &package.seal {
            Seal::Intact { sealed } | Seal::Changed { sealed, .. } => sealed.clone(),
            Seal::Missing => package.verification.completed.clone(),
        },
        parts: history.parts.keys().copied().collect(),
        sessions: history.sessions.clone(),
    }
}

/// Data file of the practice.
#[derive(Debug, Clone, Serialize)]
pub struct DataView {
    /// Path as the code uses it.
    pub file: String,
    /// Name of the data set and what the rows are.
    pub title: String,
    /// Identifier of the source.
    pub source: String,
    /// Terms under which the data may be passed on.
    pub licence: String,
    /// Number of rows.
    pub rows: usize,
    /// How the file was made from the original.
    pub preparation: String,
    /// Columns.
    pub variables: Vec<Variable>,
}

fn data(package: &Package) -> Vec<DataView> {
    let files = package.practice.data.files.iter();
    files
        .map(|file| DataView {
            file: file.file.clone(),
            title: file.title.clone(),
            source: file.source.clone(),
            licence: file.licence.clone(),
            rows: file.rows,
            preparation: file.preparation.clone(),
            variables: file.variables.clone(),
        })
        .collect()
}

/// The R practice with the learner's code.
#[derive(Debug, Clone, Serialize)]
pub struct PracticeView {
    /// Text and code cells in order.
    pub blocks: Vec<BlockView>,
    /// Sections of the text.
    pub sections: Vec<Section>,
}

/// Part of the practice.
#[derive(Debug, Clone, Serialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub enum BlockView {
    /// Text.
    Text {
        /// HTML.
        html: String,
    },
    /// Code cell.
    Step(Box<StepView>),
}

/// Code cell with the learner's code.
#[derive(Debug, Clone, Serialize)]
pub struct StepView {
    /// Label.
    pub label: String,
    /// Kind of cell.
    pub kind: StepKind,
    /// Code of the package.
    pub original: String,
    /// Code of the learner, or of the package if nothing was changed.
    pub code: String,
    /// Whether the package has new code since the learner changed the cell.
    pub outdated: bool,
    /// Description of the plot.
    pub alt: String,
    /// State of a task.
    pub task: Option<TaskView>,
}

/// State of a task. The solution is part of it only after the learner has opened it.
#[derive(Debug, Clone, Serialize)]
pub struct TaskView {
    /// Position among the tasks, starting with 1.
    pub number: usize,
    /// Title.
    pub title: String,
    /// Learning goal that the task practises.
    pub goal: String,
    /// Hints that were opened, as HTML.
    pub hints: Vec<String>,
    /// Number of hints.
    pub hints_available: usize,
    /// Whether the solution may be opened.
    pub may_see_solution: bool,
    /// Solution, once it was opened.
    pub solution: Option<String>,
    /// Whether the task is solved.
    pub solved: bool,
    /// What the result means, once the task is solved or the solution was opened, as HTML.
    pub explanation: Option<String>,
    /// Statements that the explanation rests on.
    pub claims: Vec<String>,
}

/// Creates the view of the practice.
pub fn practice(package: &Package, workbook: &Workbook) -> PracticeView {
    let (html, rendered) = package.practice.render();
    let mut texts = html.into_iter();
    let blocks = package.practice.worksheet.blocks.iter();
    PracticeView {
        blocks: blocks
            .map(|block| match block {
                Block::Text(_) => BlockView::Text {
                    html: texts.next().unwrap_or_default(),
                },
                Block::Step(step) => BlockView::Step(Box::new(StepView {
                    label: step.label.clone(),
                    kind: step.kind,
                    original: step.code.clone(),
                    code: workbook.text(step).to_owned(),
                    outdated: workbook.is_outdated(step),
                    alt: step.alt.clone(),
                    task: task(package, step, workbook),
                })),
            })
            .collect(),
        sections: rendered.sections,
    }
}

/// Creates the view of a task, or `None` for other steps.
pub fn task(package: &Package, step: &Step, workbook: &Workbook) -> Option<TaskView> {
    let tasks = &package.practice.tasks.tasks;
    let position = tasks.iter().position(|task| task.chunk == step.label)?;
    let task = &tasks[position];
    let attempt = workbook.attempt(&step.label);
    let solved = attempt.solved.is_some();
    let goals = &package.manifest.goals;
    Some(TaskView {
        number: position + 1,
        title: task.title.clone(),
        goal: goals
            .iter()
            .find(|goal| goal.id == task.goal)
            .map(|goal| goal.text.clone())
            .unwrap_or_default(),
        hints: task
            .hints
            .iter()
            .take(attempt.hints)
            .map(|hint| render_fragment(hint).html)
            .collect(),
        hints_available: task.hints.len(),
        may_see_solution: workbook.may_see_solution(&step.label, task.hints.len()),
        solution: (attempt.solution || solved)
            .then(|| package.practice.solution(&step.label).map(str::to_owned))
            .flatten(),
        solved,
        explanation: (attempt.solution || solved).then(|| render_fragment(&task.explanation).html),
        claims: task.claims.clone(),
    })
}

/// Quiz or refresher.
#[derive(Debug, Clone, Serialize)]
pub struct SessionView {
    /// Identifier.
    pub id: Uuid,
    /// Quiz or refresher.
    pub mode: Mode,
    /// All questions. Open questions carry no answer key.
    pub questions: Vec<QuestionView>,
    /// Free recall of a refresher.
    pub recall: Recall,
    /// Learning goals, for the comparison after free recall.
    pub goals: Vec<Goal>,
    /// Summary, once all questions have been answered.
    pub summary: Option<Summary>,
}

/// Creates the view of a session.
pub fn session(package: &Package, session: &Session) -> SessionView {
    let figure = |path: &str| address(&package.manifest.id, path);
    SessionView {
        id: session.id,
        mode: session.mode,
        questions: session
            .items
            .iter()
            .filter_map(|item| quiz::view(package, item, &figure))
            .collect(),
        recall: session.recall.clone(),
        goals: package.manifest.goals.clone(),
        summary: session
            .is_finished()
            .then(|| quiz::summarise(package, session, &figure)),
    }
}

/// Conversation in the tutor panel.
#[derive(Debug, Clone, Serialize)]
pub struct ConversationView {
    /// All messages in order.
    pub messages: Vec<MessageView>,
    /// Number of messages at the beginning that the tutor no longer knows.
    pub forgotten: usize,
}

impl ConversationView {
    /// Creates the view of a conversation.
    pub fn new(conversation: &Conversation) -> Self {
        Self {
            messages: conversation.messages.iter().map(MessageView::new).collect(),
            forgotten: conversation.forgotten,
        }
    }
}

/// Message in the tutor panel.
#[derive(Debug, Clone, Serialize)]
pub struct MessageView {
    /// Who wrote it.
    pub author: Author,
    /// Text of the learner as written, or reply of the tutor as HTML.
    pub text: String,
    /// Passage that the learner had selected.
    pub selection: Option<String>,
    /// Searches and pages that the reply used.
    pub web: Vec<WebUse>,
    /// Time of the message.
    pub at: jiff::Timestamp,
}

impl MessageView {
    /// Creates the view of a message.
    pub fn new(message: &Message) -> Self {
        Self {
            author: message.author,
            text: match message.author {
                Author::Learner => message.text.clone(),
                Author::Tutor => render_reply(&message.text),
            },
            selection: message.selection.clone(),
            web: message.web.clone(),
            at: message.at,
        }
    }
}
