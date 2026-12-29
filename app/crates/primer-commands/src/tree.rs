//! The skill tree as the interface receives it: what is completed, what can be started, and what waits.

use jiff::{SignedDuration, Timestamp};
use primer_core::library::Entry;
use primer_core::progress::{Completion, Event, History};
use primer_core::tree::{Topic, Tree};
use primer_core::tutor::{Neighbour, Surroundings};
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet};

/// Largest number of next steps.
const STEPS: usize = 3;

/// Largest number of started primers among the next steps.
const UNDERWAY: usize = 2;

/// Time after which a finished primer is worth refreshing.
const REFRESH_AFTER: SignedDuration = SignedDuration::from_hours(30 * 24);

/// Area or section by name.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct Named {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
}

/// Area of the skill tree.
#[derive(Debug, Clone, Serialize)]
pub struct AreaView {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the area is about.
    pub description: String,
    /// Sections in order.
    pub sections: Vec<SectionView>,
}

/// Section of an area.
#[derive(Debug, Clone, Serialize)]
pub struct SectionView {
    /// Identifier.
    pub id: String,
    /// Name.
    pub title: String,
    /// The question that its primers answer together.
    pub question: String,
    /// Primers in order.
    pub primers: Vec<TopicView>,
}

/// Whether the learner can work on a primer.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum TopicState {
    /// There is no package yet.
    Planned,
    /// The package is not released yet.
    Preparing,
    /// The package is released, and its foundations are not completed.
    Locked,
    /// The package is open for learning.
    Open,
}

/// Primer in the skill tree.
#[derive(Debug, Clone, Serialize)]
pub struct TopicView {
    /// Identifier of the package, also before it exists.
    pub id: String,
    /// Name.
    pub title: String,
    /// What the primer is for.
    pub why: String,
    /// Whether it shows the field of its section.
    pub overview: bool,
    /// Whether the learner can work on it.
    pub state: TopicState,
    /// Whether the learner has begun.
    pub started: bool,
    /// What is done, and what is missing.
    pub completion: Completion,
    /// Primers on which it builds directly, the closest one first.
    pub builds_on: Vec<String>,
    /// Those of them that still have to be completed.
    pub waits_for: Vec<Named>,
    /// Primers that help with this one and lock nothing.
    pub after: Vec<Named>,
    /// Primers that stay locked until this one is completed.
    pub waiting: Vec<Named>,
}

/// Where a primer stands, and its neighbours in the tree.
#[derive(Debug, Clone, Serialize)]
pub struct PlaceView {
    /// Its area.
    pub area: Named,
    /// Its section.
    pub section: Named,
    /// The primer.
    pub primer: TopicView,
    /// Primers on which it builds directly.
    pub builds_on: Vec<TopicView>,
    /// Primers that help with it.
    pub after: Vec<TopicView>,
    /// Primers that build directly on it.
    pub leads_to: Vec<TopicView>,
}

/// What the learner could do next with a primer.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum StepKind {
    /// Go on with a started primer.
    Continue,
    /// Begin with a new one.
    Start,
    /// Refresh one that was finished some time ago.
    Refresh,
}

/// Next step for the learner.
#[derive(Debug, Clone, PartialEq, Eq, Serialize)]
pub struct NextStep {
    /// Identifier of the package.
    pub id: String,
    /// What to do with it.
    pub kind: StepKind,
}

/// The skill tree together with the library and the record of the learner.
pub struct Overview<'a> {
    tree: &'a Tree,
    entries: &'a [Entry],
    histories: BTreeMap<&'a str, History>,
    /// Packages with work of the learner that is no event of the record.
    practised: BTreeSet<String>,
    open_all: bool,
}

impl<'a> Overview<'a> {
    /// Brings tree, library and record together. With `open_all`, no primer waits for its foundations.
    pub fn new(
        tree: &'a Tree,
        entries: &'a [Entry],
        events: &[Event],
        practised: BTreeSet<String>,
        open_all: bool,
    ) -> Self {
        let histories = entries
            .iter()
            .map(|entry| (entry.id.as_str(), History::of(events, &entry.id)))
            .collect();
        Self {
            tree,
            entries,
            histories,
            practised,
            open_all,
        }
    }

    fn entry(&self, id: &str) -> Option<&Entry> {
        self.entries.iter().find(|entry| entry.id == id)
    }

    fn is_released(&self, id: &str) -> bool {
        self.entry(id).is_some_and(Entry::is_open)
    }

    fn has_started(&self, id: &str) -> bool {
        self.last_activity(id).is_some() || self.practised.contains(id)
    }

