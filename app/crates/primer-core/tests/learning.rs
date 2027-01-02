//! Tests of quizzes, refreshers and the tutor's teaching material with a complete package.

use jiff::Timestamp;
use primer_core::Package;
use primer_core::package::{QuestionKind, ReadDepth, Release};
use primer_core::practice::Workbook;
use primer_core::progress::{self, Event, EventKind, History};
use primer_core::quiz::{
    self, Answer, AnswerError, Confidence, CriterionResult, Marker, Marking, Mode, Session, Verdict,
};
use primer_core::tutor::{
    self, AttachedStep, Neighbour, Situation, Surroundings, Work, instructions, message,
};
use std::path::Path;
use uuid::Uuid;

fn package() -> Package {
    let folder =
        Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../fixtures/valid/arithmetic-mean");
    Package::load(&folder).expect("the example is valid")
}

/// Leaves the addresses of pictures as they are.
fn same(path: &str) -> String {
    path.to_owned()
}

fn rng() -> fastrand::Rng {
    fastrand::Rng::with_seed(7)
}

fn start(package: &Package) -> Session {
    Session::start(
        package,
        Mode::Quiz,
        &quiz::quiz_questions(package),
        &mut rng(),
    )
}

fn marking(verdicts: &[Verdict]) -> Marking {
    Marking {
        by: Marker::Tutor,
        criteria: verdicts
            .iter()
            .enumerate()
            .map(|(index, &verdict)| CriterionResult {
                id: format!("r{}", index + 1),
                verdict,
                reason: String::new(),
                evidence: String::new(),
            })
            .collect(),
        advice: String::new(),
    }
}

fn close(left: f64, right: f64) -> bool {
    (left - right).abs() < 1e-12
}

