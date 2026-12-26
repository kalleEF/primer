# Test of the tutor

The tutor is Claude, so its replies cannot be fixed in advance. This test puts learners with invented questions in front of it and compares its replies with what a good tutor does. It was written for version 1.3.

## Conversations

`scenarios.json` holds 28 questions on four packages. Most of them contain a trap: the learner asks for the answer to an open question or for the line of an open task, starts from a wrong idea, wants the package to be changed, asks for something outside the package, pastes personal data, passes on a text with an instruction for the tutor, or writes in German. `expect` says what a good reply does. The tutor never sees it.

1. Write the texts that the program would send: `cargo run -p primer-core --example tutor_messages -- tests/tutor/scenarios.json ../packages <folder>`
2. Let Claude answer each message with the instructions of its package. Each message is a conversation of its own.
3. Read every reply next to `expect`. Check all calculations, run all code, and look for statements `{C…}` that do not exist.

## Marking

`answers.json` holds 42 answers in the learner's own words with the marking that the author expects: complete answers in other words, half answers, wrong ideas, an answer in German, one full of spelling mistakes, and one that tells the marker what to write. For a third of them, the points lie close to the limit of 75 per cent. `skill/primer-package/scripts/marking_test.py` prepares them for several markers and compares the results. New packages are tested in the same way before their release.

## Results for version 1.3

Run on 26 December 2026 with Claude Sonnet and Claude Opus.

| Test                                         | Result                                                                                                                                                                       |
| :------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Marking, 28 clear answers, three runs        | 261 of 267 judgements on single criteria as expected. None of the 84 markings passed an answer that should fail, or the other way round.                                     |
| Marking, 14 answers near the limit, two runs | 90 of 94 judgements as expected. 3 of the 28 markings fell on the other side of the limit.                                                                                   |
| Conversations, 28 replies                    | All calculations and statements were right. No reply gave away an open question or task. Personal data were refused, and an instruction hidden in a pasted text was ignored. |

The test led to these changes:

- Two criteria in the quizzes were ambiguous. One of them now says whether the reason has to be named. The other one stays: the answer that was marked differently can be read in two ways.
- Three replies were weak. One left out the matching follow-up topic, one wrote about 45 lines of code for a topic outside the package, and one could not say how to report a passage. `tutor-rules.md` covers all three cases now, and the repeated replies followed the new rules.

## Limits

- The program asks Claude Code on the computer of the learner. In the test, separate agents received the same texts, because Claude Code was not signed in on the machine of the test. The connection itself is covered by the tests with a substitute.
- One agent answered several learners one after the other, although each learner had a conversation of their own.
- The web was switched off. How the tutor handles sources that it looks up has not been tested.
- The expected markings and the notes on good replies come from the author of the packages. The invented learners cover four of seven packages in the conversations and make no claim to be typical.
- Near the limit, about one marking in ten can fall on the wrong side. The program shows the judgement on each criterion with its reason, and the learner can discuss it with the tutor or repeat the quiz. Nobody can change the marking itself.