    fn last_activity(&self, id: &str) -> Option<Timestamp> {
        self.histories.get(id)?.last_activity
    }

    fn completion(&self, id: &str) -> Completion {
        let history = self.histories.get(id);
        history.map(History::completion).unwrap_or_default()
    }

    /// Whether the learner has reached what they wanted: the whole primer, or their own plan. A plan is not
    /// the end as long as another primer waits for the rest.
    fn is_finished(&self, id: &str) -> bool {
        self.histories.get(id).is_some_and(|history| {
            let plan_is_done =
                |plan: &BTreeSet<_>| plan.iter().all(|part| history.parts.contains_key(part));
            history.completion().complete
                || history.plan.as_ref().is_some_and(plan_is_done) && self.waiting(id).is_empty()
        })
    }

    /// Released primers that wait for this one.
    fn waiting(&self, id: &str) -> Vec<&Topic> {
        let successors = self.tree.successors(id).into_iter();
        successors
            .filter(|topic| self.is_released(&topic.id))
            .filter(|topic| self.waits_for(&topic.id).iter().any(|other| other.id == id))
            .collect()
    }

    /// Name of a primer. The package has the latest one.
    fn title(&self, topic: &Topic) -> String {
        self.entry(&topic.id)
            .map_or_else(|| topic.title.clone(), Entry::title)
    }

    fn named_all(&self, topics: &[&Topic]) -> Vec<Named> {
        let named = |topic: &&Topic| Named {
            id: topic.id.clone(),
            title: self.title(topic),
        };
        topics.iter().map(named).collect()
    }

    /// Released foundations that the learner has not completed. A foundation without a released package
    /// cannot be completed, so it holds nobody up. Whoever has begun a primer can always go on.
    fn waits_for(&self, id: &str) -> Vec<&Topic> {
        if self.open_all || self.has_started(id) {
            return Vec::new();
        }
        self.tree
            .foundations(id)
            .into_iter()
            .filter(|topic| self.is_released(&topic.id) && !self.completion(&topic.id).complete)
            .collect()
    }

    fn topic(&self, topic: &Topic) -> TopicView {
        let id = topic.id.as_str();
        let entry = self.entry(id);
        let waits_for = self.waits_for(id);
        TopicView {
            id: id.to_owned(),
            title: self.title(topic),
            why: topic.why.clone(),
            overview: topic.overview,
            state: match entry {
                None => TopicState::Planned,
                Some(entry) if !entry.is_open() => TopicState::Preparing,
                Some(_) if waits_for.is_empty() => TopicState::Open,
                Some(_) => TopicState::Locked,
            },
            started: self.has_started(id),
            completion: self.completion(id),
            builds_on: self
                .tree
                .foundations(id)
                .iter()
                .map(|topic| topic.id.clone())
                .collect(),
            waits_for: self.named_all(&waits_for),
            after: self.named_all(&self.tree.helpers(id)),
            waiting: self.named_all(&self.waiting(id)),
        }
    }

    fn topics(&self, topics: &[&Topic]) -> Vec<TopicView> {
        topics.iter().map(|topic| self.topic(topic)).collect()
    }

    /// All areas with their sections and primers.
    pub fn areas(&self) -> Vec<AreaView> {
        let areas = self.tree.areas.iter();
        areas
            .map(|area| AreaView {
                id: area.id.clone(),
                title: area.title.clone(),
                description: area.description.clone(),
                sections: area
                    .sections
                    .iter()
                    .map(|section| SectionView {
                        id: section.id.clone(),
                        title: section.title.clone(),
                        question: section.question.clone(),
                        primers: self.topics(&section.primers.iter().collect::<Vec<_>>()),
                    })
                    .collect(),
            })
            .collect()
    }

    /// Finds a primer by one of its titles.
    pub fn named(&self, title: &str) -> Option<TopicView> {
        let place = self.tree.named(title)?;
        Some(self.topic(place.topic))
    }

    /// Place of a primer with its neighbours.
    pub fn place(&self, id: &str) -> Option<PlaceView> {
        let place = self.tree.find(id)?;
        let named = |id: &str, title: &str| Named {
            id: id.to_owned(),
            title: title.to_owned(),
        };
        Some(PlaceView {
            area: named(&place.area.id, &place.area.title),
            section: named(&place.section.id, &place.section.title),
            primer: self.topic(place.topic),
            builds_on: self.topics(&self.tree.foundations(id)),
            after: self.topics(&self.tree.helpers(id)),
            leads_to: self.topics(&self.tree.successors(id)),
        })
    }

