# Package format, version 5

A package is a folder with fixed file names. The skill writes it, two validators check it (Python in the skill, Rust in the application), and the application presents it. Both validators run against the same example packages in `fixtures/`, which keeps them in agreement.

## 1. Files

```text
concentration-index/          folder name = package id
├── package.json              title, goals, scope, follow-up topics, open points
├── explainer.md              part 1
├── toy/
│   ├── index.html            part 2, interactive figure
│   ├── toy.R                 part 2, the same model in R
│   └── reference.json        expected values for both versions
├── case.md                   part 3, real-world example
├── quiz.json                 part 4
├── practice/
│   ├── practice.Rmd          part 5, worked steps and tasks in R
│   ├── tasks.json            packages, hints and checks of the tasks
│   ├── solutions.R           one solution for each task
│   ├── second_route.R        the expected values, calculated in another way
│   ├── sheet_test.R          test of the R lines on the cheat sheet
│   ├── data.json             origin and variables of the data
│   └── data/                 the data (.csv)
├── sources.json              every source, with its identity check
├── claims.json               every checked statement, with its place in the source
├── sheet.md                  entry for the cheat sheet of the section
├── tutor.md                  briefing for the tutor
├── verification.json         record of the author's checks
├── reviews.json              independent review: verdicts, ratings and findings
├── figures/                  optional images (.svg, .png)
└── seal.json                 checksums, written last
```

General rules:

- UTF-8 without a byte order mark and line endings LF, the data files included. No other files or folders.
- At most 1 MB per file and 5 MB in total.
- Dates are written as `YYYY-MM-DD`.
- In a JSON file, unknown fields, repeated fields and `null` are errors, because they usually are mistakes. A field without content is left out.
- The word `TODO` marks unfinished places. No finished file contains it.

**Release.** The application opens a package only after its release. Three conditions apply:

1. No important source is missing (section 5).
2. The independent review is passed, and it is about the current content (section 12).
3. The seal fits the files (section 13).

Until then, the library lists the package under "In preparation" and names the missing texts. It shows neither ratings nor findings, because they are made for the author. A package that waits for a text needs neither `reviews.json` nor a seal, since both follow after the text has been read. All other rules apply to it. A package whose code breaks the safety rules of section 8 stays closed in every case.

## 2. `package.json`

| Field | Rule |
| :-- | :-- |
| `format`, `format_version` | `"primer-package"`, `5` |
| `id` | Lower-case letters, digits and single hyphens, at most 60 characters, equal to the folder name |
| `version` | `MAJOR.MINOR.PATCH`. Corrections raise PATCH, new parts and new or changed questions raise MINOR. |
| `title`, `subtitle`, `field` | At most 80, 160 and 80 characters |
| `language` | Language tag such as `en-GB` |
| `created` | Date |
| `learner` | `note`: what the reader knows and does not know, in at most 300 characters. All packages are written for somebody with basic knowledge in the area. |
| `minutes` | `explainer`, `toy`, `case`, `quiz` as whole numbers, 40 to 120 in total; `practice` with 15 to 75 |
| `goals` | Three to five entries with `id` (`G1`, `G2`, …) and `text`. Each text starts with a verb that can be observed, such as "calculate" or "explain". |
| `prerequisites` | Up to six entries with `term` and `explanation` |
| `scope` | `includes` is a list of topics; `excludes` is a list of entries with `topic` and `reason` |
| `follow_ups` | Two to six entries with `title`, `why` and `relation` (`next_step`, `background` or `alternative`) |
| `open_points` | List of what stays uncertain, in plain words for the learner; may be empty |

## 3. Text files: `explainer.md`, `case.md`

CommonMark with tables, plus the additions below. Some notations are errors, because this application, Pandoc and the validators would read them differently: raw HTML, headings underlined with `===` or `---`, headings inside a list or quotation, links and images in reference style (`[text][1]`), and code between `~~~`.

**Formulas.** `$…$` inside a line, `$$…$$` as a block, in LaTeX notation that KaTeX supports. The rules of Pandoc apply: the opening sign is followed directly by a character, the closing sign follows directly on a character, and no digit stands after it. A dollar sign that belongs to no formula is written `\$`, as in `US\$5,000`.

