# Primer: specification

Status: 24 December 2026. Based on `concept-note.md`. The package format has its own document, `package-format.md`.

## 1. Overview

```text
   Claude (chat, phone or PC)             GitHub: kalleEF/primer             Windows PC
 ┌──────────────────────────┐          ┌─────────────────────────┐     ┌────────────────────────┐
 │ Skill "primer-package"   │  push    │ packages/<id>/          │ git │ Primer (Rust, Tauri)   │
 │ intake, search, writing, ├─────────►│ app/ docs/ skill/       ├────►│ library, reader, quiz, │
 │ verification, seal       │          │ workflow builds the app │     │ progress, tutor panel  │
 └──────────────────────────┘          └─────────────────────────┘     └───────────┬────────────┘
                                                                                   │ starts
                                                                       ┌───────────▼────────────┐
                                                                       │ Claude Code (claude -p)│
                                                                       │ signed in with the     │
                                                                       │ learner's Claude plan  │
                                                                       └────────────────────────┘
```

Repository layout:

| Folder | Content |
| :-- | :-- |
| `app/crates/primer-core` | All rules without a user interface: packages, rendering, quiz, progress, library, tutor protocol |
| `app/src-tauri` | The Windows program: window, commands, processes |
| `app/ui` | Interface in HTML, CSS and JavaScript modules, without a build step |
| `skill/primer-package` | The skill: instructions, templates, checking scripts |
| `packages` | Sealed packages |
| `fixtures` | A small valid package and a list of faults for the tests of both validators |
| `docs` | Concept note, this specification, package format |

## 2. Skill

The skill works through nine stages. A stage starts when the previous one is complete.

| Stage | Result |
| :-- | :-- |
| 1. Intake | Prior knowledge, up to three things the learner wants to be able to do, preferred example |
| 2. Sources | Candidate list for each required source type; identity confirmed by `check_refs.py`; request for closed key sources |
| 3. Scope | Three to five learning goals, exclusions, follow-up topics; confirmed by the learner in conversation |
| 4. Statements | `claims.json` with exact locations, written before the prose |
| 5. Parts | Explainer, toy example with R script, case, quiz, tutor briefing |
| 6. Support check | A separate agent, or a second pass if none is available, reads each source location and judges each statement |
| 7. Number and quiz check | `check_toy.py` compares figure, R script and reference values; the quiz is solved without the key |
| 8. Validation and seal | `validate_package.py`, then `seal_package.py` |
| 9. Delivery | Push to `packages/<id>/`, or a ZIP file if GitHub is not available |

The skill also offers a tutor mode for conversations in Claude. It follows the same `tutor-rules.md` that the application uses.

## 3. Application: architecture

**Technology.** Rust with Tauri 2. The interface runs in WebView2, which is part of Windows 11. All decisions, such as marking, selection of questions, validation and storage, happen in Rust. The interface displays results and forwards input.

**`primer-core`** has no dependency on Tauri, so every rule can be tested without a window.

| Module | Responsibility |
| :-- | :-- |
| `package` | Data types, loading, validation, seal |
| `markdown` | Conversion of the package dialect into safe HTML |
| `quiz` | Sessions, marking, selection for refreshers, summary |
| `progress` | Append-only record of learning events |
| `library` | Package folders, ZIP import, Git commands |
| `tutor` | Teaching instructions, command line, stream parser, rubric marking |
| `settings` | User settings |

**`primer-app`** connects the core to the window. Long operations (Git, tutor) run in the background and report through channels.

## 4. Screens and behaviour

### 4.1 Library

- Lists all packages with title, subtitle, completed parts, last quiz result with date, and the state of the seal.
- Actions: open, refresh, look for new packages, import a ZIP file.
- Shows follow-up topics from all packages that are not yet in the library. "Copy request" puts a ready-made request for Claude on the clipboard.
- On first start it asks for the GitHub address of the library and offers to fetch it.

### 4.2 Package

- Navigation: overview, explainer, toy example, real-world example, quiz, evidence. Each part shows whether it is done and its expected duration.
- **Overview**: learning goals, scope, exclusions with reasons, prerequisites, follow-up topics.
- **Explainer and real-world example**: reading column with formulas. Sources appear in the margin beside each supported passage. "Show evidence" marks all supported passages, so that unsupported text is visible as such. Pointing at a passage or its margin note highlights both. The note opens the full record: statement, source, exact location, what was read.
- **Toy example**: the interactive figure, below it the R script with a copy button.
- **Evidence**: verification steps, open points, all sources with their identity check, all statements, seal.
- The application notes a part as done when the learner says so. The toy example and the texts end with a button for this purpose.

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

### 4.5 Tutor panel

- Opens beside every part. Shows the conversation about the current package and keeps it for the next visit.
- Suggestions depend on the part on screen, for example "Explain this section differently" or "Check my understanding".
- Selected text can be sent with a question. The tutor also learns which section is visible, which values the toy example shows, and which quiz question is open.
- Replies appear while they are written and can be stopped.
- A reply that used the web carries a mark and a list of the pages.
- Statement identifiers in a reply become the same evidence links as in the text.

