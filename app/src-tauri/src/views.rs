//! What the interface receives. All HTML in these structures comes from the renderer of the core
//! and is safe to insert.

use crate::error::{Kind, Problem, Result};
use crate::protocol::address;
use crate::state::AppState;
use primer_core::areas::Topic;
use primer_core::library::{Entry, Origin, Upcoming, git};
use primer_core::markdown::{Section, render_fragment, render_reply};
use primer_core::package::{
    Basis, Claim, ClaimKind, Goal, Manifest, Part, ReadDepth, Release, Seal, SheetField, Source,
    SourceKind, Variable,
};
use primer_core::practice::{Block, Step, StepKind, Workbook};
use primer_core::progress::{Completion, Event, History, SessionRecord};
use primer_core::quiz::{self, Mode, QuestionView, Recall, Session, Summary};
use primer_core::tutor::{Author, Conversation, Message, WebUse};
use primer_core::{Issue, Package};
use serde::Serialize;
use std::collections::BTreeSet;
use uuid::Uuid;

/// Library with its packages and the roadmap.
#[derive(Debug, Clone, Serialize)]
pub struct LibraryView {
    /// Whether the library was fetched from GitHub before.
    pub fetched: bool,
    /// All packages.
    pub packages: Vec<PackageCard>,
    /// All topics by area, whether they have a package or not.
    pub areas: Vec<AreaView>,
    /// Planned topics in the order in which they are meant to be prepared.
    pub next: Vec<String>,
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
    /// Version, or `None` if the package cannot be read.
    pub version: Option<String>,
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

/// Area of the roadmap.
#[derive(Debug, Clone, Serialize)]
pub struct AreaView {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the area is about.
    pub description: String,
    /// Topics in order.
    pub topics: Vec<TopicView>,
}

/// Whether the learner can work on a topic.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum TopicState {
    /// There is no package yet.
    Planned,
    /// The package is not released yet.
    Preparing,
    /// The package is open for learning.
    Open,
}

/// Topic of the roadmap.
#[derive(Debug, Clone, Serialize)]
pub struct TopicView {
    /// Identifier of the package, also before it exists.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the topic is for.
    pub why: String,
    /// Whether the area cannot do without it.
    pub core: bool,
    /// Whether the learner can work on it.
    pub state: TopicState,
    /// Whether the learner has begun.
    pub started: bool,
    /// What is done, and what is missing.
    pub completion: Completion,
}

impl TopicView {
    fn new(topic: &Topic, entries: &[Entry], events: &[Event]) -> Self {
        let entry = entries.iter().find(|entry| entry.id == topic.id);
        let history = History::of(events, &topic.id);
        Self {
            id: topic.id.clone(),
            title: entry.map_or_else(|| topic.title.clone(), Entry::title),
            why: topic.why.clone(),
            core: topic.core,
            state: match entry {
                None => TopicState::Planned,
                Some(entry) if entry.is_open() => TopicState::Open,
                Some(_) => TopicState::Preparing,
            },
            started: history.last_activity.is_some(),
            completion: history.completion(),
        }
    }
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
                    title: entry.title(),
                    version: package.map(|package| package.manifest.version.clone()),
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