**Sections.** Every second-level heading carries an identifier: `## Binary outcomes {#binary}`. Quiz questions refer to these identifiers.

**Motivation.** The first or the second section of the explainer has the identifier `motivation`. It says why the topic matters before the method begins, and it contains at least one supported passage, because an example from the real world needs a source.

**Supported passages.** A passage that rests on a checked statement is wrapped in square brackets and followed by the identifiers of the statements:

```markdown
[The index lies between −1 and 1.]{C3} Most published values are far closer to zero.
```

The notation follows the bracketed spans of Pandoc and Quarto. Several identifiers are separated by spaces: `{C3 C7}`. A passage stays within one paragraph, list item or table cell. It contains neither another passage nor a code span, and it may contain formulas. A mark that names no statement, such as `{c3}` or `{C03}`, is an error.

**Blocks.** A block starts with `:::` and a type and ends with `:::` on its own line. Blocks are not nested.

| Type | Use | Presentation |
| :-- | :-- | :-- |
| `:::formal Title` | Derivations and proofs | Closed, opens on request |
| `:::example Title` | Worked example | Open |
| `:::pitfall Title` | Typical mistake | Open |
| `:::check` | Short question; a line with only `+++` separates question and answer | Answer hidden until requested |
| `:::skip` | Tells the reader when to pass a section | Beside the heading, with a button that leads to the next section |

A skip note stands directly below a second-level heading. It is one paragraph of at most 240 characters, starts with "Skip this section if you ", names an ability that the reader can check, and contains no supported passage. The explainer has at least two of them; the case and the practice may have some.

**Images.** `![description](figures/name.svg)`. Only files from `figures/`. The description says what the image shows, for people who cannot see it.

**Links.** Addresses that start with `https://`, also between angle brackets, and other primers: `[slope index](primer:slope-and-relative-index-of-inequality)` leads to the overview of this primer, and `[trends](primer:slope-and-relative-index-of-inequality#trend)` to a section of its explainer. The application opens them in place. A copy of the practice for RStudio contains the address of the web app. `tree.py` checks that the target exists.

**Length.** Explainer: 900 to 3,000 words outside `formal` blocks, at most 900 words inside them. Case: 450 to 1,300 words. Numbers, formulas, descriptions of images and skip notes do not count.

## 4. `claims.json`

```json
{
  "claims": [
    {
      "id": "C3",
      "text": "The concentration index lies between -1 and 1.",
      "kind": "fact",
      "support": [{ "source": "S1", "locator": "p. 96" }],
      "basis": "full_text",
      "note": "Holds for unbounded, non-negative variables.",
      "checked": "2026-12-24"
    }
  ]
}
```

| Field | Rule |
| :-- | :-- |
| `id` | `C1`, `C2`, … without duplicates. An identifier belongs to one statement for good: a new statement gets a new number, also if an old one has been removed. Other files cite the identifiers, and nobody would notice that they now point to something else. |
| `text` | The statement in the package's own words, understandable on its own |
| `kind` | `definition`, `fact`, `number`, `interpretation`, or `position`. A `position` is held by some experts and disputed by others. The text names who holds it. |
| `support` | At least one source with a `locator` that leads to the exact place: page, section, equation or table |
| `basis` | `full_text`, `abstract` or `computed`. `computed` means that the package derived a value from published numbers; `note` then states the calculation. |
| `note` | Optional condition or limit |
| `checked` | Date of the support check |

A package with a `position` contains at least two positions that rest on different sources. Every statement is used in the explainer, the case, the practice, a task or a question.

A definition, a position and every statement behind an answer key rest on at least one source that is marked as important (`key`).

Learner and tutor can read every statement at any time. Therefore no statement contains an answer that the learner is supposed to find: no answer with two or more digits in a statement that the question or task itself names, and no result of a task with three or more digits in any statement.

## 5. `sources.json`

