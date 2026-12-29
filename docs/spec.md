# Primer: specification

Status: 28 December 2026. Based on `concept-note.md`. The package format has its own document, `package-format.md`.

## 1. Overview

```text
   Claude (chat, phone or PC)             GitHub: kalleEF/primer             Windows PC
 ┌──────────────────────────┐          ┌─────────────────────────┐     ┌────────────────────────┐
 │ Skill "primer-package"   │  push    │ packages/<id>/          │ git │ Program (Rust, Tauri)  │
 │ intake, sources, writing,├─────────►│ app/ web/ docs/ skill/  ├────►│ library, reader, quiz, │
 │ checks, three reviewers, │          │ workflows build the     │     │ practice, progress,    │
 │ release                  │          │ program and the web app │     │ tutor panel            │
 └──────────────────────────┘          └────────────┬────────────┘     └─────┬────────────┬─────┘
                                                    │ GitHub Pages           │ starts     │ starts
                                       ┌────────────▼────────────┐ ┌─────────▼──────────┐ ┌▼───────────────┐
                                       │ Web app in any browser: │ │ Claude Code        │ │ R of the       │
                                       │ the same without tutor, │ │ (claude -p) with   │ │ computer, for  │
                                       │ with R inside the page  │ │ the learner's plan │ │ the practice   │
                                       └─────────────────────────┘ └────────────────────┘ └────────────────┘
```

Sections 3 to 9 describe the program. Section 10 says what is different in the web app. Everything else applies to both.

Repository layout:

| Folder | Content |
| :-- | :-- |
| `app/crates/primer-core` | All rules without a user interface: packages, release, rendering, quiz, practice, progress, library, tutor protocol |
| `app/crates/primer-commands` | What the interface can ask for: state, views, commands, and the work with a running R |
| `app/crates/primer-web` | The commands for the browser, compiled to WebAssembly |
| `app/src-tauri` | The Windows program: window, Git, tutor, R as a process, dialogs |
| `app/ui` | Interface in HTML, CSS and JavaScript modules, without a build step |
| `web` | The web app: bridge to the core, R in the page, storage, service worker, build of the site, tests |
| `skill/primer-package` | The skill: instructions, templates, checking scripts |
| `packages` | Released packages, and packages in preparation that wait for a text |
| `fixtures` | A small valid package and a list of faults for the tests of both validators |
| `docs` | Concept note, this specification, package format |

The repository is public: program and skill under the MIT licence, packages and documents under CC BY 4.0. Texts of sources never enter it (concept note, section 5.6). `.gitignore` names the excluded file types, and the workflow `public.yml` fails if one of them was added.

## 2. Skill

**The tree first.** A wish of the learner gets a place in the skill tree before a package is written. `references/tree.md` describes the way: read the tree and the shared terms, look for an existing home, cut the wish to the size of a primer, find its section, go down to the missing foundations, propose the result in the conversation, and change `packages/tree.json` and `packages/terms.json` when the learner has decided. `tree.py` checks structure, foundations, terms and links, prints the tree, and suggests what deserves a look. `tree.py --place ID` prints everything that surrounds a primer.

**Then one package after the other.** The skill works through eight stages. A stage starts when the previous one is complete.

| Stage | Result |
| :-- | :-- |
| 1. Intake | Up to three things the learner wants to be able to do, preferred example. The level is the same for every package: basic knowledge in the area. |
| 2. Sources | Candidate list for each required kind of source; identity confirmed by `check_refs.py`, which also lists open versions; one request for all closed key sources |
| 3. Scope | Three to five learning goals that no neighbour in the tree has, exclusions, follow-up topics; told to the learner in conversation. Names, signs and orders follow the shared terms. |
| 4. Statements | `claims.json` with exact places, written before the prose |
| 5. Parts | Toy example with R script, explainer, case, R practice with data, quiz, entry for the cheat sheet, tutor briefing |
| 6. Own checks | Every statement compared with its source; `check_style.py --texts` finds passages that follow the wording of a source; `check_toy.py` and `check_practice.py` recalculate all numbers and run each solution twice, as learners do; the quiz solved without the key; `marking_test.py` tests the rubrics with sample answers; `validate_package.py` also estimates the minutes |
| 7. Independent review | Three separate agents judge the package. `review_brief.py` prepares their folders without the author's notes and adds the standing wishes of the learner, the place in the tree with goals and terms of the neighbours, and their cheat sheets. `collect_reviews.py` takes the reports over. Rounds follow until all three approve; `seal_package.py` then releases the package. |
| 8. Delivery | Tree and terms brought up to date, push to `packages/<id>/`, or a ZIP file if GitHub is not available |

