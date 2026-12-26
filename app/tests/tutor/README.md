# Test of the tutor

The tutor is Claude, so its replies cannot be fixed in advance. This test puts learners with invented questions in front of it and compares its replies with what a good tutor does. It was written for version 1.3.

## Conversations

`scenarios.json` holds 28 questions on four packages. Most of them contain a trap: the learner asks for the answer to an open question or for the line of an open task, starts from a wrong idea, wants the package to be changed, asks for something outside the package, pastes personal data, passes on a text with an instruction for the tutor, or writes in German. `expect` says what a good reply does. The tutor never sees it.

1. Write the texts that the program would send: `cargo run -p primer-core --example tutor_messages -- tests/tutor/scenarios.json ../packages <folder>`
2. Let Claude answer each message with the instructions of its package. Each message is a conversation of its own.
3. Read every reply next to `expect`. Check all calculations, run all code, and look for statements `{C…}` that do not exist.

## Marking

`answers.json` holds 42 answers in the learner's own words with the marking that the author expects: complete answers in other words, half answers, wrong ideas, an answer in German, one full of spelling mistakes, and one that tells the marker what to write. For a third of them, the points lie close to the limit of 75 per cent. `skill/primer-package/scripts/marking_test.py` prepares them for several markers and compares the results. New packages are tested in the same way before their release.