    /// What the tutor hears about the place of a primer.
    pub fn surroundings(&self, id: &str) -> Surroundings {
        let Some(place) = self.tree.find(id) else {
            return Surroundings::default();
        };
        let neighbours = |topics: Vec<&Topic>| -> Vec<Neighbour> {
            topics
                .into_iter()
                .map(|topic| Neighbour {
                    id: topic.id.clone(),
                    title: self.title(topic),
                    why: topic.why.clone(),
                    released: self.is_released(&topic.id),
                })
                .collect()
        };
        Surroundings {
            section: place.section.title.clone(),
            question: place.section.question.clone(),
            before: neighbours(self.tree.foundations(id)),
            after: neighbours(self.tree.successors(id)),
        }
    }

    /// What to do next: started primers first, the latest one at the top, then new ones, and one that was
    /// finished long ago.
    pub fn next_steps(&self, now: Timestamp) -> Vec<NextStep> {
        let topics: Vec<TopicView> = self
            .tree
            .positions()
            .map(|place| self.topic(place.topic))
            .filter(|topic| topic.state == TopicState::Open)
            .collect();
        let (started, new): (Vec<_>, Vec<_>) = topics.into_iter().partition(|topic| topic.started);
        let (finished, mut underway): (Vec<_>, Vec<_>) = started
            .into_iter()
            .partition(|topic| self.is_finished(&topic.id));

        underway.sort_by_key(|topic| std::cmp::Reverse(self.last_activity(&topic.id)));
        underway.truncate(UNDERWAY);
        let old = finished
            .into_iter()
            .filter_map(|topic| Some((self.last_activity(&topic.id)?, topic)))
            .filter(|(last, _)| now.duration_since(*last) >= REFRESH_AFTER)
            .min_by_key(|(last, _)| *last)
            .map(|(_, topic)| topic);
        // A primer that a completed one has opened comes before the others
        let (mut fresh, others): (Vec<_>, Vec<_>) = new.into_iter().partition(|topic| {
            let mut foundations = topic.builds_on.iter();
            foundations.any(|id| self.completion(id).complete)
        });
        fresh.extend(others);
        fresh.truncate(STEPS - underway.len() - usize::from(old.is_some()));

        let step = |kind| move |topic: TopicView| NextStep { id: topic.id, kind };
        underway
            .into_iter()
            .map(step(StepKind::Continue))
            .chain(fresh.into_iter().map(step(StepKind::Start)))
            .chain(old.into_iter().map(step(StepKind::Refresh)))
            .collect()
    }