**Review.** The reviewers `learner`, `teaching` and `method` rate 20 criteria, together 68 ratings, on a scale from 1 to 4. `package-format.md` lists the criteria, `skill/primer-package/references/review.md` the procedure and the sources of the standard. While an important text is missing, an early round is possible. The release needs a round after the text has been read.

**Reading of a section.** As soon as a section has three released primers, and again after further ones, `section_brief.py` prepares their texts for one more independent agent, who reads them in their order and looks for contradictions, repetitions and gaps. The date stands in `tree.json`, and `tree.py` says when the next reading is due.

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
| `progress` | Append-only record of learning events, completion of a primer |
| `tree` | Areas, sections and primers with their foundations, and the primers that come next |
| `library` | Package folders, ZIP import, Git commands |
| `tutor` | Teaching instructions, command line, stream parser, rubric marking |
| `remarks` | Remarks on passages, and the message that takes them to Claude |
| `settings` | User settings |

**`primer-commands`** holds what the interface sees. It has the state of the application, turns packages and results into views, and carries out the commands. It also controls the R of the practice: which steps run, in which order, and what their output means. How R is started and how text reaches it is left to a small interface, `Engine`, which the program fulfils with a process and the web app with webR.

**`primer-app`** connects this to the window. Long operations (Git, tutor, R) run in the background and report through channels.

## 4. Screens and behaviour

### 4.1 First page: the skill tree

- **Next steps for you**, at most three, each with one button: up to two started primers, the latest one first, then new ones that are open, and one completed primer that has rested for more than 30 days. Among the new ones, those that a completed primer has opened come first, and the others follow the order of the tree. A primer whose plan is finished stays a next step as long as another one waits for it. Its entry says what is missing and who waits.
- **The tree**: all areas with their sections, and in each section its question and its primers. A line leads from each primer to the first of its foundations in the same section. Foundations elsewhere are named in words. Area and section say how much is completed and planned, and a section with a released primer leads to its cheat sheet.
- A primer is completed, started, ready, locked, in preparation or planned. Sign, colour and words say which, here and wherever a page names its neighbours. Every title leads to a page of its own. A planned primer has a page with its purpose, its place and a request.
- **The way back.** Whoever returns finds the page as they left it: the same section at the top, the same areas open, and the focus on the link that led away if they used the keyboard.
- **In preparation** lists packages that are not released, with their title and one sentence on what is outstanding. If a text is missing, the list names it with its reference, a link and its use, and "Copy request" puts a ready-made message for Claude on the clipboard. These packages cannot be opened. Ratings and findings of the review do not appear anywhere in the application.
- **A new version in preparation** leaves the released one open. Its entry says that a new version is coming and which texts it still needs.
- **What do you want to learn?** A field for a wish. "Copy the request for Claude" puts it into a message that asks for its place in the tree, the missing foundations and a proposal. The web app leads to GitHub instead, and says beforehand that GitHub publishes the text. The text stays while the learner looks at other pages. An empty field asks for a text. Below stand the first planned primers in the order of their preparation.
- Actions: look for new packages, import a ZIP file.
- On first start it asks for the GitHub address of the library and offers to fetch it.

### 4.2 Package

- Navigation: overview, explainer, toy example, real-world example, quiz, R practice, evidence. Each part shows whether it is done and its expected duration.
- **Overview**: learning goals, the way on, the parts with their minutes, what still opens the entry on the cheat sheet, scope, exclusions with reasons, prerequisites, follow-up topics. Its place in the tree stands at the top: area and section, the primers on which it builds, and those that build on it. A follow-up topic with a primer in the tree leads there. A package from a ZIP file is marked as such.
- **Links between primers.** A link in a text leads to the overview of another primer or into a section of its explainer. The place on the page stays, so "back" returns to it.
- **Plan.** At the first visit, the overview asks what the learner wants to work through: the full primer, quiz first, only the quiz, only the R practice, or an own choice of parts, each with its minutes. The plan decides which part the program suggests next. It can be changed at any time, and every part stays open. If a plan does not complete the primer, the page says so before the start. At its end, the missing condition is the main way on, before the refresher.
- After a finished quiz, the overview lists the sections behind the mistakes, so that whoever started with the quiz reads only what is missing.
- **Notes on skipping.** A section can start with a note that says who can pass it. Its button leads to the next section.
- **Explainer and real-world example**: reading column with formulas. Sources appear in the margin beside each supported passage. "Show evidence" marks all supported passages, so that unsupported text is visible as such. Pointing at a passage or its margin note highlights both. The note opens the full record: statement, source, exact location, what was read. Numbers that the package has calculated itself are labelled as own calculation.
- **Toy example**: the interactive figure, below it the R script with a copy button. The script stays closed until the learner opens it, because it contains solutions to the tasks of the figure.
- **Evidence**: what remains uncertain, all sources with terms of use of the data, all statements, version and date of the release.
- Quiz, refresher and practice stay in memory. After a look at another page, outputs, running work, unsent answers and the place on the page are as before.
- The application notes a part as done when the learner says so. The texts, the toy example and the practice end with a button for this purpose.

