# Primer: specification

Status: 24 December 2026. Based on `concept-note.md`. The package format has its own document, `package-format.md`.

## 1. Overview

```text
   Claude (chat, phone or PC)             GitHub: kalleEF/primer             Windows PC
 ┌──────────────────────────┐          ┌─────────────────────────┐     ┌────────────────────────┐
 │ Skill "primer-package"   │  push    │ packages/<id>/          │ git │ Primer (Rust, Tauri)   │
 │ intake, sources, writing,├─────────►│ app/ docs/ skill/       ├────►│ library, reader, quiz, │
 │ checks, three reviewers, │          │ workflow builds the app │     │ practice, progress,    │
 │ release                  │          │                         │     │ tutor panel            │
 └──────────────────────────┘          └─────────────────────────┘     └─────┬────────────┬─────┘
                                                                             │ starts     │ starts
                                                                  ┌──────────▼─────────┐ ┌▼───────────────┐
                                                                  │ Claude Code        │ │ R of the       │
                                                                  │ (claude -p) with   │ │ computer, for  │
                                                                  │ the learner's plan │ │ the practice   │
                                                                  └────────────────────┘ └────────────────┘
```

Repository layout:

| Folder | Content |
| :-- | :-- |
| `app/crates/primer-core` | All rules without a user interface: packages, release, rendering, quiz, practice, progress, library, tutor protocol |
| `app/src-tauri` | The Windows program: window, commands, processes |
| `app/ui` | Interface in HTML, CSS and JavaScript modules, without a build step |
| `skill/primer-package` | The skill: instructions, templates, checking scripts |
| `packages` | Released packages, and packages in preparation that wait for a text |
| `fixtures` | A small valid package and a list of faults for the tests of both validators |
| `docs` | Concept note, this specification, package format |

## 2. Skill

The skill works through eight stages. A stage starts when the previous one is complete.

| Stage | Result |
| :-- | :-- |
| 1. Intake | Prior knowledge, up to three things the learner wants to be able to do, preferred example |
| 2. Sources | Candidate list for each required kind of source; identity confirmed by `check_refs.py`, which also lists open versions; one request for all closed key sources |
| 3. Scope | Three to five learning goals, exclusions, follow-up topics; told to the learner in conversation |
| 4. Statements | `claims.json` with exact places, written before the prose |
| 5. Parts | Toy example with R script, explainer, case, R practice with data, quiz, tutor briefing |
| 6. Own checks | Every statement compared with its source; `check_toy.py` and `check_practice.py` recalculate all numbers; the quiz solved without the key; `validate_package.py` |
| 7. Independent review | Three separate agents judge the package. `review_brief.py` prepares their folders without the author's notes, `collect_reviews.py` takes their reports over. Rounds follow until all three approve; `seal_package.py` then releases the package. |
| 8. Delivery | Push to `packages/<id>/`, or a ZIP file if GitHub is not available |

**Review.** The reviewers `learner`, `teaching` and `method` rate 20 criteria, together 62 ratings, on a scale from 1 to 4. `package-format.md` lists the criteria, `skill/primer-package/references/review.md` the procedure and the sources of the standard. While an important text is missing, an early round is possible. The release needs a round after the text has been read.

The skill also offers a tutor mode for conversations in Claude. It follows the same `tutor-rules.md` that the application uses.

## 3. Application: architecture

**Technology.** Rust with Tauri 2. The interface runs in WebView2, which is part of Windows 11. All decisions, such as marking, selection of questions, validation and storage, happen in Rust. The interface displays results and forwards input.

**`primer-core`** has no dependency on Tauri, so every rule can be tested without a window.

| Module | Responsibility |
| :-- | :-- |
| `package` | Data types, loading, validation, missing sources, review, seal, release |
| `markdown` | Conversion of the package dialect into safe HTML |
| `quiz` | Sessions, marking, selection for refreshers, summary |
| `practice` | Reader for the R Markdown document, rules for code, tasks and their marking, the learner's code, protocol for R |
| `progress` | Append-only record of learning events |
| `library` | Package folders, ZIP import, Git commands |
| `tutor` | Teaching instructions, command line, stream parser, rubric marking |
| `settings` | User settings |

**`primer-app`** connects the core to the window. Long operations (Git, tutor, R) run in the background and report through channels.

## 4. Screens and behaviour

### 4.1 Library

