# Primer

Primer teaches one scientific concept at a time. Claude creates a verified learning package, and a Windows program presents it: a short explainer, an interactive toy example with an R script, a real-world example from published research or policy, and a quiz. A tutor in the program answers questions about the page you are reading.

![The explainer of the first package with its evidence margin](docs/pictures/explainer.png)

## Install the program

1. Download the program from the [latest release](https://github.com/kalleEF/primer/releases/latest). `Primer_…_x64-setup.exe` installs it, `Primer-portable.exe` runs without installation. If there is no release yet, open the newest successful run of the [App workflow](https://github.com/kalleEF/primer/actions/workflows/app.yml?query=branch%3Amain+is%3Asuccess). The section "Artifacts" at the bottom of its page contains both files as `primer-windows`.
2. Run the setup file. It installs Primer for your user account and needs no administrator rights. Windows may warn at the first start, because the program is not signed. "More info" and then "Run anyway" starts it.
3. Primer already knows the address of this library. Choose "Fetch the packages". [Git for Windows](https://git-scm.com/downloads/win) has to be installed. It opens a browser window once, in which you sign in to GitHub.

## Connect the tutor

The tutor uses Claude Code on your computer and draws on the limits of your Claude plan.

1. Install Claude Code in PowerShell: `irm https://claude.ai/install.ps1 | iex`
2. Sign in: `claude auth login`
3. Check the connection in the settings of Primer.

The tutor can search the web and read web pages. It has no tools to change files, and Primer checks this for every reply. All other parts work without the tutor and without an internet connection.

## Get a new package

Ask Claude: "Create a Primer package on …". The skill `primer-package` guides the work, from a short intake to the final check. The finished package arrives in this repository, and Primer fetches it at its next start. The library page also offers follow-up topics as ready-made requests.

## What is in this repository

| Folder | Content |
| :-- | :-- |
| `packages` | Learning packages, each sealed with checksums |
| `app` | The program: rules in `crates/primer-core`, window in `src-tauri`, interface in `ui` |
| `skill` | The skill for Claude with its instructions, templates and checking scripts |
| `fixtures` | A small test package and a list of faults that both validators have to find |
| `docs` | [Concept note](docs/concept-note.md), [specification](docs/spec.md), [package format](docs/package-format.md) |

Your progress stays on your computer in `%LOCALAPPDATA%\io.github.kalleef.primer`, in the open text file `progress.jsonl`.

## Development

```text
cd app
npm ci                      tools for the interface and the installer
cargo test --workspace      rules, library, quiz, tutor connection
npm run types               types of the interface
npx tauri dev               start the program with live changes
npx tauri build             build the installer (Windows)
```

The scripts of the skill are checked with `ruff check skill`, `ruff format --check skill` and `python3 -m unittest discover -s skill/tests`.

`npm run window` tests the complete program. It needs `tauri-driver` on Linux or the matching Edge driver on Windows, see `.github/workflows/app.yml`. A tag such as `v1.0.0` publishes a release.