### 4.3 Quiz

1. The question appears. Multiple-choice options are in random order. Hints can be opened one after another.
2. The learner answers and chooses one of four confidence levels: guessing, unsure, fairly sure, certain.
3. The result appears with an explanation, the supporting evidence and a link to the section.
4. After the last question a summary shows the result for each learning goal and a table of confidence against correctness. Confident errors come first in the list of points to revisit.

Marking:

- **Choice**: correct option.
- **Number**: absolute difference to the answer at most `tolerance`. Decimal comma and decimal point are accepted, as are the unit, a simple fraction, a Unicode minus sign and a full stop at the end. An input with two meanings, such as `5,000`, leads to a question and does not count as an answer. If the value matches an entry in `slips`, its feedback appears.
- **Text**: the tutor judges each rubric criterion as met, partly met or missing. Points are the full value, half the value or zero. An answer counts as correct from three quarters of the points. Without a tutor connection, the learner compares the answer with the rubric and the model answer and marks each criterion. The text can no longer be changed once the rubric is open. While the tutor reads an answer, the learner can go on with other questions or stop the marking.

Each question counts one point in the total. Text questions count the share of rubric points.

The quiz can be operated with the keys A to E for the options, 1 to 4 for the confidence, the arrow keys, and Enter.

An interrupted session can be continued, also with an answer that was not sent yet. A new version of the package only ends it if it changes one of its questions.

### 4.4 Refresher

"Refresh" continues an interrupted refresher or starts a new one.

1. **Recall.** The learner writes what they remember, without looking. The text is stored. The learning goals appear next to it, and the tutor can comment on gaps.
2. **Five questions.** Selection rules:
   1. Up to three questions from earlier results, in this order: wrong with high confidence, wrong, right with low confidence.
   2. Questions from the `refresh` set that were never answered, starting with goals that are not covered yet.
   3. Remaining places go to the questions answered longest ago.
3. **Result** with the sections to read again.

### 4.5 R practice

- Shows the document of the practice as a sequence of texts and code cells. The learner can change any code. Changes are kept, and "Undo my changes" restores the original.
- **Worked steps.** "Run" or Ctrl+Enter runs a step in the R session. Output, messages, warnings, errors and plots appear below it, printed text already while the code runs. Earlier steps that have not run yet, or whose code has changed, run first. If one of them fails, the program says so and leads there. "Stop" ends the code and keeps its output.
- The text after a worked step, up to the next heading, opens when the step has run, so that the learner looks at the result first. It can also be opened at once.
- **Tasks.** The code contains blanks. "Run and check" runs it and compares the named results with the expected ones. A typical error receives its own explanation, and each comparison shows the expression that was calculated. Hints open one after another, the solution after the first check or the last hint. Then the explanation of the result follows.
- **Own data.** "Choose a file" enters the path of a file into the script. The code and output of this step never reach the tutor. The interface offers no question about them, also when a selection only touches the step, and the program refuses a message that contains a line of them.
- **Foreign code.** Before the code of a package from a ZIP file runs for the first time, the learner has to allow it. The same applies to code that has come with a file of progress. A changed package and further code from a file have to be allowed again.
- "Save a copy for RStudio" exports the document with the learner's code, the data and the script of the second route.
- When R or a package is missing, the page says what to do. Packages are installed from CRAN on request.

### 4.6 Tutor panel