| Field | Rule |
| :-- | :-- |
| `id` | `S1`, `S2`, … without duplicates |
| `type` | `textbook`, `handbook`, `methods`, `teaching`, `application`, `policy`, `software` or `data` |
| `key` | `true` if the package cannot do without the source: the original paper of a method that it teaches, unless a later text by the same author with the same reasoning was read in full, and every source that carries a definition, a position or an answer key |
| `authors` | List of all authors in the form `O'Donnell O`. Organisations are written out. The application shortens long lists itself. |
| `year`, `title` | As in the registry |
| `container`, `volume`, `issue`, `pages` | Journal or publisher and position; optional |
| `doi`, `url` | At least one of the two. `doi` without the resolver address. |
| `open` | `true` if everyone can read the full text free of charge at `url` or `doi` |
| `read` | What the check has read: `full_text`, `part`, `abstract` or `not_read` |
| `used_for` | One sentence on the role of the source. The learner reads it if the text is missing. |
| `identity` | `status` is `confirmed` in a finished package, before that `open` or `retracted`; `registry` names where (`Crossref`, `OpenAlex`, `DataCite`, `PubMed` or `Publisher page`); `checked` is the date |
| `notice` | Optional: corrections or other notices |

A source that is no key source and has `read: "not_read"` is further reading. Sources that were not read support no statement.

**Kinds of sources.** At least one source of each of these kinds was read: a textbook or handbook, a methods paper, a teaching resource or software documentation, and an application or policy document.

**Missing texts.** An important text is missing, and the package is therefore closed, in both of these cases:

- A key source was not read in full text (`read` is `abstract` or `not_read`). `part` is enough, since it means that the relevant parts of the full text were read.
- A statement rests on an abstract although it is a definition or a position, is used in the explainer, in the practice or on the cheat sheet, or supports an answer key.

A statement in the real-world example may rest on an abstract. The application marks it.

## 6. `quiz.json`

`{"questions": [ … ]}` with 8 to 12 questions in the set `core` and 4 to 6 in the set `refresh`. The core set contains at least three `choice`, two `number` and two `text` questions. Every goal appears in at least two core questions and one refresh question.

Fields of every question:

| Field | Rule |
| :-- | :-- |
| `id` | `Q1`, `Q2`, … without duplicates |
| `set` | `core` or `refresh` |
| `type` | `choice`, `number` or `text` |
| `goal` | Identifier of a learning goal |
| `prompt` | Text with formulas and, if the question needs one, an image from `figures/`; no supported passages |
| `hints` | One to three hints, from gentle to strong. None states the answer. |
| `explanation` | Shown after the answer: why the correct answer is correct |
| `review` | Section to read again, such as `explainer#binary` or `case#reading` |
| `claims` | At least one statement that supports the answer key |

Additional fields:

- **`choice`**: `options`, three to five entries with `id` (`a`, `b`, …), `text`, `correct` and `feedback`. Exactly one is correct. The feedback of a wrong option names the misunderstanding behind it.
- **`number`**: `answer`, `tolerance` (above zero), `decimals` (requested precision), optional `unit`, and optional `slips`, a list of typical wrong results with `value` and `feedback`.
- **`text`**: `rubric`, two to four entries with `id` (`r1`, …), `criterion` and `points` (1 or 2), and `model_answer`.

## 7. Toy example

`toy/index.html` is one self-contained file. It loads nothing from the network and also works when opened directly in a browser.

- The script element with the id `toy-model` contains only the calculation. It sets `globalThis.toyModel = { defaults, compute }`. `defaults` is an object with the starting state. `compute(state)` returns an object of named numbers and has no side effects.
- A second script draws the figure and connects the controls.
- The page contains three to four guided experiments, each of which asks for a prediction first, and two to three challenges, in which the learner reaches a goal by changing the figure.
- The template of the skill (`skill/primer-package/assets/package/toy/`) brings the look of the application and the order of the experiments. `check_toy.py` plays through pages that follow it.

The page and the application exchange messages with `postMessage`:

| Direction | Message | Purpose |
| :-- | :-- | :-- |
| Page to application | `{source: "primer-toy", type: "state", state, values, compared, note}` | Tells the tutor what the learner sees. `compared` (optional) is a second distribution with `label`, `state` and `values`. `note` (optional) names the experiment and the prediction. |
| Page to application | `{source: "primer-toy", type: "height", height}` | Adjusts the frame. `height` is the height of the content, measured at the body element. |
| Application to page | `{source: "primer", type: "theme", theme}` | `light` or `dark` |

