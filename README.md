# Primer

Primer teaches one scientific concept at a time, and orders the concepts in a skill tree that grows with your wishes. Claude, an AI model, writes a learning package and checks every statement against its source. Three independent reviewers, which are AI agents as well, then judge the package for errors, method and teaching. Mistakes are still possible, so each package names its sources and what remains uncertain. You work through it in two sessions:

1. **About an hour and a half:** an explainer, an interactive toy example with an R script, a real-world example from published research or policy, and a quiz.
2. **About an hour, on another day:** a practice in R with real open data, with worked steps, tasks that Primer checks, and a script for your own data.

**The skill tree** has areas such as social epidemiology, and sections that answer one question, such as "How large is an inequality in health, and has it grown?". In each section, primers build on each other, from simple topics to advanced methods. You complete a primer with 75 per cent in its quiz and with its practice. This opens the primers that build on it, and its entry on the cheat sheet of the section: formula, R lines, typical mistakes and sentences for a paper on one page. Planned primers appear in grey and lock nothing. If you know the foundations already, the settings open everything.

![One area of the skill tree: a completed primer, a started one, and planned ones around them](docs/pictures/tree.png)

Every package is written for somebody with basic knowledge in the area. If you know a topic, choose at the start what you want: everything, the quiz first, only the practice, or your own selection. Notes at the start of some sections say who can skip them.

If a passage seems wrong or unclear, mark it. Primer collects your remarks, so that you can pass them on: from the web app to this project on GitHub, from the program to Claude.

![The explainer of the first package with its evidence margin](docs/pictures/explainer.png)

## Two ways to use Primer

**The tutor works only in the downloaded program.** Both have the same primers, quizzes, practices and cheat sheets.