- Opens beside every part. Shows the conversation about the current package and keeps it for the next visit. A reply goes on while the learner looks at another package.
- When a new quiz or refresher can repeat questions, the tutor forgets the conversation so far, so that it cannot give away an answer. The learner still sees the messages, with a note.
- Suggestions depend on the part on screen, for example "Explain this section differently" or "Check my understanding".
- Selected text can be sent with a question. The tutor also learns which section is visible, which values the toy example shows, and which quiz question is open. "Ask the tutor" at a step of the practice attaches its code and output.
- Replies appear while they are written and can be stopped.
- A reply that used the web carries a mark and a list of the pages.
- Statement identifiers in a reply become the same evidence links as in the text.

### 4.7 Foundations and locks

- A primer is locked while one of the released primers on which it builds is not completed. Section 4.8 says when that is the case. Overview and evidence can be read all the same. The overview begins with the reason and what each foundation still needs. The contents name the other parts as text with a lock and the word "later". No link leads to them, and an old address of such a part opens the overview, whose heading then says what opens this part.
- Four cases never lock: a foundation that is only planned or in preparation, a primer that the learner has started, a circle in the file, and the setting "Open all primers".
- A primer is started as soon as the learner has opened one of its parts, has chosen a plan, or has changed code in its practice. A look at the overview is not enough.
- A primer can also name others that help with it. Its card and its page say "Best after", and nothing is locked. The overview of a section carries the word "Overview" and comes first.
- When a primer is completed, a message names the primers that it has opened.
- Areas, sections and foundations come from `packages/tree.json`. Packages without a place there stand in an area of their own at the end. An entry without identifier or title is left out, and a missing description stays empty. Without this file, all packages form one section. If it cannot be read, the program says so and does the same.
- The rules stand in the core, so program and web app agree. The interface only shows them.

### 4.8 Cheat sheets

- One page for each section of the tree with at least one released primer. Each completed primer has an entry with ten fields: question, what the method needs and gives, another method, formula, R lines, reading the result, typical mistakes, sentences for a paper, references.
- **Completion.** A primer is completed when its best finished quiz reaches 75 per cent of the points and the R practice is marked as done. Refreshers do not count, because they repeat questions. Both conditions stand on the overview of the package, below the result of the quiz, and on the sheet. The program calculates the state from the record of progress. If the learner opens the practice again, the entry closes again.
- The program sends the interface only entries that are open. For the others it names the title and the missing conditions. A locked primer names its foundations first.
- An address with a section of an earlier version leads to the sheet that has the primer now, or to the list of all sheets.
- **Which method for which question.** From the second open entry on, a table on top of the sheet compares question, requirements and result of the completed methods.
- "Copy the lines" and "Copy text and references" serve the work outside. "Evidence" opens the statements behind an entry.
- **On paper.** "Print or save as PDF" uses a layout of its own. The limits of the package format let each entry fit on one page A4.
- The tutor does not receive the sheet, because its R lines contain solutions of tasks.

### 4.9 Remarks

- "Mark as wrong or unclear" appears at every selected passage of a package or a cheat sheet, in the navigation for the whole page, and at each entry of a cheat sheet. The form asks for the kind (wrong, unclear, something else) and an optional comment. It keeps the version of the package, the place in words, and the passage. Nothing of the step for own data can be marked.
- The page "Remarks" lists them, first those that were not passed on yet. "Copy for Claude" puts one message with all of them on the clipboard. It names the skill and asks for a check against the sources. A remark can be deleted, and it leads back to its place.
- Primer sends the remarks nowhere on its own and never changes a package.

### 4.10 Settings

"Open all primers" for learners who know the foundations already, GitHub address and state of the library, path and state of Claude Code, model, web search on or off, folder and state of R, appearance (system, light, dark), text size, and the location of the data folder.

"Save my progress as a file" writes one JSON file with all learning events, the learner's code with the state of the tasks, the sessions that are not finished, and the remarks. "Load progress from a file" adds what is new:

- Events and remarks that are there already are recognised and left out. The others are sorted in by their time.
- For the code of a step, the newer version counts, also if the learner has put the step back to its original code. A solved task stays solved.
- Of two quizzes or refreshers, the one with the latest work counts, or the one with more answers if both come from the same start. Input that was not sent counts from the start of its session. A quiz that was only opened never takes the place of another.
- New code has to be allowed before it runs (section 4.5).

Conversations with the tutor, settings and the learner's own data files are not part of it. Loading the same file twice changes nothing.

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
- **Permission check.** The first event of each reply lists the available tools. If it contains anything besides `WebSearch` and `WebFetch`, or if the list is missing, the application stops the process and reports it. This guarantees that the tutor cannot change files.
- If a conversation can no longer be resumed, the application starts a new one and passes on the stored messages.