`toy/toy.R` runs from top to bottom with `data.table`, comments every step, and leaves a `data.table` named `results` with the columns `case`, `quantity` and `value`.

`toy/reference.json` holds the expected values:

```json
{
  "tolerance": 1e-6,
  "cases": [{ "case": "default", "state": { "gradient": 0.5 }, "values": { "C": 0.1234 } }]
}
```

`state` lists the entries that differ from `defaults`, or all of them. One case has the name `default`, and all cases have the same quantities. The interactive figure and the R script both have to reproduce every value within the tolerance.

## 8. R practice

The practice is a second session with real open data. The learner works through it in the application, which runs the code in the R installation of the computer. It follows the way from raw data to an interpreted result, and it ends with a step for the learner's own data.

### `practice/practice.Rmd`

An R Markdown document that also works in RStudio. It starts with a header that names the title:

```yaml
---
title: "The concentration index in practice"
output: html_document
---
```

**Text.** The same dialect as in section 3, with three differences, so that Pandoc can read the file as well. A dot precedes each identifier of a statement (`[text]{.C3}`), `check` and `skip` are the only block types (written `::: check` and `::: skip`), and inline R code is not allowed. 350 to 2,000 words.

**Code.** Every chunk starts with a label in lower-case letters, digits and hyphens. There are three kinds:

| Kind | Header | Purpose |
| :-- | :-- | :-- |
| Worked step | `{r prepare-data}` | Complete code that the learner runs, reads and changes. At least three. |
| Task | `{r women-and-men, exercise=TRUE, eval=FALSE}` | Code with blanks (`____`) that the learner completes. Two to five. In at least one of them, a line with nothing but `____` stands for a step without a template. |
| Own data | `{r own-data, own_data=TRUE, eval=FALSE}` | The complete analysis with places for a file path and names of variables. Exactly one, at the end. It contains the line `my_file <- "..."`, in which the application enters the file that the learner chooses. As delivered, it uses a file of the practice, so that it runs at once. |

`fig.width` and `fig.height` set the size of a plot in inches. `fig.alt` describes the plot for people who cannot see it; every chunk that draws one needs it.

- A worked step depends only on earlier worked steps, a task on worked steps before it. The application runs earlier steps on its own when they are needed.
- The text after a worked step, up to the next heading, says what the result means. The application opens it when the step has run, so everything that the learner needs beforehand stands above the step.
- Every chunk begins with a comment, no more than eight lines of code follow each other without one, and lines have at most 100 characters.
- The step for own data runs alone in an empty session, because the learner takes this script along. It loads its packages itself.
- `library()` loads only packages that `tasks.json` lists.

**What code may not do.** The code of a package runs with the rights of the learner. It therefore stays with the data of the practice: it uses no network, starts no programs, changes neither files nor settings, opens no graphics device, and does not hide what it does.

- `refused.txt` in the scripts of the skill and in the application lists the names of functions and packages that no code may contain, also not as a text in quotation marks. Examples are `system`, `download.file`, `fwrite`, `eval` and `get`.
- Functions that read data, such as `fread()`, name their file directly and in quotation marks, and the file stands in `data.json`. In the step for own data, `my_file` takes this place.
- Addresses, raw strings such as `r"(…)"` and the argument `cmd` are errors.

The same rules apply to `toy/toy.R` and to the expressions in `tasks.json`. They catch mistakes and simple tricks. Since no list is complete, the application also blocks these functions while it runs the code, and it asks before it runs the code of an imported package for the first time.

### `practice/tasks.json`

`packages` lists the R packages from CRAN that the practice needs, `data.table` among them. `tasks` contains one entry for each task, in the order of the document:

| Field | Rule |
| :-- | :-- |
| `chunk` | Label of the chunk |
| `title` | At most 80 characters |
| `goal` | Identifier of a learning goal |
| `hints` | One to three, from gentle to strong. None states the answer. |
| `checks` | One to four results that the application compares |
| `explanation` | Shown after the task has been solved: what the result means |
| `claims` | Statements that the explanation rests on; may be empty |