        let roadmap = state.areas();
        LibraryView {
            fetched: git::is_copy(&state.data.shelves().library),
            packages,
            areas: roadmap
                .areas
                .iter()
                .map(|area| AreaView {
                    id: area.id.clone(),
                    title: area.title.clone(),
                    description: area.description.clone(),
                    topics: area
                        .topics
                        .iter()
                        .map(|topic| TopicView::new(topic, entries, &events))
                        .collect(),
                })
                .collect(),
            next: roadmap.next,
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
    /// Topics that could follow.
    pub follow_ups: Vec<FollowUpView>,
    /// What is missing for the cheat sheet.
    pub completion: CompletionView,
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
    /// Parts that the learner wants to work through, or `None` before the choice.
    pub plan: Option<BTreeSet<Part>>,
    /// Completed quizzes and refreshers.
    pub sessions: Vec<SessionRecord>,
    /// Sections behind the wrong and unsure answers of the last finished quiz.
    pub revisit: Vec<quiz::Review>,
}

/// Topic that could follow a package.
#[derive(Debug, Clone, Serialize)]
pub struct FollowUpView {
    /// Name.
    pub title: String,
    /// Why it is a useful next topic.
    pub why: String,
    /// Package on this topic, if it is open for learning.
    pub package: Option<String>,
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

impl ClaimView {
    fn new(claim: &Claim) -> Self {
        Self {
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
        }
    }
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
pub fn package(state: &AppState, package: &Package) -> Result<PackageView> {
    let id = &package.manifest.id;
    let history = state.history(id)?;
    let figure = |path: &str| address(id, path);
    let document = |rendered: primer_core::markdown::Rendered| DocumentView {
        html: rendered.html,
        sections: rendered.sections,
    };
    Ok(PackageView {
        manifest: package.manifest.clone(),
        explainer: document(package.render_explainer(&figure)),
        case: document(package.render_case(&figure)),
        toy: ToyView {
            address: address(id, "toy/index.html"),
            script: package.toy_script.clone(),
        },
        follow_ups: state.with_library(|entries| follow_ups(package, entries)),
        completion: completion(state, package)?,
        claims: package.claims.iter().map(ClaimView::new).collect(),
        sources: package.sources.iter().map(SourceView::new).collect(),
        data: data(package),
        open_points: package.manifest.open_points.clone(),
        released: match &package.seal {
            Seal::Intact { sealed } | Seal::Changed { sealed, .. } => sealed.clone(),
            Seal::Missing => package.verification.completed.clone(),
        },
        parts: history.parts.keys().copied().collect(),
        plan: history.plan,
        sessions: history.sessions,
        revisit: revisit(state, package)?,
    })
}

/// Sections to read again after the last finished quiz, wrong answers first, each section once.
fn revisit(state: &AppState, package: &Package) -> Result<Vec<quiz::Review>> {
    let session = state.session(package, Mode::Quiz)?;
    let Some(session) = session.filter(Session::is_finished) else {
        return Ok(Vec::new());
    };
    let points = quiz::summarise(package, &session, &|path| path.to_owned()).revisit;
    let mut sections: Vec<quiz::Review> = Vec::new();
    for point in points {
        if !sections.contains(&point.review) {
            sections.push(point.review);
        }
    }
    Ok(sections)
}

/// Topics that could follow a package, with the packages that exist already.
fn follow_ups(package: &Package, entries: &[Entry]) -> Vec<FollowUpView> {
    let topics = package.manifest.follow_ups.iter();
    topics
        .map(|topic| FollowUpView {
            title: topic.title.clone(),
            why: topic.why.clone(),
            package: entries
                .iter()
                .find(|entry| {
                    entry.title().to_lowercase() == topic.title.to_lowercase() && entry.is_open()
                })
                .map(|entry| entry.id.clone()),
        })
        .collect()
}

/// How far a package is, and where its section of the cheat sheet stands.
#[derive(Debug, Clone, Serialize)]
pub struct CompletionView {
    /// Identifier of the area.
    pub area: String,
    /// Name of the area.
    pub title: String,
    /// What is done, and what is missing.
    pub completion: Completion,
}

/// Creates the view of the progress towards the cheat sheet.
pub fn completion(state: &AppState, package: &Package) -> Result<CompletionView> {
    let id = &package.manifest.id;
    let areas = state.areas();
    let area = areas.area_of(id);
    Ok(CompletionView {
        area: area.map(|area| area.id.clone()).unwrap_or_default(),
        title: area.map(|area| area.title.clone()).unwrap_or_default(),
        completion: state.history(id)?.completion(),
    })
}

/// Cheat sheet of an area. Only the sections of completed packages have content.
#[derive(Debug, Clone, Serialize)]
pub struct SheetView {
    /// Identifier of the area.
    pub id: String,
    /// Name of the area.
    pub title: String,
    /// What the area is about.
    pub description: String,
    /// Sections of completed packages.
    pub sections: Vec<SheetSection>,
    /// Topics whose section is still closed.
    pub closed: Vec<TopicView>,
    /// Whether all core topics are completed, so that the methods can be compared.
    pub comparison: bool,
}

/// Section of a cheat sheet. All texts are HTML, except the code.
#[derive(Debug, Clone, Serialize)]
pub struct SheetSection {
    /// Identifier of the package.
    pub id: String,
    /// Title of the package.
    pub title: String,
    /// Version of the package.
    pub version: String,
    /// The question that the method answers.
    pub question: String,
    /// Data and conditions.
    pub needs: String,
    /// The result with its scale.
    pub gives: String,
    /// When another method fits better.
    pub alternative: String,
    /// The formula with its symbols.
    pub formula: String,
    /// R lines to copy.
    pub code: String,
    /// Sign, size and uncertainty.
    pub reading: String,
    /// Typical mistakes.
    pub mistakes: String,
    /// Model text for the methods section.
    pub paper: String,
    /// Full references to cite.
    pub references: Vec<SourceView>,
    /// Statements that the section names.
    pub claims: Vec<ClaimView>,
    /// Sources of these statements.
    pub sources: Vec<SourceView>,
}

/// Creates the cheat sheet of an area.
pub fn sheet(state: &AppState, area: &str) -> Result<SheetView> {
    let areas = state.areas();
    let area = areas
        .area(area)
        .ok_or_else(|| Problem::new(Kind::Input, "This area does not exist."))?;
    let (events, _) = state.events()?;
    let topics: Vec<TopicView> = state.with_library(|entries| {
        area.topics
            .iter()
            .map(|topic| TopicView::new(topic, entries, &events))
            .collect()
    });
    let is_open = |topic: &TopicView| topic.state == TopicState::Open && topic.completion.complete;
    let mut core = topics.iter().filter(|topic| topic.core).peekable();
    let comparison = core.peek().is_some() && core.all(is_open);
    let (open, closed): (Vec<_>, Vec<_>) = topics.into_iter().partition(is_open);
    Ok(SheetView {
        id: area.id.clone(),
        title: area.title.clone(),
        description: area.description.clone(),
        sections: open
            .iter()
            .map(|topic| Ok(section(&state.package(&topic.id)?)))
            .collect::<Result<_>>()?,
        closed,
        comparison,
    })
}

fn section(package: &Package) -> SheetSection {
    let sheet = &package.sheet;
    let named = sheet.summary().claims;
    let claims: Vec<&Claim> = named.iter().filter_map(|id| package.claim(id)).collect();
    let used: BTreeSet<&str> = claims
        .iter()
        .flat_map(|claim| claim.support.iter().map(|support| support.source.as_str()))
        .collect();
    let source = |id: &str| package.source(id).map(SourceView::new);
    SheetSection {
        id: package.manifest.id.clone(),
        title: package.manifest.title.clone(),
        version: package.manifest.version.clone(),
        question: sheet.html(SheetField::Question),
        needs: sheet.html(SheetField::Needs),
        gives: sheet.html(SheetField::Gives),
        alternative: sheet.html(SheetField::Alternative),
        formula: sheet.html(SheetField::Formula),
        code: sheet.code().unwrap_or_default().to_owned(),
        reading: sheet.html(SheetField::Reading),
        mistakes: sheet.html(SheetField::Mistakes),
        paper: sheet.html(SheetField::Paper),
        references: sheet.references().filter_map(source).collect(),
        claims: claims.into_iter().map(ClaimView::new).collect(),
        sources: used.into_iter().filter_map(source).collect(),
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