- Lists all released packages with title, subtitle, completed parts, duration of both sessions, and last quiz result with date.
- **In preparation** lists packages that are not released, with their title and one sentence on what is outstanding. If a text is missing, the list names it with its reference, a link and its use, and "Copy request" puts a ready-made message for Claude on the clipboard. These packages cannot be opened. Ratings and findings of the review do not appear anywhere in the application.
- Actions: open, refresh, look for new packages, import a ZIP file.
- Shows follow-up topics from all packages that are not yet in the library. "Copy request" works in the same way.
- On first start it asks for the GitHub address of the library and offers to fetch it.

### 4.2 Package

- Navigation: overview, explainer, toy example, real-world example, quiz, R practice, evidence. Each part shows whether it is done and its expected duration.
- **Overview**: learning goals, the two sessions, scope, exclusions with reasons, prerequisites, follow-up topics.
- **Explainer and real-world example**: reading column with formulas. Sources appear in the margin beside each supported passage. "Show evidence" marks all supported passages, so that unsupported text is visible as such. Pointing at a passage or its margin note highlights both. The note opens the full record: statement, source, exact location, what was read. Numbers that the package has calculated itself are labelled as own calculation.
- **Toy example**: the interactive figure, below it the R script with a copy button.
- **Evidence**: what remains uncertain, all sources with terms of use of the data, all statements, version and date of the release.
- The application notes a part as done when the learner says so. The texts, the toy example and the practice end with a button for this purpose.

### 4.3 Quiz

1. The question appears. Multiple-choice options are in random order. Hints can be opened one after another.
2. The learner answers and chooses one of four confidence levels: guessing, unsure, fairly sure, certain.
3. The result appears with an explanation, the supporting evidence and a link to the section.
4. After the last question a summary shows the result for each learning goal and a table of confidence against correctness. Confident errors come first in the list of points to revisit.

Marking:

- **Choice**: correct option.
- **Number**: absolute difference to the answer at most `tolerance`. Decimal comma and decimal point are accepted, as are a percent sign when the unit is `%` and a Unicode minus sign. If the value matches an entry in `slips`, its feedback appears.
- **Text**: the tutor judges each rubric criterion as met, partly met or missing. Points are the full value, half the value or zero. An answer counts as correct from three quarters of the points. Without a tutor connection, the learner compares the answer with the rubric and the model answer and marks each criterion. The text can no longer be changed once the rubric is open.

Each question counts one point in the total. Text questions count the share of rubric points.

A session that was interrupted can be continued.

### 4.4 Refresher

1. **Recall.** The learner writes what they remember, without looking. The text is stored. The learning goals appear next to it, and the tutor can comment on gaps.
2. **Five questions.** Selection rules:
   1. Up to three questions from earlier results, in this order: wrong with high confidence, wrong, right with low confidence.
   2. Questions from the `refresh` set that were never answered, starting with goals that are not covered yet.
   3. Remaining places go to the questions answered longest ago.
3. **Result** with the sections to read again.

### 4.5 R practice

- Shows the document of the practice as a sequence of texts and code cells. The learner can change any code. Changes are kept, and "Undo my changes" restores the original.
- **Worked steps.** "Run" or Ctrl+Enter runs a step in the R session. Output, messages, warnings, errors and plots appear below it. Earlier steps that have not run yet, or whose code has changed, run first. If one of them fails, the program says so and leads there.
- The text after a worked step, up to the next heading, opens when the step has run, so that the learner looks at the result first. It can also be opened at once.
- **Tasks.** The code contains blanks. "Run and check" runs it and compares the named results with the expected ones. A typical error receives its own explanation. Hints open one after another, the solution after the first check or the last hint. Then the explanation of the result follows.
- **Own data.** "Choose a file" enters the path of a file into the script. The code and output of this step never reach the tutor.
- "Save a copy for RStudio" exports the document with the learner's code, the data and the script of the second route.
- When R or a package is missing, the page says what to do. Packages are installed from CRAN on request.

### 4.6 Tutor panel

- Opens beside every part. Shows the conversation about the current package and keeps it for the next visit.
- Suggestions depend on the part on screen, for example "Explain this section differently" or "Check my understanding".
- Selected text can be sent with a question. The tutor also learns which section is visible, which values the toy example shows, and which quiz question is open. "Ask the tutor" at a step of the practice attaches its code and output.
- Replies appear while they are written and can be stopped.
- A reply that used the web carries a mark and a list of the pages.
- Statement identifiers in a reply become the same evidence links as in the text.