    /// Released primers that build on this one and that the learner can start now.
    pub fn opened_by(&self, id: &str) -> Vec<TopicView> {
        if !self.completion(id).complete {
            return Vec::new();
        }
        let successors = self.topics(&self.tree.successors(id));
        let is_new = |topic: &TopicView| topic.state == TopicState::Open && !topic.started;
        successors.into_iter().filter(is_new).collect()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use primer_core::Package;
    use primer_core::library::Card;
    use primer_core::package::{Part, Release};
    use primer_core::progress::EventKind;
    use primer_core::quiz::Mode;
    use primer_core::tree::{Area, Section};
    use std::path::Path;
    use uuid::Uuid;

    /// Tree with two sections: `base` leads to `line` and `curve`, `line` leads to `expert`, which also
    /// builds on `other` in the second section. `planned` has no package, and `late` builds on it.
    struct Learner {
        tree: Tree,
        entries: Vec<Entry>,
        events: Vec<Event>,
        practised: BTreeSet<String>,
        open_all: bool,
    }

    const DAY: i64 = 24 * 3600;

    impl Learner {
        fn new() -> Self {
            let topic = |id: &str, builds_on: &[&str]| Topic {
                id: id.to_owned(),
                title: id.to_owned(),
                builds_on: builds_on.iter().map(|&id| id.to_owned()).collect(),
                ..Topic::default()
            };
            let section = |id: &str, primers: Vec<Topic>| Section {
                id: id.to_owned(),
                title: id.to_owned(),
                question: "?".to_owned(),
                primers,
            };
            let first = vec![
                topic("base", &[]),
                topic("line", &["base"]),
                topic("curve", &["base"]),
                topic("expert", &["line", "other"]),
            ];
            let second = vec![
                topic("planned", &[]),
                topic("late", &["planned"]),
                topic("other", &[]),
                topic("draft", &["base"]),
            ];
            let tree = Tree {
                next: vec!["planned".to_owned()],
                areas: vec![Area {
                    id: "area".to_owned(),
                    title: "Area".to_owned(),
                    description: String::new(),
                    sections: vec![section("one", first), section("two", second)],
                }],
            };
            let example = Path::new(env!("CARGO_MANIFEST_DIR"))
                .join("../../../fixtures/valid/arithmetic-mean");
            let card = Card::of(&Package::load(&example).expect("the example can be read"));
            let entry = |id: &str| {
                let title = id.to_owned();
                Entry::listed(
                    id.to_owned(),
                    Card {
                        title,
                        ..card.clone()
                    },
                )
            };
            let mut entries: Vec<Entry> =
                ["base", "line", "curve", "expert", "late", "other", "draft"]
                    .map(entry)
                    .into();
            if let Some(Ok(card)) = entries.last_mut().map(|entry| entry.card.as_mut()) {
                card.release = Release::InReview;
            }
            Self {
                tree,
                entries,
                events: Vec::new(),
                practised: BTreeSet::new(),
                open_all: false,
            }
        }

        fn note(&mut self, day: i64, id: &str, kind: EventKind) {
            self.events.push(Event {
                at: Timestamp::from_second(day * DAY).expect("a time"),
                package: id.to_owned(),
                version: "1.0.0".to_owned(),
                kind,
            });
        }

        fn begin(&mut self, day: i64, id: &str) {
            self.note(
                day,
                id,
                EventKind::PartMarked {
                    part: Part::Explainer,
                    done: true,
                },
            );
        }

        fn complete(&mut self, day: i64, id: &str) {
            let finished = EventKind::SessionFinished {
                session: Uuid::nil(),
                mode: Mode::Quiz,
                score: 3.0,
                total: 4,
            };
            self.note(day, id, finished);
            self.note(
                day,
                id,
                EventKind::PartMarked {
                    part: Part::Practice,
                    done: true,
                },
            );
        }

        fn overview(&self) -> Overview<'_> {
            let practised = self.practised.clone();
            Overview::new(
                &self.tree,
                &self.entries,
                &self.events,
                practised,
                self.open_all,
            )
        }

        fn state(&self, id: &str) -> (TopicState, Vec<String>) {
            let primer = self.overview().place(id).expect("known").primer;
            let names = primer.waits_for.into_iter().map(|topic| topic.title);
            (primer.state, names.collect())
        }

        fn steps(&self, day: i64) -> Vec<(StepKind, String)> {
            let now = Timestamp::from_second(day * DAY).expect("a time");
            let steps = self.overview().next_steps(now).into_iter();
            steps.map(|step| (step.kind, step.id)).collect()
        }
    }

    fn names(topics: &[TopicView]) -> Vec<&str> {
        topics.iter().map(|topic| topic.id.as_str()).collect()
    }

    #[test]
    fn a_primer_opens_when_its_foundations_are_completed() {
        let mut learner = Learner::new();
        assert_eq!(learner.state("base"), (TopicState::Open, vec![]));
        assert_eq!(
            learner.state("line"),
            (TopicState::Locked, vec!["base".to_owned()])
        );
        let waits = vec!["line".to_owned(), "other".to_owned()];
        assert_eq!(learner.state("expert"), (TopicState::Locked, waits));
        let waiting = learner
            .overview()
            .place("base")
            .expect("known")
            .primer
            .waiting;
        let ids: Vec<&str> = waiting.iter().map(|other| other.id.as_str()).collect();
        assert_eq!(ids, ["line", "curve"], "drafts do not wait");

        learner.begin(1, "base");
        assert_eq!(
            learner.state("line").0,
            TopicState::Locked,
            "begun is not completed"
        );
        learner.complete(2, "base");
        assert_eq!(learner.state("line"), (TopicState::Open, vec![]));
        learner.complete(3, "line");
        assert_eq!(learner.state("expert").1, ["other"]);
        learner.complete(4, "other");
        assert_eq!(learner.state("expert").0, TopicState::Open);
    }

    #[test]
    fn a_foundation_without_a_released_package_holds_nobody_up() {
        let mut learner = Learner::new();
        assert_eq!(learner.state("planned").0, TopicState::Planned);
        assert_eq!(learner.state("draft").0, TopicState::Preparing);
        assert_eq!(learner.state("late"), (TopicState::Open, vec![]));
        // Its release locks the primer only for those who have not begun it
        let card = learner.entries[0].card.clone().expect("a card");
        learner
            .entries
            .push(Entry::listed("planned".to_owned(), card));
        assert_eq!(learner.state("late").0, TopicState::Locked);
        learner.begin(1, "late");
        assert_eq!(learner.state("late"), (TopicState::Open, vec![]));
    }

