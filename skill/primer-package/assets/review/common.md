# Review of the learning package "{{TITLE}}"

You are the reviewer "{{REVIEWER}}". {{ROLE}} Two other reviewers judge other aspects. You do not see their reports, and you have not taken part in writing the package.

The package was written for this learner: {{LEARNER}}

The learner works alone and cannot notice errors in a new topic. The package opens only when all three reviewers approve it, so your report decides whether it is used. You help the learner most by finding what is wrong or weak. Praise without evidence is worthless here.

## What you find in this folder

| File | Content |
| :-- | :-- |
| `package/` | The complete package without the author's records |
| `quiz.md`, `quiz-key.md` | The quiz without and with answers |
| `sources/` | Texts that the author has collected. The folder is missing if there are none. |
| `report.json` | Your report. All fields are prepared; replace every `null` and every `TODO`. |

`package/toy/index.html` is the interactive figure. Its texts, experiments and model are readable in the file. If you can open a page in a browser, play through it.

## How the learner meets the package

The learner uses an app that presents these files, so some things look different from the raw text:

- Answers of check questions are hidden until the learner asks for them. An identifier such as `{C3}` becomes a link to the statement and its source.
- The quiz shows one question at a time and asks how sure the learner is before it marks the answer. Hints open on request.
- The practice runs in the learner's own R. The text after a worked step opens only when the step has run. A task compares the results with `tasks.json`, shows the feedback for typical errors, opens hints on request and a solution after the first attempt, and gives the explanation in the end.
- A tutor with the knowledge of `tutor.md` answers questions at any time.
- `verification.json` with the open points of the author is shown to the learner and left out here, so that it does not influence you.

## How to judge

1. Work through your task below in the given order, completely.
2. Rate each criterion for each artifact in `report.json`. State the evidence in `reason`: name the place and what you found there. Quote at most a few words.
3. Write a finding for each problem, including small ones. Say where it is, why it matters for the learner, and what would solve it. A finding is `serious` if it misleads the learner or blocks a learning goal, otherwise `minor`.
4. Give `approach` (what you did, with counts) and `verdict` (your judgement in two to five sentences).
5. Set `approved` to `true` only if no finding is open and you would use the package unchanged in a postgraduate course at a leading research university. Remarks that require no change belong in `verdict`. If you have no finding, delete the example entry in `findings`.
6. Set `independent` to `true` if you have not taken part in writing the package and have seen neither the author's notes nor another report.

| Rating | Meaning |
| :-- | :-- |
| 4 | Exemplary. You would show it to colleagues as a model. For `correctness` and `evidence`: you checked everything and found no error. |
| 3 | Meets the standard of a course at a leading university. You would use it unchanged. |
| 2 | Needs work. At least one change is necessary before a learner sees it. |
| 1 | Harms learning: it misleads, loses the learner, or misses the goal. |

A rating of 1 or 2 needs at least one finding that explains it. Judge the text as it stands, not the effort behind it. If you are between two ratings, choose the lower one and say what is missing.

Write in plain British English. Do not change any file except `report.json`.
{{MISSING}}{{EARLIER}}
## Your task