### 4.7 Settings

GitHub address and state of the library, path and state of Claude Code, model, web search on or off, folder and state of R, appearance (system, light, dark), text size, and the location of the data folder.

## 5. Tutor connection

### 5.1 Process

The application starts Claude Code for each message:

```text
claude -p --system-prompt-file <file> --output-format stream-json --verbose
       --include-partial-messages --tools "WebSearch,WebFetch" --allowedTools "WebSearch,WebFetch"
       --disallowedTools "mcp__*" --strict-mcp-config --disable-slash-commands
       --session-id <uuid>            (first message)
       --resume <uuid>                (following messages)
```

- The message goes through standard input, which avoids limits and quoting problems of the command line.
- With web search switched off, the option is `--tools ""`.
- Optional flags such as `--safe-mode` are added if `claude --help` lists them. `--safe-mode` keeps personal customisations out of the tutor.
- The working folder is an empty folder of the application.
- `ANTHROPIC_API_KEY` and `ANTHROPIC_AUTH_TOKEN` are removed from the environment of the process. Claude Code would otherwise prefer them in this mode, and usage would be billed through the API instead of the Claude plan.
- **Permission check.** The first event of each reply lists the available tools. If it contains anything besides `WebSearch` and `WebFetch`, the application stops the process and reports it. This guarantees that the tutor cannot change files.
- If a conversation can no longer be resumed, the application starts a new one and passes on the stored messages.

### 5.2 Teaching material

The instruction file contains, in this order: the teaching rules (`tutor-rules.md`), the package data, explainer, R script of the toy example, case, quiz questions, R practice with its tasks, statements with sources, open points, and the package's `tutor.md`.

The answer key and the solutions of the tasks are withheld. For questions that have been answered, the message context adds the learner's answer and the result.

Each message starts with a short situation report: visible part and section, selected text, state of the toy example, open question, attached step of the practice. For a task that is still open, the tutor is asked to give hints only. The learner's text follows separately.

### 5.3 Marking of text answers

A separate call without tools and without a stored conversation receives the question, rubric, model answer and learner's answer, and returns JSON according to a schema: for each criterion a verdict, a short reason and the part of the answer it refers to, plus one suggestion for improvement. The application checks the reply and calculates the points.

### 5.4 Errors

| Situation | Message and action |
| :-- | :-- |
| Claude Code not found | How to install it, field for the path |
| Not signed in | `claude auth login` as the command to run, button to check again |
| Version too old for a required option | `claude update` |
| Usage limit, network or server error | Text from Claude Code, button to try again |

All parts except the tutor work without a connection.

## 6. R connection

The practice uses the R installation of the computer, version 4.1 or newer. The program looks for it in the settings, the registry of Windows, the usual folders and the search path.

- **One session.** `Rscript --no-save --no-restore runner.R` starts with the first step and stays open, so all steps share one workspace, as in a console. It ends with the program, on request, or when another practice starts.
- **Protocol.** The program writes one command per line to the standard input of R. Each report of R is one line on standard output: a marker followed by JSON. Code, printed text and plots pass through files in an exchange folder. The names of the runner are hidden, so the learner finds an empty workspace.
- **Order.** The program knows which steps have run with which code. Before a step, it runs all earlier worked steps that are missing or have changed. No step depends on a task.
- **Marking.** After a task, R calculates the expressions of `tasks.json`, and the program compares the values with the expected ones. The learner sees what the check expects if a result is missing.
- **Stop.** A run can be stopped at any time. R then ends and starts anew with the next run.
- **Packages.** Missing packages are installed from CRAN into the personal library if the common one is protected.

## 7. Library

- **Location.** Inside the data folder (section 8), `library` for the copy of the repository and `imported` for ZIP files. The folder lies outside OneDrive because synchronisation services can block Git files.
- **First fetch.** `git clone --depth 1 --filter=blob:none --sparse`, restricted to `packages/`.
- **Update.** At each start and on request: fetch, then set the copy to the state on GitHub. The copy only serves for reading.
- **Sign-in.** Handled by Git Credential Manager. The application stores no access data.
- **ZIP import.** Accepts exactly one package, rejects paths outside the target folder and files that exceed the size limits, and validates before copying.
- If a package exists in both places, a released version comes before one in preparation, and then the higher version is used.

## 8. Storage

