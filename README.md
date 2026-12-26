# Primer

Primer teaches one scientific concept at a time. Claude creates a learning package, checks every statement against its source, and has the package judged by three independent reviewers. A Windows program presents the released package in two sessions:

1. **60 to 80 minutes:** a short explainer, an interactive toy example with an R script, a real-world example from published research or policy, and a quiz.
2. **About 45 minutes, on another day:** a practice with real open data in your own R, with worked steps, tasks that the program checks, and a script for your own data.

A tutor in the program answers questions about the page you are reading. A primer that you complete, with 75 per cent in the quiz and the finished practice, opens its section on the cheat sheet of its area: formula, R lines, typical mistakes and sentences for a paper on one page.

![The explainer of the first package with its evidence margin](docs/pictures/explainer.png)

## Packages in this library

| Concept | What the practice works with | R packages besides data.table |
| :-- | :-- | :-- |
| The concentration index | Health and income in the US survey NHANES, 2009 to 2012 | rineq |
| Indices of area deprivation | Indicators of the German index GISD for 400 districts | none |
| Slope and relative index of inequality | Smoking by education in NHANES, 2009 to 2012 | survey |
| Allostatic load | Biomarkers in NHANES, 2009 to 2010 | none |
| G-computation | Smoking cessation and weight in the US cohort NHEFS | none |
| Fixed effects regression | Traffic deaths in 48 US states, 1982 to 1988 | fixest, nlme |
| Clinical prediction modelling | Deaths within ten years in NHANES, 1988 to 2008 | survival |

nlme and survival come with R. Each package starts with goals and prerequisites, names what stays uncertain, and suggests what to learn next.

## Install the program

1. Download the program from the [latest release](https://github.com/kalleEF/primer/releases/latest). `Primer_…_x64-setup.exe` installs it, `Primer-portable.exe` runs without installation. If there is no release yet, open the newest successful run of the [App workflow](https://github.com/kalleEF/primer/actions/workflows/app.yml?query=branch%3Amain+is%3Asuccess). The section "Artifacts" at the bottom of its page contains both files as `primer-windows`.
2. Run the setup file. It installs Primer for your user account and needs no administrator rights. Windows may warn at the first start, because the program is not signed. "More info" and then "Run anyway" starts it.
3. Primer already knows the address of this library. Choose "Fetch the packages". [Git for Windows](https://git-scm.com/downloads/win) has to be installed.

## Connect R

The practice needs [R](https://cran.r-project.org/bin/windows/base/) 4.1 or newer on your computer. Primer finds a normal installation on its own and installs missing R packages when you ask it to. If it does not find R, choose the folder in the settings.

## Connect the tutor

The tutor uses Claude Code on your computer and draws on the limits of your Claude plan.

1. Install Claude Code in PowerShell: `irm https://claude.ai/install.ps1 | iex`
2. Sign in: `claude auth login`
3. Check the connection in the settings of Primer.

The tutor can search the web and read web pages. It has no tools to change files, and Primer checks this for every reply. In the practice, it sees the code and output of a step when you ask about it. The step for your own data stays on your computer. All other parts work without the tutor and without an internet connection.

## Get a new package

Ask Claude: "Create a Primer package on …". The skill `primer-package` guides the work, from a short intake to the release. The finished package arrives in this repository, and Primer fetches it at its next start. The roadmap in the program lists the planned topics by area and offers a ready-made request for each.

**Packages in preparation.** A package opens when all important sources have been read and the independent review is passed. If the author cannot reach a text, the library names it. Send it to Claude, for example as a PDF, and Claude completes the package.

**Texts of sources stay private.** This repository is public. It holds finished packages, written in own words, and never the text of a source. A PDF that you send to Claude is read for the checks only.

## What is in this repository

| Folder | Content |
| :-- | :-- |
| `packages` | Learning packages, each sealed with checksums after its release, and `areas.json` with the roadmap |
| `app` | The program: rules in `crates/primer-core`, window in `src-tauri`, interface in `ui` |
| `skill` | The skill for Claude with its instructions, templates and checking scripts |
| `fixtures` | A small test package and a list of faults that both validators have to find |
| `docs` | [Concept note](docs/concept-note.md), [specification](docs/spec.md), [package format](docs/package-format.md) |

Your progress and your code stay on your computer in `%LOCALAPPDATA%\io.github.kalleef.primer`, in open text formats.

## Licence

Copyright 2026 Karl Emmert-Fees.

- **Program and skill:** [MIT licence](LICENSE). You may use, change and pass on the code if you keep the copyright notice.
- **Learning packages in `packages` and texts in `docs`:** [Creative Commons Attribution 4.0](LICENSE-CC-BY-4.0). You may use, change and pass them on if you name the author, the title and this repository, and say what you have changed.
- **Data of the practices:** the terms in `practice/data.json` of each package apply. The [GNU General Public License](LICENSES/GPL-3.0.txt) covers data files that were taken from an R package under this licence, for example the road data of the package on fixed effects regression.
- **Components of others in the program:** their licences are listed in `app/ui/licences.txt` and in the settings of Primer.

## Development

```text
cd app
npm ci                      tools for the interface and the installer
cargo test --workspace      rules, library, quiz, practice, tutor connection
npm run types               types of the interface
npx tauri dev               start the program with live changes
npx tauri build             build the installer (Windows)
```

The scripts of the skill are checked with `ruff check skill`, `ruff format --check skill` and `python3 -m unittest discover -s skill/tests`. `check_practice.py` runs the practice of a package in R and needs the packages it names, rmarkdown and Pandoc.

`npm run window` tests the complete program. It needs R with data.table, and `tauri-driver` on Linux or the matching Edge driver on Windows, see `.github/workflows/app.yml`. A tag such as `v1.1.0` publishes a release. If you create the release on the website together with its tag, the workflow adds the programs about ten minutes later.