| | [Web app](https://kalleef.github.io/primer/) | Program for Windows |
| :-- | :-- | :-- |
| Where | In the browser of a computer, tablet or phone, without an account | On a Windows PC, after [installing it](#install-the-program) |
| Skill tree, primers, quiz, refresher, cheat sheets, remarks | Yes | Yes |
| **Tutor for your questions** | **No** | **Yes, with Claude Code and your Claude plan** |
| Quiz answers in your own words | You compare them with the criteria | The tutor marks them, or you compare them yourself |
| R practice | R runs inside the page. There is nothing to install. | Your own R |
| Your progress | In this browser | On this computer |
| Without internet | After the first visit, and the practice after its first start | Yes, except for the tutor and new packages |

A file takes your progress from one to the other, see [below](#take-your-progress-along).

## Packages in this library

| Concept | What the practice works with | R packages besides data.table |
| :-- | :-- | :-- |
| The concentration index | Smoking and income in the US survey NHANES, 2009 to 2012; health by income in Germany and the Netherlands (Eurostat) | rineq, survey |
| Slope and relative index of inequality | Smoking by education in NHANES, 2009 to 2012; health by education in Germany and Italy (Eurostat) | survey |
| Indices of area deprivation | Indicators of the German index GISD for 400 districts, and their reported COVID-19 infections (Robert Koch Institute) | survey |
| Allostatic load | Biomarkers in NHANES, 2009 to 2010 | survey |
| Fixed effects regression | Traffic deaths in 48 US states, 1982 to 1988, and in 27 EU countries, 2009 to 2019 (Eurostat) | fixest, nlme |
| Clinical prediction modelling | Deaths within ten years in NHANES, 1988 to 2008; breast cancer in Rotterdam and Germany | survival |
| G-computation | Smoking cessation and weight in the US cohort NHEFS; bronchitis in a factory in Munich | none |

nlme and survival come with R. Each package starts with goals and prerequisites, names what stays uncertain, and suggests what to learn next.

## Use the web app

1. Open [kalleef.github.io/primer](https://kalleef.github.io/primer/).
2. On a phone or tablet, put Primer on the home screen before you begin. It then opens like an app. On an iPhone or iPad, this also protects your progress: Safari deletes the data of websites that you have not visited for a while, and the home screen has a store of its own.
3. The first practice loads R, between 28 and 46 MB, and keeps it in your browser. Code and output need space, so a computer or a tablet suits the practice better than a phone.

Your progress, code and remarks stay in your browser. The page loads nothing from other addresses, sets no cookies and does not count its visitors. The step for your own data stays in the browser as well: neither the file nor your code is sent anywhere. The page "About" in the web app says more about your data. The [Impressum](https://kalleef.github.io/primer/impressum.html) names the provider.

![Skill tree, toy example and quiz of the web app on a phone](docs/pictures/phone.png)

## Take your progress along

The web app and the program do not know of each other. "Save my progress as a file" in the settings writes your progress, code and remarks into one file. "Load progress from a file" adds it on another device, in another browser or in the program, and keeps what is already there. If a quiz is half finished on both, the one on which you worked last goes on. Before code from a file runs for the first time, Primer asks you, because a file can come from anywhere.

## Install the program

1. Download the program from the [latest release](https://github.com/kalleEF/primer/releases/latest). `Primer_…_x64-setup.exe` installs it, `Primer-portable.exe` runs without installation. If there is no release yet, sign in to GitHub and open the newest successful run of the [App workflow](https://github.com/kalleEF/primer/actions/workflows/app.yml?query=branch%3Amain+is%3Asuccess). The section "Artifacts" at the bottom of its page contains both files as `primer-windows`.
2. Run the setup file. It installs Primer for your user account and needs no administrator rights. Windows may warn at the first start, because the program is not signed. "More info" and then "Run anyway" starts it.
3. Primer already knows the address of this library. Choose "Fetch the packages". [Git for Windows](https://git-scm.com/downloads/win) has to be installed.

## Connect R to the program

The practice of the program needs [R](https://cran.r-project.org/bin/windows/base/) 4.1 or newer on your computer. Primer finds a normal installation on its own and installs missing R packages when you ask it to. If it does not find R, choose the folder in the settings.

## Connect the tutor to the program

The tutor uses Claude Code on your computer and draws on the limits of your Claude plan. This is why the web app has none: a public page has no access to your computer, and it should not ask for your account.

1. Install Claude Code in PowerShell: `irm https://claude.ai/install.ps1 | iex`
2. Sign in: `claude auth login`
3. Check the connection in the settings of Primer.

The tutor can search the web and read web pages. It has no tools to change files, and Primer checks this for every reply. In the practice, it sees the code and output of a step when you ask about it. The step for your own data stays on your computer. All other parts work without the tutor and without an internet connection.

## Get a new package

This part is for whoever maintains a library: the author of this one, or you with a copy of this repository, whose address you enter in the settings of the program. Visitors of the web app are welcome to report errors and wishes as an [issue](https://github.com/kalleEF/primer/issues).

Tell Claude what you want to learn: a question, a method or an article. The first page of Primer has a field for such a wish and turns it into a message. The skill `primer-package` looks for its place in the skill tree, names the foundations that are still missing, and proposes the new primers before anything is written. Then it prepares one after the other, from a short intake to the release. To correct one, paste the remarks that the program has collected. The finished package arrives in this repository. The program fetches it at its next start, and the web app offers it after a few minutes.

**Packages in preparation.** A package opens when all important sources have been read and the independent review is passed. If Claude cannot reach a text, the first page of the program names it. Send it to Claude, for example as a PDF, and Claude completes the package.

**Texts of sources stay private.** This repository is public. It holds finished packages, written in own words, and never the text of a source. A PDF that you send to Claude is read for the checks only.

## What is in this repository

| Folder | Content |
| :-- | :-- |
| `packages` | Learning packages, each sealed with checksums after its release, `tree.json` with the skill tree, and `terms.json` with the terms that all primers share |
| `app` | The program, and what it shares with the web app: rules in `crates/primer-core`, commands in `crates/primer-commands`, interface in `ui` |
| `web` | What only the web app needs, the script that builds its site, and tests in real browsers |
| `skill` | The skill for Claude with its instructions, templates and checking scripts |
| `fixtures` | A small test package and a list of faults that both validators have to find |
| `docs` | [Concept note](docs/concept-note.md), [specification](docs/spec.md), [package format](docs/package-format.md) |

The program keeps your progress and your code in `%LOCALAPPDATA%\io.github.kalleef.primer`, in open text formats.

## Licence

Copyright 2026 Karl Emmert-Fees.

- **Program and skill:** [MIT licence](LICENSE). You may use, change and pass on the code if you keep the copyright notice.
- **Learning packages in `packages` and texts in `docs`:** [Creative Commons Attribution 4.0](LICENSE-CC-BY-4.0). You may use, change and pass them on if you name the author, the title and this repository, and say what you have changed.
- **Data of the practices:** the terms in `practice/data.json` of each package apply. Data files that were taken from an R package keep its licence: the road data of the package on fixed effects regression the [GNU General Public License](LICENSES/GPL-3.0.txt), the factory data of the package on g-computation [version 2](LICENSES/GPL-2.0.txt) of it, and the breast cancer data of the package on clinical prediction modelling the [GNU Lesser General Public License](LICENSES/LGPL-2.1.txt).
- **Components of others in the program and in the web app:** their licences are listed in `app/ui/licences.txt` and in the settings of Primer.
- **R in the web app:** [webR](https://github.com/r-wasm/webr) has compiled R and its packages for browsers. The [page on R](https://kalleef.github.io/primer/r/) of the web app names all of them with their licences and offers their source code.

## Development

```text
cd app
npm ci                      tools for the interface and the installer
cargo test --workspace      rules, library, quiz, practice, tutor connection
npm run types               types of the interface
npx tauri dev               start the program with live changes
npx tauri build             build the installer (Windows)
```

`app/tests/tutor` describes the test of the tutor and of the marking. The scripts of the skill are checked with `ruff check skill`, `ruff format --check skill` and `python3 -m unittest discover -s skill/tests`. `check_practice.py` runs the practice of a package in R and needs the packages it names, rmarkdown and Pandoc.

The web app:

```text
cd web
npm ci                      webR, the test browser and tools
npm run build               build the site in web/site, without the R packages of the practices
npm run serve               open it at http://localhost:8080/primer/
npm test                    work through it in a real browser
```

The build needs Rust with the target `wasm32-unknown-unknown` and the program `wasm-bindgen` in the version of `app/Cargo.lock`. `node r-packages.mjs` fetches the R packages, and `npm run build -- --r-packages r-packages` adds them to the site. The workflow "Web app" does all of this in three browsers and puts the site on GitHub Pages. For a copy of this repository, choose Settings, Pages, Source: GitHub Actions, and enter your own name and address in `web/ui/impressum.html`. The last section of `app/ui/js/views/about.js` names the project as well.

`npm run window` in `app` tests the complete program. It needs R with data.table, and `tauri-driver` on Linux or the matching Edge driver on Windows, see `.github/workflows/app.yml`. To test a branch on Windows, start the workflow App by hand. With "Trial", failed window tests appear as a warning. A tag such as `v1.1.0` publishes a release. If you create the release on the website together with its tag, the workflow adds the programs about ten minutes later.