### 5.2 Teaching material

The instruction file contains, in this order: the teaching rules (`tutor-rules.md`), the package data, the place in the skill tree with the neighbours and what is released, explainer, R script of the toy example, case, quiz questions, R practice with its tasks, statements with sources, open points, and the package's `tutor.md`.

The answer key and the solutions of the tasks are withheld. No statement may contain an expected result, which both validators check. In a reply, a link to another primer opens it if the instruction file or the package names this primer. For questions that have been answered, the message context adds the learner's answer and the result.

Each message starts with a short situation report: visible part and section, selected text, state of the toy example, open question, attached step of the practice. For a task that is still open, the tutor is asked to give hints only. A task that is solved, or whose solution is open, may be discussed freely. The learner's text follows separately.

### 5.3 Marking of text answers

The rules for marking stand in `marking-rules.md` of the skill, and the application contains the same file. A separate call without tools and without a stored conversation receives the question, rubric, model answer and learner's answer, and returns JSON according to a schema: for each criterion a verdict, a short reason and the part of the answer it refers to, plus one suggestion for improvement. The application accepts it only if the first event lists no tool besides the form for the result (`StructuredOutput`). It then checks the reply and calculates the points.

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

- **One session.** `Rscript --no-save --no-restore runner.R` starts with the first step and stays open, so all worked steps share one workspace, as in a console. It ends with the program, on request, or when another practice starts.
- **Separate workspaces.** Each task and the step for own data have a workspace of their own, which also sees the objects of the worked steps. A wrong attempt therefore cannot spoil a later one. If such code still changes a table of an earlier step in place, R reports it, and the worked steps run again before anything uses them.
- **Protocol.** The program writes one command per line to the standard input of R. Each report of R is one line on standard output: a marker followed by JSON. Code, printed text and plots pass through files in an exchange folder. The program reads printed text while the code runs, shows the first 200 KB of a step, and stops code that prints more than 20 MB. The names of the runner are hidden, so the learner finds an empty workspace.
- **Order.** The program knows which steps have run with which code. Before a step, it runs all earlier worked steps that are missing or have changed. Steps whose output is on screen already run in silence. No step depends on a task.
- **Second barrier.** While delivered code runs, the functions behind network access, other programs and writing outside the working folder refuse their work. Code that the learner has changed may write anywhere.
- **Marking.** After a task, R calculates the expressions of `tasks.json`, and the program compares the values with the expected ones. The learner sees what the check expects if a result is missing.
- **Stop.** A run can be stopped at any time. R then ends and starts anew with the next run.
- **Packages.** Missing packages are installed from CRAN into the personal library if the common one is protected.

## 7. Library

- **Location.** Inside the data folder (section 8), `library` for the copy of the repository, `kept` for released versions and `imported` for ZIP files. The folder lies outside OneDrive because synchronisation services can block Git files.
- **First fetch.** `git clone --depth 1 --filter=blob:none --sparse`, restricted to `packages/` with the packages and the skill tree, into a folder of its own that moves to its place at the end. A copy without a valid state is fetched again.
- **Update.** At each start and on request: fetch, then set the copy to the state on GitHub. This also restores files that were changed or deleted. The copy only serves for reading.
- **Kept versions.** Before a new state is taken over, the program copies all released packages to `kept`. A copy stays until the repository has a released version of the package again, or no longer contains it.
- **Sign-in.** Handled by Git Credential Manager. The application stores no access data.
- **ZIP import.** Accepts exactly one package, rejects paths outside the target folder and files that exceed the size limits, and validates before copying.
- If a package exists in several places, a released version comes before one in preparation, and then the higher version is used.

## 8. Storage

