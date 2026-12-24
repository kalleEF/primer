# Package format, version 1

A package is a folder with fixed file names. The skill writes it, two validators check it (Python in the skill, Rust in the application), and the application presents it. Both validators run against the same example packages in `fixtures/`, which keeps them in agreement.

## 1. Files

```text
concentration-index/          folder name = package id
├── package.json              title, goals, scope, follow-up topics
├── explainer.md              part 1
├── toy/
│   ├── index.html            part 2, interactive figure
│   ├── toy.R                 part 2, the same model in R
│   └── reference.json        expected values for both versions
├── case.md                   part 3, real-world example
├── quiz.json                 part 4
├── sources.json              every source, with its identity check
├── claims.json               every checked statement, with its place in the source
├── tutor.md                  briefing for the tutor
├── verification.json         record of the checks and open points
├── figures/                  optional images (.svg, .png)
└── seal.json                 checksums, written last
```

General rules:

- UTF-8, line endings LF, no other files or folders.
- At most 1 MB per file and 5 MB in total.
- Dates are written as `YYYY-MM-DD`.
- Unknown fields in a JSON file are an error, because they usually are spelling mistakes.

## 2. `package.json`

| Field | Rule |
| :-- | :-- |
| `format`, `format_version` | `"primer-package"`, `1` |
| `id` | Lower-case letters, digits and single hyphens, at most 60 characters, equal to the folder name |
| `version` | `MAJOR.MINOR.PATCH`. Corrections raise PATCH, new or changed questions raise MINOR. |
| `title`, `subtitle`, `field` | At most 80, 160 and 80 characters |
| `language` | Language tag such as `en-GB` |
| `created` | Date |
| `learner` | `level` is `new`, `rusty` or `experienced`; `note` is one sentence |
| `minutes` | `explainer`, `toy`, `case`, `quiz` as whole numbers, 40 to 80 in total |
| `goals` | Three to five entries with `id` (`G1`, `G2`, …) and `text`. Each text starts with a verb that can be observed, such as "calculate" or "explain". |
| `prerequisites` | Up to six entries with `term` and `explanation` |
| `scope` | `includes` is a list of topics; `excludes` is a list of entries with `topic` and `reason` |
| `follow_ups` | Two to six entries with `title`, `why` and `relation` (`next_step`, `background` or `alternative`) |

## 3. Text files: `explainer.md`, `case.md`

CommonMark with tables, plus the additions below. Raw HTML is an error.

**Formulas.** `$…$` inside a line, `$$…$$` as a block, in LaTeX notation that KaTeX supports.

**Sections.** Every second-level heading carries an identifier: `## Binary outcomes {#binary}`. Quiz questions refer to these identifiers.

**Supported passages.** A passage that rests on a checked statement is wrapped in square brackets and followed by the identifiers of the statements:

```markdown
[The index lies between −1 and 1.]{C3} Most published values are far closer to zero.
```

The notation follows the bracketed spans of Pandoc and Quarto. Several identifiers are separated by spaces: `{C3 C7}`. A passage stays within one paragraph, list item or table cell. It contains neither another passage nor a code span, and it may contain formulas.

**Blocks.** A block starts with `:::` and a type and ends with `:::` on its own line. Blocks are not nested.

| Type | Use | Presentation |
| :-- | :-- | :-- |
| `:::formal Title` | Derivations and proofs | Closed, opens on request |
| `:::example Title` | Worked example | Open |
| `:::pitfall Title` | Typical mistake | Open |
| `:::check` | Short question; a line with only `+++` separates question and answer | Answer hidden until requested |

**Images.** `![description](figures/name.svg)`. Only files from `figures/`.

**Links.** Only `https://`.

**Length.** Explainer: 900 to 1,800 words outside `formal` blocks, at most 700 words inside them. Case: 450 to 1,100 words.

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
| `id` | `C1`, `C2`, … without duplicates |
| `text` | The statement in the package's own words, understandable on its own |
| `kind` | `definition`, `fact`, `number`, `interpretation`, or `position`. A `position` is held by some experts and disputed by others. The text names who holds it. |
| `support` | At least one source with a `locator` that leads to the exact place: page, section, equation or table |
| `basis` | `full_text`, `abstract` or `computed`. `computed` means that the package derived a value from published numbers; `note` then states the calculation. |
| `note` | Optional condition or limit |
| `checked` | Date of the support check |

A package with a `position` contains at least two positions that rest on different sources. Every statement is used in at least one part.

## 5. `sources.json`

| Field | Rule |
| :-- | :-- |
| `id` | `S1`, `S2`, … without duplicates |
| `type` | `textbook`, `handbook`, `methods`, `teaching`, `application`, `policy` or `software` |
| `authors` | List in the form `O'Donnell O`. Organisations are written out. |
| `year`, `title` | As in the registry |
| `container`, `volume`, `issue`, `pages` | Journal or publisher and position; optional |
| `doi`, `url` | At least one of the two. `doi` without the resolver address. |
| `open` | `true` if everyone can read the full text free of charge at `url` or `doi` |
| `read` | What the check has read: `full_text`, `part`, `abstract` or `not_read` |
| `used_for` | One sentence on the role of the source |
| `identity` | `status` is `confirmed`; `registry` names where (`Crossref`, `OpenAlex`, `DataCite`, `PubMed` or `Publisher page`); `checked` is the date |
| `notice` | Optional: corrections or other notices |

Sources with `read: "not_read"` are further reading and support no statement. A package contains at least one textbook or handbook, one methods paper, one teaching resource or software documentation, and one application or policy document, all of them read.

## 6. `quiz.json`

`{"questions": [ … ]}` with 8 to 12 questions in the set `core` and 4 to 6 in the set `refresh`. The core set contains at least three `choice`, two `number` and two `text` questions. Every goal appears in at least two core questions and one refresh question.

Fields of every question:

| Field | Rule |
| :-- | :-- |
| `id` | `Q1`, `Q2`, … without duplicates |
| `set` | `core` or `refresh` |
| `type` | `choice`, `number` or `text` |
| `goal` | Identifier of a learning goal |
| `prompt` | Text with formulas; no supported passages |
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
- The page contains three to four guided experiments. Each asks for a prediction first.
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

## 8. `tutor.md`

Four sections, 300 to 900 words in total:

1. `## Misunderstandings` lists typical wrong ideas, a question that reveals each one, and a response that helps.
2. `## Other explanations` offers alternatives to the explainer's wording.
3. `## Toy example` explains the state variables and what to look for.
4. `## Limits` names what the package leaves open and where the tutor should refer to a follow-up topic.

## 9. `verification.json`

| Field | Rule |
| :-- | :-- |
| `completed` | Date |
| `checked_by` | `separate_agent` or `second_pass` |
| `steps` | Five entries in the order `identity`, `support`, `numbers`, `quiz`, `structure`, each with `id`, `result` (`passed` or `passed_with_notes`) and `details` |
| `open_points` | List of remaining uncertainties in plain words; may be empty |

A failed step blocks the seal.

## 10. `seal.json`

```json
{
  "format": "primer-seal",
  "algorithm": "sha256",
  "sealed": "2026-12-24",
  "files": { "package.json": "9f86d081…" }
}
```

`files` lists every file of the package except `seal.json`, with paths in forward-slash notation. The application compares the list and the checksums with the folder. A difference is reported to the learner and the package stays readable.