#[test]
fn the_quiz_contains_the_core_questions_in_order() {
    let package = package();
    let session = start(&package);
    let ids: Vec<&str> = session
        .items
        .iter()
        .map(|item| item.question.as_str())
        .collect();
    assert_eq!(ids, ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8"]);
    assert!(session.fits(&package));
    let mut options = session.items[0].options.clone();
    options.sort();
    assert_eq!(options, ["a", "b", "c"]);
}

#[test]
fn the_key_of_an_open_question_is_never_shown() {
    let package = package();
    let session = start(&package);
    let teaching = instructions(&package, &Surroundings::default());
    for item in &session.items {
        let question = package.question(&item.question).expect("known question");
        let view =
            serde_json::to_string(&quiz::view(&package, item, &same).expect("view")).expect("JSON");
        let mut secrets: Vec<&str> = vec![&question.explanation];
        secrets.extend(
            question
                .options
                .iter()
                .flatten()
                .map(|option| option.feedback.as_str()),
        );
        secrets.extend(
            question
                .slips
                .iter()
                .flatten()
                .map(|slip| slip.feedback.as_str()),
        );
        secrets.extend(
            question
                .rubric
                .iter()
                .flatten()
                .map(|entry| entry.criterion.as_str()),
        );
        secrets.extend(question.model_answer.as_deref());
        for secret in secrets.into_iter().filter(|secret| secret.len() > 10) {
            assert!(!view.contains(secret), "{} shows \"{secret}\"", question.id);
            assert!(
                !teaching.contains(secret),
                "the tutor knows \"{secret}\" of {}",
                question.id
            );
        }
        assert!(
            !view.contains("\"correct\"") && !view.contains("\"answer\""),
            "{view}"
        );
        assert!(view.contains("\"feedback\":null"));
    }
}

#[test]
fn pictures_in_questions_get_an_address() {
    let mut package = package();
    package.questions[0].prompt = "![A curve](figures/curve.svg)\n\nWhat does it show?".into();
    let session = start(&package);
    let address = |path: &str| format!("package://localhost/test/{path}");
    let view = quiz::view(&package, &session.items[0], &address).expect("view");
    assert!(
        view.prompt
            .contains(r#"src="package://localhost/test/figures/curve.svg""#),
        "{}",
        view.prompt
    );
}

#[test]
fn choice_and_number_answers_are_marked() {
    let package = package();
    let mut session = start(&package);
    let right = session
        .answer(
            &package,
            "Q1",
            Answer::Choice("b".into()),
            Confidence::Certain,
        )
        .expect("markable");
    assert!(right.correct && close(right.score, 1.0));

    let slip = session
        .answer(
            &package,
            "Q2",
            Answer::Number("33".into()),
            Confidence::FairlySure,
        )
        .expect("markable");
    assert!(!slip.correct);
    assert_eq!(slip.slip, Some(1));
    let view = quiz::view(&package, &session.items[1], &same).expect("view");
    let feedback = view.feedback.expect("answered");
    assert_eq!(feedback.slip.as_deref(), Some("<p>This is the sum.</p>\n"));
    assert_eq!(feedback.expected.as_deref(), Some("11.0"));
    assert_eq!(feedback.review.title, "Extreme values");

    let with_unit = session
        .answer(
            &package,
            "Q5",
            Answer::Number("9,0 points".into()),
            Confidence::Unsure,
        )
        .expect("markable");
    assert!(with_unit.correct);
}

#[test]
fn text_answers_follow_the_weights_of_the_rubric() {
    let package = package();
    let mut session = start(&package);
    let mut answer = |question: &str, verdicts: &[Verdict]| {
        session
            .submit_text(
                &package,
                question,
                " My answer. ",
                Confidence::Unsure,
                false,
            )
            .expect("storable");
        session
            .mark_draft(&package, question, marking(verdicts))
            .expect("markable")
            .clone()
    };
    // Q3 has criteria with two and one point: (2 * 1 + 1 * 0.5) / 3.
    let outcome = answer("Q3", &[Verdict::Met, Verdict::Partly]);
    assert!(close(outcome.score, 2.5 / 3.0) && outcome.correct);
    assert_eq!(outcome.answer, Answer::Text("My answer.".into()));
    assert_eq!(outcome.confidence, Confidence::Unsure);

    let outcome = answer("Q6", &[Verdict::Met, Verdict::Missing]);
    assert!(close(outcome.score, 0.5) && !outcome.correct);
}

#[test]
fn the_text_is_fixed_once_the_rubric_is_open() {
    let package = package();
    let mut session = start(&package);
    let sure = Confidence::Certain;
    let view = |session: &Session| quiz::view(&package, &session.items[2], &same).expect("view");

    session
        .submit_text(&package, "Q3", "First.", sure, false)
        .expect("storable");
    session
        .submit_text(&package, "Q3", "Second.", sure, false)
        .expect("still open");
    assert_eq!(view(&session).self_marking, None);

    session
        .submit_text(&package, "Q3", "Third.", sure, true)
        .expect("storable");
    let shown = view(&session).self_marking.expect("rubric is open");
    assert_eq!(shown.rubric.len(), 2);
    assert!(shown.model_answer.contains("Each value enters the sum"));
    let late = session.submit_text(&package, "Q3", "Fourth.", sure, false);
    assert_eq!(late, Err(AnswerError::Revealed));

    let outcome = session
        .mark_draft(&package, "Q3", marking(&[Verdict::Met, Verdict::Met]))
        .expect("markable");
    assert_eq!(outcome.answer, Answer::Text("Third.".into()));
}

#[test]
fn unusable_answers_are_rejected_and_change_nothing() {
    let package = package();
    let mut session = start(&package);
    let before = session.clone();
    let sure = Confidence::Certain;
    let cases = [
        ("Q1", Answer::Choice("z".into()), AnswerError::UnknownOption),
        ("Q1", Answer::Number("5".into()), AnswerError::WrongType),
        ("Q2", Answer::Number("many".into()), AnswerError::NotANumber),
        ("Q3", Answer::Text("text".into()), AnswerError::WrongType),
        (
            "Q9",
            Answer::Number("15".into()),
            AnswerError::UnknownQuestion,
        ),
    ];
    for (question, answer, expected) in cases {
        assert_eq!(
            session.answer(&package, question, answer, sure),
            Err(expected)
        );
    }
    assert_eq!(
        session.submit_text(&package, "Q3", "  ", sure, false),
        Err(AnswerError::Empty)
    );
    assert_eq!(
        session.submit_text(&package, "Q1", "text", sure, false),
        Err(AnswerError::WrongType)
    );
    let complete = marking(&[Verdict::Met, Verdict::Met]);
    assert_eq!(
        session.mark_draft(&package, "Q3", complete),
        Err(AnswerError::Empty)
    );
    assert_eq!(session, before);

    session
        .submit_text(&package, "Q3", "text", sure, false)
        .expect("storable");
    let incomplete = marking(&[Verdict::Met]);
    assert_eq!(
        session.mark_draft(&package, "Q3", incomplete),
        Err(AnswerError::WrongMarking)
    );

    let answer = Answer::Choice("a".into());
    session
        .answer(&package, "Q1", answer.clone(), sure)
        .expect("markable");
    assert_eq!(
        session.answer(&package, "Q1", answer, sure),
        Err(AnswerError::AlreadyAnswered)
    );
    assert_eq!(
        session.open_hint(&package, "Q1"),
        Err(AnswerError::AlreadyAnswered)
    );
}

#[test]
fn input_that_was_not_submitted_is_kept() {
    let package = package();
    let mut session = start(&package);
    let keep = |session: &mut Session, question: &str, text: &str, confidence| {
        session.keep_draft(question, text.into(), confidence)
    };
    keep(&mut session, "Q1", "b", None).expect("open question");
    keep(
        &mut session,
        "Q3",
        "The mean uses",
        Some(Confidence::Unsure),
    )
    .expect("open question");
    session.keep_recall("Sum by number".into(), false);

    // The program starts again
    let text = serde_json::to_string(&session).expect("JSON");
    let mut session: Session = serde_json::from_str(&text).expect("readable");
    let view = |session: &Session, index: usize| {
        quiz::view(&package, &session.items[index], &same)
            .expect("view")
            .draft
    };
    assert_eq!(view(&session, 0).expect("kept").text, "b");
    let draft = view(&session, 2).expect("kept");
    assert_eq!(draft.confidence, Some(Confidence::Unsure));
    assert_eq!(session.recall.text, "Sum by number");

    // An answer replaces the draft, and the comparison fixes the recall
    let answer = Answer::Choice("b".into());
    session
        .answer(&package, "Q1", answer, Confidence::Certain)
        .expect("markable");
    assert_eq!(view(&session, 0), None);
    let late = keep(&mut session, "Q1", "a", None);
    assert_eq!(late, Err(AnswerError::AlreadyAnswered));
    session.keep_recall("Sum by number.".into(), true);
    session.keep_recall("Looked up".into(), false);
    assert_eq!(session.recall.text, "Sum by number.");
}

#[test]
fn a_new_version_ends_a_session_only_if_it_changes_a_question() {
    let mut package = package();
    let session = start(&package);
    package.manifest.version = "1.0.1".into();
    package.questions[0].explanation = "Corrected.".into();
    package.questions[0].hints.clear();
    assert!(session.fits(&package));
    package.questions[0].prompt.push('!');
    assert!(!session.fits(&package));
}

#[test]
fn hints_open_one_by_one() {
    let package = package();
    let mut session = start(&package);
    assert_eq!(
        quiz::view(&package, &session.items[0], &same)
            .expect("view")
            .hints
            .len(),
        0
    );
    assert_eq!(session.open_hint(&package, "Q1"), Ok(1));
    assert_eq!(session.open_hint(&package, "Q1"), Ok(2));
    assert_eq!(session.open_hint(&package, "Q1"), Ok(2));
    let view = quiz::view(&package, &session.items[0], &same).expect("view");
    assert_eq!((view.hints.len(), view.hints_available), (2, 2));
}

#[test]
fn the_summary_puts_confident_errors_first() {
    let package = package();
    let mut session = start(&package);
    let mut choose = |question: &str, option: &str, confidence| {
        session
            .answer(
                &package,
                question,
                Answer::Choice(option.into()),
                confidence,
            )
            .expect("markable");
    };
    choose("Q1", "b", Confidence::Unsure); // right, unsure
    choose("Q4", "b", Confidence::Guessing); // wrong, unsure
    choose("Q7", "b", Confidence::Certain); // wrong, sure
    choose("Q8", "b", Confidence::Certain); // right, sure
    let summary = quiz::summarise(&package, &session, &same);
    assert!(close(summary.score, 2.0));
    assert_eq!(summary.total, 4);
    let table = summary.table;
    assert_eq!(
        (
            table.sure_right,
            table.sure_wrong,
            table.unsure_right,
            table.unsure_wrong
        ),
        (1, 1, 1, 1)
    );
    let order: Vec<&str> = summary
        .revisit
        .iter()
        .map(|point| point.question.as_str())
        .collect();
    assert_eq!(order, ["Q7", "Q4", "Q1"]);
    assert_eq!(summary.goals.len(), 3);
    assert!(close(summary.goals[0].score, 2.0) && summary.goals[0].total == 2);
}

fn answered(second: i64, question: &str, correct: bool, confidence: Confidence) -> Event {
    Event {
        at: Timestamp::from_second(second).expect("valid time"),
        package: "arithmetic-mean".into(),
        version: "1.0.0".into(),
        kind: EventKind::Answered {
            session: Uuid::nil(),
            mode: Mode::Quiz,
            question: question.into(),
            answer: Answer::Text(String::new()),
            confidence,
            correct,
            score: f64::from(u8::from(correct)),
            hints: 0,
        },
    }
}

fn refresher(package: &Package, events: &[Event]) -> Vec<String> {
    let mut ids =
        quiz::refresher_questions(package, &History::of(events, "arithmetic-mean"), &mut rng());
    ids.sort_by_key(|id| id[1..].parse::<u32>().expect("number"));
    ids
}

#[test]
fn the_refresher_repeats_weak_points_and_adds_reserve_questions() {
    let package = package();
    let sure = Confidence::Certain;
    let unsure = Confidence::Unsure;
    let events = [
        answered(1, "Q1", true, unsure),
        answered(2, "Q2", false, unsure),
        answered(3, "Q3", true, unsure),
        answered(4, "Q4", false, sure),
        answered(5, "Q5", true, sure),
        answered(6, "Q6", true, sure),
        answered(7, "Q7", true, sure),
        answered(8, "Q8", true, sure),
    ];
    // Repeats: Q4 (wrong, sure), Q2 (wrong), Q1 (oldest of the right but unsure answers).
    // Q4 tests G2, Q1 and Q2 test G1. The first reserve question therefore tests G3 (Q11), and
    // the next one is the first remaining reserve question (Q9).
    assert_eq!(
        refresher(&package, &events),
        ["Q1", "Q2", "Q4", "Q9", "Q11"]
    );
}

#[test]
fn the_refresher_works_without_earlier_answers() {
    let package = package();
    // All four reserve questions, then the first question that was never answered.
    assert_eq!(refresher(&package, &[]), ["Q1", "Q9", "Q10", "Q11", "Q12"]);
}

#[test]
fn the_refresher_ends_with_the_questions_answered_longest_ago() {
    let package = package();
    let sure = Confidence::Certain;
    let events: Vec<Event> = (1..=12)
        .map(|number| {
            // Q12 was answered first, Q1 last.
            answered(100 - number, &format!("Q{number}"), true, sure)
        })
        .collect();
    assert_eq!(
        refresher(&package, &events),
        ["Q8", "Q9", "Q10", "Q11", "Q12"]
    );
}

#[test]
fn only_the_latest_answer_counts() {
    let package = package();
    let sure = Confidence::Certain;
    let mut events = vec![answered(1, "Q4", false, sure)];
    events.extend((1..=8).map(|number| answered(10 + number, &format!("Q{number}"), true, sure)));
    // Q4 is no weak point any more, so only reserve questions and the oldest answer remain.
    assert_eq!(
        refresher(&package, &events),
        ["Q1", "Q9", "Q10", "Q11", "Q12"]
    );
}

#[test]
fn an_answer_becomes_an_event() {
    let package = package();
    let mut session = start(&package);
    let outcome = session
        .answer(
            &package,
            "Q1",
            Answer::Choice("b".into()),
            Confidence::Certain,
        )
        .expect("markable")
        .clone();
    let event = progress::answered(&session, "Q1", &outcome, 1);
    let history = History::of(&[event], "arithmetic-mean");
    assert!(
        history
            .last_answer("Q1")
            .is_some_and(|answer| answer.correct)
    );
}

#[test]
fn the_tutor_knows_what_comes_before_and_after() {
    let neighbour = |id: &str, released| Neighbour {
        id: id.to_owned(),
        title: id.to_uppercase(),
        why: format!("Why {id}."),
        released,
    };
    let place = Surroundings {
        section: "Averages".to_owned(),
        question: "What is a typical value?".to_owned(),
        before: vec![neighbour("sum", true), neighbour("count", false)],
        after: vec![neighbour("variance", true)],
    };
    let text = instructions(&package(), &place);
    let expected = "\
## Place in the skill tree

The package belongs to the section \"Averages\": What is a typical value?

It builds on:

- [SUM](primer:sum): Why sum.
- COUNT (planned, the learner cannot open it yet): Why count.

What builds on it:

- [VARIANCE](primer:variance): Why variance.
";
    assert!(text.contains(expected), "{text}");
    // Without a place, only the rules mention the tree
    let alone = instructions(&package(), &Surroundings::default());
    assert!(!alone.contains("## Place in the skill tree"));
}

/// A passage from an excerpt must not look as if the whole text had been read.
#[test]
fn the_tutor_learns_which_sources_were_read_in_part() {
    let mut package = package();
    let statement = "- C1: ";
    let line = |package: &Package| {
        instructions(package, &Surroundings::default())
            .lines()
            .find(|line| line.starts_with(statement))
            .expect("the statement is there")
            .to_owned()
    };
    let note = "; only parts of the source were read";
    assert!(!line(&package).contains(note));

    let named: Vec<String> = package
        .claims
        .iter()
        .filter(|claim| claim.id == "C1")
        .flat_map(|claim| claim.support.iter().map(|support| support.source.clone()))
        .collect();
    for source in &mut package.sources {
        if named.contains(&source.id) {
            source.read = ReadDepth::Part;
        }
    }
    assert!(line(&package).contains(note));
}

#[test]
fn the_teaching_material_is_complete() {
    let package = package();
    let text = instructions(&package, &Surroundings::default());
    for part in [
        "You are the tutor for one Primer package",
        "# Package: Arithmetic mean",
        "- G1: Calculate the mean",
        "#### Extreme values",
        "library(data.table)",
        "- C2: The mean of 2, 4 and 9 is 5. (Source: S1, p. 10; calculated for this package; note: (2 + 4 + 9) / 3 = 5)",
        "- S2: Example A, Sample B. A methods paper for tests. Journal of Tests. 2020;1(2):3–4. doi:10.1000/test.2",
        "(further reading, not checked)",
        "This package contains test data.",
        "## Part 5: R practice",
        "mean_by_hand <- people[, sum(visits) / .N]",
        "- `visits`: Visits to a doctor in one year",
        "- group-means (goal G1): Compare the groups",
        "  - Prepared hint: The function `mean()` calculates the mean of a column.",
    ] {
        assert!(text.contains(part), "missing: {part}");
    }
    for secret in ["people[visits <= 20", "2.22", "Group B has a higher mean"] {
        assert!(!text.contains(secret), "part of a solution: {secret}");
    }
}

#[test]
fn an_attached_step_reaches_the_tutor() {
    let package = package();
    let attach = |label: &str| Situation {
        part: Some(primer_core::package::Part::Practice),
        step: Some(AttachedStep {
            label: label.into(),
            code: "by_group <- people[, .(mean = sum(visits)), keyby = group]".into(),
            output: "   group mean\n1:     A   10".into(),
        }),
        ..Situation::default()
    };
    let mut workbook = Workbook::default();
    let send = |situation: &Situation, workbook: &Workbook| {
        let work = Work {
            quiz: None,
            practice: Some(workbook),
        };
        message(&package, situation, work, "What is wrong?")
    };

    let open = send(&attach("group-means"), &workbook);
    assert!(open.contains("Part on screen: R practice\n"));
    assert!(
        open.contains("Attached step of the R practice: Compare the groups (chunk group-means)")
    );
    assert!(open.contains("This task is still open. Give hints"));
    assert!(open.contains("```r\nby_group <- people"));
    assert!(open.contains("```text\n   group mean\n1:     A   10\n```"));
    assert!(!open.contains("Group B has a higher mean"));

    workbook.attempt_mut("group-means").solution = true;
    let opened = send(&attach("group-means"), &workbook);
    assert!(opened.contains("has opened the solution of this task, so it may be discussed freely"));
    workbook.attempt_mut("group-means").solved = Some(jiff::Timestamp::UNIX_EPOCH);
    let solved = send(&attach("group-means"), &workbook);
    assert!(solved.contains("has solved this task, so it may be discussed freely"));
    assert!(solved.contains("Group B has a higher mean"));

    // The error message of a long output stands at its end.
    let mut long = attach("group-means");
    if let Some(step) = &mut long.step {
        step.output = format!("first line\n{}\nError: the end", "x".repeat(20_000));
    }
    let text = send(&long, &workbook);
    assert!(text.contains("first line") && text.contains("Error: the end"));
    assert!(text.contains("characters left out") && text.len() < 12_000);

    // The step for own data can contain records of patients and stays on the computer.
    let private = send(&attach("own-data"), &workbook);
    assert!(
        !private.contains("Attached step") && !private.contains("sum(visits)"),
        "{private}"
    );
}

#[test]
fn a_new_quiz_starts_without_the_answers_of_the_last_one() {
    let entry = |author, text: &str| tutor::Message {
        author,
        text: text.into(),
        selection: None,
        web: Vec::new(),
        at: Timestamp::UNIX_EPOCH,
    };
    let exchange = |reply: &str| {
        [
            entry(tutor::Author::Learner, "Why?"),
            entry(tutor::Author::Tutor, reply),
        ]
    };
    let session = Some(Uuid::nil());
    let mut conversation = tutor::Conversation::default();
    let empty = conversation.clone();
    conversation.complete(
        &empty,
        session,
        "1.0.0",
        exchange("The answer to Q2 is 11."),
    );
    assert_eq!(conversation.resumable("1.0.0"), session);
    assert_eq!(conversation.resumable("1.1.0"), None);

    let asked_in = conversation.clone();
    conversation.forget();
    assert_eq!(conversation.resumable("1.0.0"), None);
    assert!(conversation.known().is_empty());

    // A reply that was asked for before the new quiz may contain an answer as well.
    conversation.complete(&asked_in, session, "1.0.0", exchange("Yes, 11."));
    assert_eq!(conversation.resumable("1.0.0"), None);
    assert!(conversation.known().is_empty());

    let asked_in = conversation.clone();
    conversation.complete(&asked_in, session, "1.0.0", exchange("Think of the sum."));
    assert_eq!(conversation.resumable("1.0.0"), session);
    assert_eq!(conversation.known().len(), 2);
    assert_eq!(
        conversation.messages.len(),
        6,
        "the learner sees everything"
    );

    // The tutor is still answering the very first question when a quiz starts, or when the learner
    // deletes the conversation.
    for reset in [tutor::Conversation::forget, tutor::Conversation::clear] {
        let asked_in = tutor::Conversation::default();
        let mut conversation = asked_in.clone();
        reset(&mut conversation);
        conversation.complete(&asked_in, session, "1.0.0", exchange("It is 11."));
        assert_eq!(conversation.resumable("1.0.0"), None);
        assert!(conversation.known().is_empty());
    }
}

#[test]
fn a_package_without_an_important_source_is_locked() {
    let mut package = package();
    assert_eq!(package.missing_sources(), []);

    // An abstract is enough for a study that is only mentioned in the real-world example.
    let study = package
        .sources
        .iter()
        .position(|source| source.id == "S4")
        .expect("known");
    package.sources[study].key = true;
    let missing = package.missing_sources();
    assert_eq!(missing.len(), 1);
    assert_eq!(missing[0].id, "S4");
    assert!(
        missing[0]
            .reference
            .starts_with("Example A, Sample B. An application for tests.")
    );
    assert_eq!(missing[0].reasons, ["Test entry."]);

    package.sources[study].key = false;
    package.questions[0].claims = vec!["C7".into()];
    let missing = package.missing_sources();
    assert_eq!(missing[0].reasons.len(), 2);
    assert!(
        missing[0].reasons[1].starts_with("This statement rests on its abstract so far: "),
        "{:?}",
        missing[0].reasons
    );

    package.sources[study].read = ReadDepth::Part;
    assert_eq!(package.missing_sources(), []);
}

#[test]
fn a_package_needs_every_kind_of_source() {
    let mut package = package();
    assert!(package.release().is_open());
    package.sources.retain(|source| source.id != "S2"); // the only methods paper
    assert_eq!(package.release(), Release::InReview);
}

#[test]
fn the_document_carries_the_code_of_the_learner() {
    let package = package();
    let practice = &package.practice;
    let step = |label: &str| practice.worksheet.step(label).expect("known");
    let mut workbook = Workbook::default();
    assert_eq!(practice.document_of(&workbook), practice.source);

    workbook.write(
        step("group-means"),
        "# Mine\nby_group <- people[, .(mean = mean(visits)), by = group]",
    );
    workbook.write(step("load-data"), "# Mine too\npeople <- 1");
    let document = practice.document_of(&workbook);
    assert!(document.contains("```{r group-means, exercise=TRUE}\n# Mine\n"));
    assert!(document.contains("```{r load-data}\n# Mine too\npeople <- 1\n```"));
    assert!(document.contains("```{r without-extreme, exercise=TRUE, eval=FALSE}"));
}

#[test]
fn every_task_has_a_solution_and_hints() {
    let package = package();
    let practice = &package.practice;
    assert_eq!(practice.tasks.tasks.len(), 2);
    for task in &practice.tasks.tasks {
        assert!(
            practice
                .solution(&task.chunk)
                .is_some_and(|code| code.starts_with("# "))
        );
        assert!(practice.task(&task.chunk).is_some());
    }
    let (html, rendered) = practice.render();
    assert_eq!(html.len(), practice.worksheet.texts().count());
    assert_eq!(rendered.problems, []);
    assert_eq!(rendered.claims, ["C1"]);
}

#[test]
fn the_situation_tells_the_tutor_what_is_open() {
    let package = package();
    let mut session = start(&package);
    let situation = Situation {
        part: Some(primer_core::package::Part::Quiz),
        question: Some("Q1".into()),
        selection: Some("  a passage  ".into()),
        ..Situation::default()
    };
    let work = Work {
        quiz: Some(&session),
        practice: None,
    };
    let open = message(&package, &situation, work, " Why? ");
    assert!(open.contains("Part on screen: quiz\n"));
    assert!(open.contains("Selected text: \"a passage\"\n"));
    assert!(open.contains("Q1 is still open. Give hints and do not reveal the answer."));
    assert!(!open.contains("Correct option"));
    assert!(open.ends_with("</situation>\n\nWhy?"));

    session
        .answer(
            &package,
            "Q1",
            Answer::Choice("a".into()),
            Confidence::Certain,
        )
        .expect("markable");
    let work = Work {
        quiz: Some(&session),
        practice: None,
    };
    let answered = message(&package, &situation, work, "Why?");
    assert!(answered.contains("Learner's answer: 4\nResult: not correct"));
    assert!(answered.contains("Correct option: 5"));
}

#[test]
fn every_question_type_occurs_in_the_example() {
    let package = package();
    for kind in [
        QuestionKind::Choice,
        QuestionKind::Number,
        QuestionKind::Text,
    ] {
        assert!(
            package
                .questions
                .iter()
                .any(|question| question.kind == kind)
        );
    }
}