Fields of a check:

| Field | Rule |
| :-- | :-- |
| `label` | Name of the result, such as "C for women" |
| `value` | R expression in one line that returns the number, such as `by_sex[sex == "female", C]` |
| `needs` | What the expression expects, in plain words, such as "a table `by_sex` with the columns `sex` and `C`" |
| `expected`, `tolerance` | Correct number and largest accepted difference |
| `slips` | Optional list of typical wrong results with `value` and `feedback` |

### `practice/solutions.R` and `practice/second_route.R`

`solutions.R` contains the complete code for each task under a line of the form `## ---- women-and-men ----`, in the order of the document. The application shows a solution on request once the learner has tried the task.

`second_route.R` calculates all expected values in a different way, for example with a specialised package or another formula. It runs on its own and leaves a `data.table` named `results` with the columns `task`, `check` (the label) and `value`.

### `practice/data.json`

The data are open: everyone may use and pass them on. `files` contains one entry for each file in `practice/data/`:

| Field | Rule |
| :-- | :-- |
| `file` | Path such as `data/nhanes.csv` |
| `title` | Name of the data set and what the rows are |
| `source` | Identifier of a source of the type `data` |
| `licence` | Terms under which the data may be passed on |
| `retrieved` | Date |
| `rows` | Number of rows without the header |
| `preparation` | How the file was made from the original: selected rows and columns, new names, removed values |
| `variables` | `name` and `description` of every column, in the order of the file |

## 9. Cheat sheet

Each package brings one entry for the cheat sheet of its section in the skill tree (section 14 below). The application opens the entry once the learner has reached 75 per cent in the quiz and has finished the practice. It is a reminder for someone who has learned the method, so it contains nothing that the parts do not teach.

### `sheet.md`

Ten headings in this order, each with content:

| Heading | Content | Longest text |
| :-- | :-- | :-- |
| `## Question` | The question that the method answers, in one sentence | 200 characters |
| `## You need` | Data and conditions | 300 characters |
| `## You get` | The result with its scale or unit | 300 characters |
| `## Another method` | When another method fits better, and which one | 400 characters |
| `## Formula` | The formula with the meaning of every symbol | 900 characters |
| `## In R` | One code block with the language `r` | 24 lines of 80 characters |
| `## Reading the result` | Sign, size and uncertainty | 700 characters |
| `## Typical mistakes` | A list with two to five entries | 900 characters |
| `## In a paper` | A model text for the methods section | 700 characters |
| `## References` | One to four identifiers of sources that were read, such as `S1 S4` | |

- The texts have 120 to 450 words in total. Code, formulas, numbers and identifiers do not count.
- The dialect of section 3 applies, without blocks, images and further headings.
- Supported passages name their statements, as in `[text]{C3}`. The sheet contains at least one, and every statement on it is also used in another part.
- The first three fields also stand in the table "Which method for which question", which compares the completed methods of a section. They have to be understandable on their own.
- The R lines use plain names that the learner replaces, such as a table `dt` with the columns `health` and `income`. They start with a comment that says what they expect. The rules for code in section 8 apply.

### `practice/sheet_test.R`

This script shows that the R lines work. It has two sections:

1. `## ---- before ----` prepares the objects that the lines expect, from the data of the practice.
2. `## ---- after ----` leaves a `data.table` named `results` with the columns `quantity`, `value` (what the lines of the sheet have given) and `expected` (the same quantity from another calculation).

`check_practice.py` runs the first section, the lines of the sheet and the second section in an empty session, and compares both columns.

## 10. `tutor.md`

Seven sections, 350 to 1,800 words in total:

1. `## Misunderstandings` lists typical wrong ideas, a question that reveals each one, and a response that helps.
2. `## Other explanations` offers alternatives to the explainer's wording.
3. `## Toy example` explains the state variables and what to look for.
4. `## Real-world example` says what the learner calculates, where the reading is contested, and what the numbers cannot show.
5. `## Quiz` names typical incomplete answers to the questions in own words, and the question that leads on.
6. `## R practice` names typical errors in the tasks and what the messages of R mean.
7. `## Limits` names what the package leaves open and where the tutor should refer to a follow-up topic.