The data folder is `%LOCALAPPDATA%\io.github.kalleef.primer\`. The program itself is installed in `%LOCALAPPDATA%\Primer\`, so an update or removal leaves the data untouched unless the learner chooses to delete it.

| File | Content |
| :-- | :-- |
| `settings.json` | Settings |
| `progress.jsonl` | One JSON object per line for each learning event: first part opened, plan chosen, part completed, answer, recall text, solved task, session start and end |
| `sessions/<package>.quiz.json`, `sessions/<package>.refresher.json` | Latest quiz or refresher, with answers that were not sent yet |
| `practice/<package>.json` | The learner's code, hints and results of the tasks |
| `practice/<package>/` | Working folder of R with a copy of the data |
| `conversations/<package>.json` | Conversation with the tutor |
| `remarks.json` | Remarks on passages, with the time at which they were copied |
| `instructions/<package>.md` | Teaching material that the tutor receives, written before each question |
| `tutor/` | Empty working folder of the tutor |

Files are written to a temporary file first and then renamed, so an interruption leaves the previous state intact. A damaged line in `progress.jsonl` is skipped and reported. Any other damaged file is renamed, for example to `<package>.unreadable-1.json`. The learner hears where it is, and nothing overwrites it.

## 9. Security

- Package content counts as untrusted, because a language model has written it.
- Raw HTML in texts is an error. The renderer escapes all text.
- Code of the practice runs with the rights of the learner, as in RStudio. The rules of the format therefore exclude functions that reach the network, start programs, change files or settings of the computer, or hide what the code does. Both validators check this, and the program applies the same rules whenever it reads a package: one that breaks them stays closed. A second barrier acts while the code runs (section 6). The independent review reads the code, and it runs only when the learner presses the button. No list of names is complete, so these measures catch mistakes and simple tricks. The learner has to allow code from ZIP files and from files with progress.
- The seal shows whether a file has changed since the release. The program compares the checksum again whenever it hands over a file of the toy example, a figure or data.
- The toy example runs in a sandboxed frame with its own origin. It has no access to the network, to the application's commands, or to other packages. Its content security policy allows only its own inline scripts, styles and data images. The policy also forbids WebRTC, but the Chrome of our tests did not enforce this, so there the independent review of the scripts is the protection.
- Files are served only from the package folder and only for known types. Paths are resolved and checked before access.
- External links open in the default browser and must start with `https://`.
- The interface may call only the commands that are declared in `build.rs` and listed in the capability file.
- Programs that Primer starts belong to one group of Windows (a job object), which ends together with Primer, also after a crash. An entry of the search path that is not absolute is skipped, so no program from the current folder can take the place of Git, Claude Code or R.

## 10. Web app

The web app is public at `https://kalleef.github.io/primer/`. It uses the interface and the rules of the program without changes. A visitor needs no account and installs nothing.

### 10.1 What is different

| Topic | Web app |
| :-- | :-- |
| Tutor | There is none. Its panel, its buttons and its settings do not exist. The introduction for new visitors, the page "About" and the README say that the tutor works only in the downloaded program. |
| Answers in own words | The learner compares them with the rubric and the model answer (section 4.3). |
| Library | The released packages of the main branch. Packages in preparation, the search for packages and the import of ZIP files belong to the program. |
| R practice | R runs inside the page (section 10.3). |
| Remarks | "Report on GitHub" is a link to a new issue of the project with the text of the remarks. The visitor reads and sends it there. A text that is too long for an address is copied first. "Copy for Claude" stands beside it for whoever maintains the packages. |
| Wishes | "Suggest it on GitHub" takes the place of "Copy the request for Claude". It leads to a new issue of the project with the text of the wish. |
| Settings | Appearance, the learner's data, and the licences. "Delete everything here" removes progress, code, remarks, settings and R from the browser. |
| About | How a primer is made, what differs from the program, what happens to the data, and who is behind the project. |
| Impressum | A page of its own (`impressum.html`) with name and address of the provider and the note that the site is no official web presence of the university. It works without scripts and without a second Primer in another tab. The menu, the foot of every page, all messages in place of a page, and the page on R lead to it. |

On screens narrower than about 760 pixels, the contents become a bar at the top with a menu, and the whole page scrolls. On touch screens, buttons and fields are larger. A figure opens in a readable size with a tap on it or with the button below it. A table or a toy example that is wider than the screen moves sideways within its frame, and a shadow shows that there is more. On an iPhone or iPad, the first page advises to put Primer on the home screen first, because Safari deletes what websites have stored after some time without a visit.

### 10.2 Parts

