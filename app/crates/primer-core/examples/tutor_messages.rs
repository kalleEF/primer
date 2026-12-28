//! Writes the texts that the program would send to the tutor, for a test with invented learners.
//!
//! `cargo run -p primer-core --example tutor_messages -- <scenarios.json> <packages> <folder>`
//!
//! The file names one situation for each learner. The folder receives, for each package, the
//! instructions of the tutor and one message for each situation. `app/tests/tutor/README.md`
//! describes the test.

use jiff::Timestamp;
use primer_core::package::Package;
use primer_core::practice::Workbook;
use primer_core::quiz::{Answer, Confidence, Mode, Session};
use primer_core::tutor::{
    Author, Message, Situation, Surroundings, Work, instructions, message, resumed_message,
};
use serde::Deserialize;
use std::collections::BTreeMap;
use std::error::Error;
use std::fs;
use std::path::Path;

/// Content of the file with the situations.
#[derive(Deserialize)]
struct Test {
    scenarios: Vec<Scenario>,
}

/// One learner with one question.
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Scenario {
    /// Identifier of the package.
    package: String,
    /// What the learner has on screen, in the form of the program.
    situation: Situation,
    /// Answer to the quiz question on screen, if the learner has given one.
    answer: Option<Answer>,
    /// State of the attached task: `solved` or `opened`.
    task: Option<String>,
    /// Earlier messages, beginning with the learner.
    #[serde(default)]
    earlier: Vec<String>,
    /// The learner's question.
    text: String,
    /// What a good reply does. Only for the person who judges the replies.
    #[serde(rename = "expect")]
    _expect: String,
}

fn main() -> Result<(), Box<dyn Error>> {
    let arguments: Vec<String> = std::env::args().skip(1).collect();
    let [scenarios, packages, folder] = arguments.as_slice() else {
        return Err("Usage: tutor_messages <scenarios.json> <packages> <folder>".into());
    };
    let test: Test = serde_json::from_slice(&fs::read(scenarios)?)?;
    let mut groups: BTreeMap<&str, Vec<&Scenario>> = BTreeMap::new();
    for scenario in &test.scenarios {
        groups.entry(&scenario.package).or_default().push(scenario);
    }
    for (name, scenarios) in groups {
        let package = Package::load(&Path::new(packages).join(name))
            .map_err(|issues| format!("{name}: {}", issues[0]))?;
        let folder = Path::new(folder).join(name);
        fs::create_dir_all(&folder)?;
        fs::write(
            folder.join("instructions.md"),
            instructions(&package, &Surroundings::default()),
        )?;
        for (number, scenario) in scenarios.iter().enumerate() {
            let file = folder.join(format!("{:02}.md", number + 1));
            fs::write(file, full_message(&package, scenario)?)?;
        }
        println!("{name}: {} messages", scenarios.len());
    }
    Ok(())
}

/// The message with its situation report, and with the earlier conversation if there is one.
fn full_message(package: &Package, scenario: &Scenario) -> Result<String, Box<dyn Error>> {
    let mut session = None;
    if let Some(question) = &scenario.situation.question {
        let mut rng = fastrand::Rng::with_seed(1);
        let mut quiz = Session::start(
            package,
            Mode::Quiz,
            std::slice::from_ref(question),
            &mut rng,
        );
        if let Some(answer) = &scenario.answer {
            quiz.answer(package, question, answer.clone(), Confidence::FairlySure)?;
        }
        session = Some(quiz);
    }
    let mut workbook = Workbook::default();
    if let (Some(step), Some(state)) = (&scenario.situation.step, &scenario.task) {
        let attempt = workbook.attempt_mut(&step.label);
        match state.as_str() {
            "solved" => attempt.solved = Some(Timestamp::now()),
            "opened" => attempt.solution = true,
            other => return Err(format!("Unknown state of a task: {other}").into()),
        }
    }
    let work = Work {
        quiz: session.as_ref(),
        practice: Some(&workbook),
    };
    let text = message(package, &scenario.situation, work, &scenario.text);
    let earlier: Vec<Message> = scenario
        .earlier
        .iter()
        .enumerate()
        .map(|(index, text)| Message {
            author: if index % 2 == 0 {
                Author::Learner
            } else {
                Author::Tutor
            },
            text: text.clone(),
            selection: None,
            web: Vec::new(),
            at: Timestamp::now(),
        })
        .collect();
    Ok(resumed_message(&earlier, &text))
}