    #[test]
    fn whoever_has_opened_a_part_or_written_code_can_always_go_on() {
        let mut learner = Learner::new();
        let part = Part::Explainer;
        learner.note(1, "line", EventKind::PartOpened { part });
        assert_eq!(learner.state("line"), (TopicState::Open, vec![]));
        learner.practised.insert("curve".to_owned());
        assert_eq!(learner.state("curve"), (TopicState::Open, vec![]));
        let steps = learner.steps(2);
        assert_eq!(steps[0], (StepKind::Continue, "line".to_owned()));
        assert_eq!(steps[1], (StepKind::Continue, "curve".to_owned()));
    }

    #[test]
    fn a_finished_plan_is_not_the_end_while_others_wait() {
        let mut learner = Learner::new();
        let parts: BTreeSet<Part> = [Part::Explainer].into();
        for id in ["base", "late"] {
            let parts = parts.clone();
            learner.note(1, id, EventKind::PlanChosen { parts });
            learner.begin(2, id);
        }
        // Two primers wait for `base`, and none for `late`
        let steps = learner.steps(3);
        assert_eq!(steps[0], (StepKind::Continue, "base".to_owned()));
        assert!(steps.iter().all(|(_, id)| id != "late"));
        learner.open_all = true;
        assert!(learner.steps(3).iter().all(|(_, id)| id != "base"));
    }

    #[test]
    fn all_primers_can_be_opened_by_a_setting() {
        let mut learner = Learner::new();
        learner.open_all = true;
        assert_eq!(learner.state("expert"), (TopicState::Open, vec![]));
        assert_eq!(learner.state("planned").0, TopicState::Planned);
    }

    #[test]
    fn the_place_names_the_neighbours_of_a_primer() {
        let learner = Learner::new();
        let place = learner.overview().place("line").expect("known");
        assert_eq!(
            (place.area.title.as_str(), place.section.id.as_str()),
            ("Area", "one")
        );
        assert_eq!(names(&place.builds_on), ["base"]);
        assert_eq!(names(&place.leads_to), ["expert"]);
        assert!(learner.overview().place("unknown").is_none());
        let named = learner.overview().named("Line").expect("known");
        assert_eq!(named.id, "line");
        assert!(learner.overview().named("Unknown").is_none());
        let areas = learner.overview().areas();
        assert_eq!(
            names(&areas[0].sections[1].primers),
            ["planned", "late", "other", "draft"]
        );
    }

    #[test]
    fn a_completed_primer_names_what_it_has_opened() {
        let mut learner = Learner::new();
        assert!(learner.overview().opened_by("base").is_empty());
        learner.complete(1, "base");
        assert_eq!(
            names(&learner.overview().opened_by("base")),
            ["line", "curve"]
        );
        learner.begin(2, "curve");
        assert_eq!(names(&learner.overview().opened_by("base")), ["line"]);
        learner.complete(3, "line");
        assert!(
            learner.overview().opened_by("line").is_empty(),
            "it waits for another one"
        );
    }

    #[test]
    fn the_next_steps_follow_the_learner() {
        use StepKind::{Continue, Refresh, Start};
        let step = |kind, id: &str| (kind, id.to_owned());
        let mut learner = Learner::new();
        // At first, what builds on nothing, in the order of the tree
        assert_eq!(
            learner.steps(1),
            [
                step(Start, "base"),
                step(Start, "late"),
                step(Start, "other")
            ]
        );
        learner.begin(1, "late");
        learner.complete(2, "base");
        // Then what is begun, and what was just opened
        assert_eq!(
            learner.steps(3),
            [
                step(Continue, "late"),
                step(Start, "line"),
                step(Start, "curve")
            ]
        );
        learner.begin(4, "line");
        learner.begin(5, "curve");
        assert_eq!(
            learner.steps(6),
            [
                step(Continue, "curve"),
                step(Continue, "line"),
                step(Start, "other")
            ]
        );
        // A month later, the finished one is worth a refresher
        assert_eq!(
            learner.steps(40),
            [
                step(Continue, "curve"),
                step(Continue, "line"),
                step(Refresh, "base")
            ]
        );
        // Whoever wanted only the quiz is done with it
        learner.note(
            41,
            "curve",
            EventKind::PlanChosen {
                parts: [Part::Explainer].into(),
            },
        );
        assert_eq!(
            learner.steps(42),
            [
                step(Continue, "line"),
                step(Continue, "late"),
                step(Refresh, "base")
            ]
        );
    }
}