The data folder is `%LOCALAPPDATA%\io.github.kalleef.primer\`. The program itself is installed in `%LOCALAPPDATA%\Primer\`, so an update or removal leaves the data untouched unless the learner chooses to delete it.

| File | Content |
| :-- | :-- |
| `settings.json` | Settings |
| `progress.jsonl` | One JSON object per line for each learning event: part completed, answer, recall text, solved task, session start and end |
| `sessions/<package>.quiz.json`, `sessions/<package>.refresher.json` | Interrupted quiz or refresher |
| `practice/<package>.json` | The learner's code, hints and results of the tasks |
| `practice/<package>/` | Working folder of R with a copy of the data |
| `conversations/<package>.json` | Conversation with the tutor |
| `instructions/<package>.md` | Teaching material that the tutor receives, written before each question |
| `tutor/` | Empty working folder of the tutor |

Files are written to a temporary file first and then renamed, so an interruption leaves the previous state intact. A damaged line in `progress.jsonl` is skipped and reported.

## 9. Security

- Package content counts as untrusted, because a language model has written it.
- Raw HTML in texts is an error. The renderer escapes all text.
- Code of the practice runs with the rights of the learner, as in RStudio. The rules of the format therefore exclude functions that reach the network, start programs, change files or settings of the computer, or hide what the code does. Both validators check this, the independent review reads the code, and it runs only when the learner presses the button. The seal shows whether a file has changed since then.
- The toy example runs in a sandboxed frame with its own origin. It has no access to the network, to the application's commands, or to other packages. Its content security policy allows only its own inline scripts, styles and data images.
- Files are served only from the package folder and only for known types. Paths are resolved and checked before access.
- External links open in the default browser and must start with `https://`.
- The interface may call only the commands listed in the capability file.

## 10. Interface design

- **Idea.** Paper, ink and highlighter by day, a chalkboard by night. The highlighter has one meaning: this passage is supported by evidence.
- **Type.** Literata for reading, Fira Sans for controls and numbers, Fira Mono for code. All fonts are included.
- **Colours.** Paper `#FFFFFF`, desk `#E4E9F0`, ink `#1B2C4F`, ballpoint blue `#2446C8`, highlighter `#FFE45E`, right `#1A7350`, wrong `#AE241C`. Chalkboard `#20312B`, chalk `#EEF3ED`.
- **Accessibility.** Contrast of at least 4.5 to 1 for text, complete keyboard operation, visible focus, results marked by symbol and text in addition to colour, reduced motion respected, text size adjustable.
- **Language.** British English. The tutor answers in the language of the question.

## 11. Build and tests

| Check | Where |
| :-- | :-- |
| Formatting of Rust and interface code, types of the interface | Linux |
| `cargo clippy` without warnings, unit and integration tests | Windows |
| Style and tests of the skill scripts, both validators against `fixtures/` | Linux |
| Validation of all files in `packages/` with both validators, including review and seal, and recalculation of every toy example and every practice | Linux |
| Build of the installer and the portable program | Windows |
| Window test of the installed program: fetch the library, read a package, answer questions, run the practice in R, tutor with a stand-in for Claude Code, locked packages | Windows (WebView2), during development also Linux (WebKit) |

The checks run for the main branch, for pull requests and for version tags. A version tag also publishes a release.

The Windows installer works for the current user without administrator rights. The program is not signed.

## 12. Acceptance criteria

1. A package that follows the format is accepted by both validators. Each faulty example in `fixtures/` is rejected by both with the same error code.
2. A package opens only if all important sources have been read, the independent review is passed for the current content, and the seal fits. A change of a single character closes it.
3. Every supported passage leads to a statement with source and exact location in at most two clicks.
4. The answer key of an open question and the solution of an open task never reach the tutor. The interface receives them after an attempt or, for a task, after the last hint.
5. The tutor process has no tools except web search and web fetch, and the application enforces this for each reply.
6. All parts except the tutor work without a network connection. The practice needs R with the named packages.
7. Progress survives a restart, a new version of a package and the loss of a running session.
8. The refresher follows the selection rules in section 4.4.
9. The complete interface can be operated with the keyboard.
10. The program starts on Windows 11 without administrator rights.
11. The library names every missing text with its reference, link and use. No rating and no finding of the review appears in the application.
12. Every step of the practice runs in the R of the computer, and every result is confirmed by a second route.
13. The code and output of the step for own data never reach the tutor.