Identifiers such as `{C3}` lead the tutor to a statement. Unknown identifiers are errors, as in the other texts.

## 11. `verification.json`

| Field | Rule |
| :-- | :-- |
| `completed` | Date |
| `steps` | Five entries in the order `identity`, `support`, `numbers`, `quiz`, `structure`, each with `id`, `result` (`passed` or `passed_with_notes`, before the check `open`) and `details` |

An open step blocks the review. The record is a list for the author; the learner reads the open points in `package.json`.

## 12. `reviews.json`

Three reviewers judge the complete package: one works through it as the learner, one judges the teaching, one checks method and code. They work separately, have not taken part in writing the package, and know neither the author's notes nor the reports of the other roles. `review.md` in the skill explains their work and the meaning of each rating.

| Field | Rule |
| :-- | :-- |
| `reviewers` | Three entries in the order `learner`, `teaching`, `method` |
| `ratings` | One entry for each criterion and artifact of the table below, with `artifact`, `criterion`, `rating` and `reason` |
| `findings` | Every objection, also those that were resolved |

Fields of a reviewer:

| Field | Rule |
| :-- | :-- |
| `independent` | `true` |
| `completed` | Date |
| `content` | Checksum of the content that the reviewer has judged |
| `approach`, `verdict` | What the reviewer did, and the judgement in a few sentences |
| `approved` | `true`: every rating reaches the level for a release, and no serious finding is open |

`content` is one SHA-256 checksum for all files except the three records `verification.json`, `reviews.json` and `seal.json`. It is the checksum of the lines `checksum  path` in the order of the paths, as `sha256sum` prints them. A change of the content therefore ends the validity of a review.

| Criterion | Reviewer | Artifacts | Lowest rating for a release |
| :-- | :-- | :-- | :-- |
| `clarity` | learner | every part, `sheet` | 3 |
| `level`, `engagement` | learner | every part | 3 |
| `pace` | learner | `package` | 3 |
| `coherence` | teaching | every part, `sheet` | 3 |
| `didactic_quality`, `teaching_practice`, `accessibility` | teaching | every part | 3 |
| `assessment` | teaching | `quiz`, `practice` | 3 |
| `alignment`, `focus`, `transfer`, `self_regulation`, `tutoring` | teaching | `package` | 3 |
| `correctness` | method | every part, `sheet`, `package` | 4 |
| `evidence` | method | every part, `sheet` | 4 |
| `method_rigour` | method | every part | 3 |
| `code_transparency` | method | `toy`, `practice`, `sheet` | 3 |
| `depth`, `responsibility` | method | `package` | 3 |

The parts are `explainer`, `toy`, `case`, `quiz` and `practice`. `sheet` is the section for the cheat sheet. `package` stands for the whole and for everything else: goals, prerequisites, scope, follow-up topics, open points and the briefing in `tutor.md`. Ratings: 1 harms learning, 2 needs work, 3 meets the standard of a course at a leading university, 4 exemplary, or for `correctness` and `evidence` without any error.

Fields of a finding:

| Field | Rule |
| :-- | :-- |
| `id` | `F1`, `F2`, … in the order of their arrival |
| `reviewer`, `criterion` | A criterion of the table and its reviewer |
| `artifact` | Any part, `sheet` or `package`, also where this criterion is not rated |
| `severity` | `serious` if it misleads the learner, leaves a question without one defensible answer, blocks a learning goal or makes the code fail; otherwise `minor` |
| `finding` | The objection |
| `resolution` | Answer of the author: what was changed, why nothing was changed, or that the user has decided the point |
| `reply` | Optional: what a reviewer still found missing at a second look |
| `settled` | `true` if a reviewer accepts the answer |

For a release, every serious finding is settled. Minor findings may stay open.

Texts of the reviewers have at most 5,000 characters.

## 13. `seal.json`

```json
{
  "format": "primer-seal",
  "algorithm": "sha256",
  "sealed": "2026-12-24",
  "files": { "package.json": "9f86d081…" }
}
```