### 4.6 Settings

GitHub address and state of the library, path and state of Claude Code, model, web search on or off, appearance (system, light, dark), text size, and the location of the data folder.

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

The instruction file contains, in this order: the teaching rules (`tutor-rules.md`), the package data, explainer, R script of the toy example, case, quiz questions, statements with sources, open points, and the package's `tutor.md`.

The answer key is withheld. For questions that have been answered, the message context adds the learner's answer and the result.

Each message starts with a short situation report: visible part and section, selected text, state of the toy example, open question. The learner's text follows separately.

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

## 6. Library

- **Location.** Inside the data folder (section 7), `library` for the copy of the repository and `imported` for ZIP files. The folder lies outside OneDrive because synchronisation services can block Git files.
- **First fetch.** `git clone --depth 1 --filter=blob:none --sparse`, restricted to `packages/`.
- **Update.** At each start and on request: fetch, then set the copy to the state on GitHub. The copy only serves for reading.
- **Sign-in.** Handled by Git Credential Manager. The application stores no access data.
- **ZIP import.** Accepts exactly one package, rejects paths outside the target folder and files that exceed the size limits, and validates before copying.
- If a package exists in both places, the higher version is used.

## 7. Storage

The data folder is `%LOCALAPPDATA%\io.github.kalleef.primer\`. The program itself is installed in `%LOCALAPPDATA%\Primer\`, so an update or removal leaves the data untouched unless the learner chooses to delete it.

| File | Content |
| :-- | :-- |
| `settings.json` | Settings |
| `progress.jsonl` | One JSON object per line for each learning event: part completed, answer, recall text, session start and end |
| `sessions/<package>.quiz.json`, `sessions/<package>.refresher.json` | Interrupted quiz or refresher |
| `conversations/<package>.json` | Conversation with the tutor |
| `instructions/<package>.md` | Teaching material that the tutor receives, written before each question |
| `tutor/` | Empty working folder of the tutor |

Files are written to a temporary file first and then renamed, so an interruption leaves the previous state intact. A damaged line in `progress.jsonl` is skipped and reported.

## 8. Security

- Package content counts as untrusted, because a language model has written it.
- Raw HTML in texts is an error. The renderer escapes all text.
- The toy example runs in a sandboxed frame with its own origin. It has no access to the network, to the application's commands, or to other packages. Its content security policy allows only its own inline scripts, styles and data images.
- Files are served only from the package folder and only for known types. Paths are resolved and checked before access.
- External links open in the default browser and must start with `https://`.
- The interface may call only the commands listed in the capability file.

## 9. Interface design

- **Idea.** Paper, ink and highlighter by day, a chalkboard by night. The highlighter has one meaning: this passage is supported by evidence.
- **Type.** Literata for reading, Fira Sans for controls and numbers, Fira Mono for code. All fonts are included.
- **Colours.** Paper `#FFFFFF`, desk `#E4E9F0`, ink `#1B2C4F`, ballpoint blue `#2446C8`, highlighter `#FFE45E`, right `#1A7350`, wrong `#AE241C`. Chalkboard `#20312B`, chalk `#EEF3ED`.
- **Accessibility.** Contrast of at least 4.5 to 1 for text, complete keyboard operation, visible focus, results marked by symbol and text in addition to colour, reduced motion respected, text size adjustable.
- **Language.** British English. The tutor answers in the language of the question.

## 10. Build and tests

| Check | Where |
| :-- | :-- |
| Formatting of Rust and interface code, types of the interface | Linux |
| `cargo clippy` without warnings, unit and integration tests | Windows |
| Style and tests of the skill scripts, both validators against `fixtures/` | Linux |
| Validation of all files in `packages/` with both validators, including the seal, and recalculation of every toy example | Linux |
| Build of the installer and the portable program | Windows |
| Window test of the installed program: fetch the library, read a package, answer questions, tutor with a stand-in for Claude Code | Windows (WebView2), during development also Linux (WebKit) |

The checks run for the main branch, for pull requests and for version tags. A version tag also publishes a release.

The Windows installer works for the current user without administrator rights. The program is not signed.

## 11. Acceptance criteria

1. A package that follows the format is accepted by both validators. Each faulty example in `fixtures/` is rejected by both with the same error code.
2. A change of a single character in a sealed package is reported in the library and in the evidence view.
3. Every supported passage leads to a statement with source and exact location in at most two clicks.
4. The answer key of an open question never reaches the interface or the tutor.
5. The tutor process has no tools except web search and web fetch, and the application enforces this for each reply.
6. All parts except the tutor work without a network connection.
7. Progress survives a restart, a new version of a package and the loss of a running session.
8. The refresher follows the selection rules in section 4.4.
9. The complete interface can be operated with the keyboard.
10. The program starts on Windows 11 without administrator rights.