- **Core.** `primer-web` compiles `primer-core` and `primer-commands` to WebAssembly, about 0.9 MB on the way to the browser. The page calls the same commands with the same JSON as in the program.
- **Bridge.** `web/ui/js/bridge.js` takes the place of the file with the same name in `app/ui`. It is the only part of the interface that differs, and it does what the program does through Windows: dialogs, downloads, links, storage.
- **Packages.** `library.json` has the cards of all packages and the skill tree. The content of a package is one file, which is fetched when the package is opened.
- **Storage.** The core works in memory, with the same files as in section 8. After each command, the bridge brings the changes into the database of the browser (IndexedDB) and asks the browser to keep it. A change that cannot be stored waits and is tried again every few seconds. Until it is safe, a message stays on the page. If the files cannot be read at the start, nothing is written, so that nothing is overwritten.
- **Files for the learner.** Progress and practice are saved as downloads. A phone asks where the file should go, if its browser allows this.
- **One tab.** Each tab keeps the files in its memory, so only one of them works at a time. Another tab says so and can take over. If the first one has changes that the browser could not store, it offers to save them as a file.
- **Places.** Each page keeps the place where the learner has left it, until Primer is closed, and in unfinished parts beyond that. "Back" and a new start lead there, and a link to a section leads to the section.

### 10.3 R inside the page

- webR 0.6.1 (R 4.6.0) runs in a thread of its own. Everything else is as in section 6: one session, separate workspaces, the order of the steps, the second barrier, the limits of the output, and the same script `runner.R`. Its commands arrive at the prompt of R, and its reports come back as lines of the console.
- The learner decides when R is loaded, with the size in view. R and the packages of a practice, 28 to 46 MB for the first seven, stay in the browser. Later visits start R from there, also without a connection.
- "Stop" ends the thread at once. The next run starts R again.
- R gets two minutes for its start after the download, because webR does not report every failure. Then the page says what to do, and stored files whose checksum is wrong are fetched again. If the download breaks off, or no byte arrives for a minute, the page says that the connection was interrupted, and a new attempt fetches only the files that are missing. Time in the background does not count, because a phone halts pages there.
- R asks for its files itself, and only the service worker can answer from the store. The start of R therefore waits for a worker that is still on its way. After a reload that passes all stores, the page asks the worker to take over. If the browser has no space to keep R, or allows no service worker, as in some private windows, R is fetched for each practice.
- A file for the step with own data stays in the memory of the page. It may have up to 200 MB, and it has to be chosen again after a new start of the page.
- All R packages of the practices have to exist for webR. If one is missing, the build warns, and the practice says that it works in the program.

### 10.4 Versions, and use without a connection

A service worker keeps the site in the browser. `site.json` lists all files of a version with their checksums. At each start, the worker compares this list with the one on the server and fetches the files that are new. Once all of them are there, the next start uses them, so that files of two versions do not mix. For the same reason, stored files ask the browser to check with the worker each time, instead of taking them from its own memory. One case remains: if the site is opened in a second tab after a release, the first tab gets new files for what it has not loaded yet. A toy example that does not appear for this reason says so and offers to load the page again. R has a folder for each version and a store of its own. Before it reads some files, R asks only for their size, and the worker answers this from the store as well.

The store only helps. If it is full, broken or not allowed, everything comes from the server.

### 10.5 Protection of the visitor

- The rules of the page (content security policy) allow only files of the site itself. Of scripts inside the page, only those of the toy examples may run, each named by its checksum.
- The toy example runs in a closed frame under its own rules, as in the program (section 9).
- The R of the page has no access to files of the computer, except for those that the learner chooses. Primer sends neither them nor the code anywhere. The second barrier (section 6) keeps delivered code from the network. Code that the learner writes may use it, as in the program.
- The site sets no cookies, asks for no names, and does not count its visitors. GitHub stores internet addresses for security, which the page "About" says.
- Most parts of R are free software under the GNU licence. The page `r/` names them with version and licence, and offers the source code of all packages.

### 10.6 Build and publication

`web/build.mjs` puts the site together: the interface, the core, all released packages, webR, the R packages, the rules of the page and the list of files. `web/r-packages.mjs` fetches the compiled R packages from the repository of webR and their source code from CRAN. It takes the current versions, because that repository keeps no older ones, and the tests then run every practice with them. If a primer was released once and its files are not released any more, the build stops. The workflow `web.yml` does this for every change on the main branch, runs the tests in three browsers and hands the site to GitHub Pages. Then it visits the published site, opens a primer and works with R there (`web/look.mjs`), because GitHub Pages delivers files in its own way. This needs one setting of the repository: Settings, Pages, Source: GitHub Actions. Without it, the workflow ends after the tests and says so.

## 11. Interface design