`files` lists every file of the package except `seal.json`, with paths in forward-slash notation. The application compares the list and the checksums with the folder. A package with a difference stays closed until the released files are back.

## 14. The skill tree: `packages/tree.json`

This file lies beside the packages and belongs to none of them. It holds all primers, also the planned ones, in areas and sections, and it says what each one builds on. The application makes three things from it: the tree on its first page, the order in which primers open, and one cheat sheet for each section.

```json
{
  "next": ["absolute-and-relative-inequality"],
  "areas": [
    {
      "id": "social-epidemiology",
      "title": "Social epidemiology",
      "description": "How social conditions shape health, and how to measure it.",
      "sections": [
        {
          "id": "measuring-health-inequalities",
          "title": "Measuring health inequalities",
          "question": "How large is an inequality in health, and has it grown?",
          "read": "2027-01-31",
          "primers": [
            {
              "id": "concentration-index",
              "title": "The concentration index",
              "why": "Measures inequality along the whole income ranking in one number.",
              "builds_on": ["absolute-and-relative-inequality"],
              "also": ["Concentration curve and index"]
            }
          ]
        }
      ]
    }
  ]
}
```

| Field | Rule |
| :-- | :-- |
| `next` | Identifiers of planned primers, in the order in which they are meant to be prepared |
| `areas` | Entries with `id`, `title` (at most 80 characters), `description` (at most 160) and `sections` |
| `sections` | Entries with `id`, `title` (at most 80 characters), `question` (at most 120) and `primers`. `read` is optional: the date on which somebody has read all its released primers together. |
| `primers` | Entries with `id`, `title` (at most 80 characters), `why` (one sentence, at most 200) and `builds_on`. Three fields are optional: `after`, `overview` and `also`. |
| `builds_on` | Identifiers of the direct foundations, the closest one first. The tree draws its line to the first one that stands in the same section. |
| `after` | Identifiers of primers that help with this one. The card says "Best after", and nothing is locked. |
| `overview` | `true` for the primer that shows the field of its section. It comes first there, no other primer builds on it, and each section has at most one. |
| `also` | Other titles under which packages recommend this primer |

- The `id` of a primer is the identifier of its package, also before the package exists. The `title` is the title of the package.
- A primer stands in one section only, and after its foundations if they stand there too. Every package of the repository has a place.
- A primer opens when the released primers in `builds_on` are completed. A planned foundation keeps nobody out, and a primer that the learner has started stays open.
- No primer builds on itself through others, and none names a foundation that another one brings along.
- A follow-up topic of a package leads into the tree if a primer has the same title there, in `title` or in `also`.
- The repository is public, so the file describes primers in general words.

The application ignores fields that it does not know. Packages without a place appear under "Further primers".

## 15. Shared terms: `packages/terms.json`

Primers that build on each other have to speak one language. This file holds it for their authors and reviewers. The application does not read it.

```json
{
  "terms": [
    {
      "term": "slope index of inequality",
      "symbol": "SII",
      "meaning": "Gap in the outcome between the two ends of a social ranking, in the unit of the outcome.",
      "home": "slope-and-relative-index-of-inequality#slope"
    },
    {
      "term": "risk ratio",
      "meaning": "The share of people with the outcome in one group divided by the share in another.",
      "home": "generalised-linear-models",
      "avoid": ["relative risk"]
    }
  ],
  "conventions": [
    {
      "sections": ["measuring-health-inequalities"],
      "rule": "A gap is the worst-off end minus the best-off end."
    }
  ]
}
```

| Field | Rule |
| :-- | :-- |
| `term` | The one name that all primers use. Each stands there once. |
| `symbol` | Optional. No symbol stands for two terms. |
| `meaning` | At most 240 characters |
| `home` | The primer that explains the term in full, with the section if there is one. Without a home, each primer explains the term where it uses it. Every released package is the home of at least one term. |
| `avoid` | Optional: names that no primer uses for this |
| `conventions` | Rules with at most 400 characters for signs, units, directions and the names of columns. `sections` names where a rule holds; an empty list stands for the whole tree. |

`scripts/tree.py` of the skill checks both files and the links between the packages, prints the tree and suggests what deserves a look. `references/tree.md` says how the tree grows.