- **Idea.** Paper, ink and highlighter by day, a chalkboard by night. The highlighter has one meaning: this passage is supported by evidence.
- **Type.** Literata for reading, Fira Sans for controls and numbers, Fira Mono for code. All fonts are included.
- **Colours.** Paper `#FFFFFF`, desk `#E4E9F0`, ink `#1B2C4F`, ballpoint blue `#2446C8`, highlighter `#FFE45E`, right `#1A7350`, wrong `#AE241C`. Chalkboard `#20312B`, chalk `#EEF3ED`.
- **Accessibility.** Contrast of at least 4.5 to 1 for text, complete keyboard operation, visible focus, results marked by symbol and text in addition to colour, reduced motion respected, text size adjustable.
- **Language.** British English. The tutor answers in the language of the question.

## 12. Build and tests

| Check | Where |
| :-- | :-- |
| Formatting of Rust and interface code, types of the interface | Linux |
| `cargo clippy` without warnings, unit and integration tests | Windows |
| Style and tests of the skill scripts, both validators against `fixtures/` | Linux |
| Validation of all files in `packages/` with both validators, including review and seal, and recalculation of every toy example and every practice | Linux |
| Build of the installer and the portable program | Windows |
| Window tests of the installed program with a stand-in for Claude Code: the path of a learner from the first fetch to the refresher, and interruptions and faults such as lost connections, damaged files, unsent answers and foreign packages | Windows (WebView2), during development also Linux (WebKit) |
| Tests of the web app: every step and every solution of all practices, the path of a visitor, progress as a file, two tabs, a new version, use without a connection, screens from 320 pixels, no request to other addresses | Linux, in Chromium, WebKit and Firefox |

`app/tests/tutor` holds a test of the tutor with invented learners and of the marking with sample answers. It needs Claude and a reader who judges the replies, so it runs by hand, whenever the rules for the tutor or the marking change.

The checks run for the main branch, for pull requests and for version tags. A version tag also publishes a release, provided that it names the version in `Cargo.toml`.

The workflow App can also be started by hand for a branch. With its option `trial`, failed window tests count as a warning, and GitHub sends no email. The main branch receives only versions that have passed on Windows.

The Windows installer works for the current user without administrator rights. The program is not signed.

## 13. Acceptance criteria

1. A package that follows the format is accepted by both validators. Each faulty example in `fixtures/` is rejected by both with the same error code.
2. A package opens only if all important sources have been read, the independent review is passed for the current content, the seal fits, and its code follows the rules. A change of a single character closes it. A released version stays open while the next one is in preparation.
3. Every supported passage leads to a statement with source and exact location in at most two clicks.
4. The answer key of an open question and the solution of an open task never reach the tutor. The interface receives them after an attempt or, for a task, after the last hint. In a repeated quiz, the tutor no longer knows what was said about the answers.
5. The tutor process has no tools except web search and web fetch, and the application enforces this for each reply.
6. All parts except the tutor work without a network connection. The practice needs R with the named packages. In the web app, this holds after the first visit and the first practice.
7. Progress, code and unsent answers survive a look at another page, a restart, a new version of a package and the loss of a running session.
8. The refresher follows the selection rules in section 4.4.
9. The complete interface can be operated with the keyboard.
10. The program starts on Windows 11 without administrator rights.
11. The first page names every missing text with its reference, link and use. No rating and no finding of the review appears in the application.
12. Every step of the practice runs in the R of the computer and in the R of the web app, and every result is confirmed by a second route.
13. The code and output of the step for own data never reach the tutor.
14. An entry of a cheat sheet opens with 75 per cent in the quiz and a finished practice. The interface receives nothing of a closed entry except its title.
15. The R lines of every cheat sheet run on the data of the practice and agree with another calculation.
16. The learner can start with any part of an open primer. No choice closes a part, and the choice survives a restart.
17. The web app has no tutor and says where to find it. The README says so as well. Every page leads to the Impressum, also without scrolling.
18. The web app itself asks no other address for anything, and sends nothing that the learner enters.
19. No page of the web app is wider than a screen of 320 pixels.
20. A file with progress adds to what a device knows. Loading it twice changes nothing, and its code runs only with permission. Failed storage never overwrites earlier progress.
21. A primer is locked if and only if a released foundation is not completed, the primer is not started, and the setting does not open everything. No fault in `tree.json` locks a primer for ever. A locked primer says at the top of its page what opens it.
22. Every link between primers leads to a package and a section that exist. No primer builds on itself through others.
23. Every passage of a package can be marked as wrong or unclear. The message for Claude contains each remark with package, version, place, passage and comment, and nothing of the step for own data.
