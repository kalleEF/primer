// @ts-check
/** The R practice: text, code cells, tasks and the learner's own data. The core controls R. */

import { api, stop } from "../api.js";
import { announce, asProblem, inBrowser, listen, notify, openPackage, PARTS, problemBox } from "../app.js";
import { fill, h, rendered, symbol } from "../dom.js";
import { codeEditor } from "../editor.js";
import { addNotes, citeButtons, connectCites } from "../evidence.js";
import { codeBlock } from "../highlight.js";
import { addEnlargers } from "../picture.js";
import { connectSkips, endOfPart, followSections } from "./package.js";

/** @import * as T from "../types.js" */

/** Pause after the last key before the code is saved, in milliseconds. */
const SAVE_DELAY = 600;

/** Time after which the page says that it waits for R, in milliseconds. */
const PATIENCE = 300;

/** Time after which a running step says how long it has been working, in milliseconds. */
const LONG = 5000;

/** Steps whose result the learner has read since the start of the program, as "package step". @type {Set<string>} */
const read = new Set();

/** @param {HTMLElement} page */
export async function practiceView(page) {
  const { manifest } = openPackage();
  const practice = await api.openPractice(manifest.id);
  return new PracticeView(page, manifest.id, practice);
}

/**
 * The page stays in memory while the learner looks something up, so outputs and running code are still
 * there afterwards.
 */
class PracticeView {
  /**
   * @param {HTMLElement} page
   * @param {string} id
   * @param {T.Practice} practice
   */
  constructor(page, id, practice) {
    this.page = page;
    this.id = id;
    this.practice = practice;
    /** @type {Map<string, Cell>} */
    this.cells = new Map();
    /** Cell whose code runs at the moment. @type {Cell | null} */
    this.running = null;
    /** Number of runs so far, which tells the running one from the next. */
    this.runs = 0;
    /** @type {Map<string, ReturnType<typeof setTimeout>>} */
    this.timers = new Map();
    /** The R session whose results the cells show. @type {string | null} */
    this.session = null;
    /** Whether R is being started. */
    this.connecting = false;
    this.state = h("div", { id: "r-state" });
    this.draw();
    listen("loading-r", ({ loaded, total }) => this.showLoading(loaded, total));
  }

  /** Called whenever the page appears. */
  resume() {
    followSections(this.practice.sections);
    // The practice may have been marked as done since the page was drawn
    this.page.querySelector(".end-of-part")?.replaceWith(endOfPart("practice"));
    if (this.running || this.connecting) return;
    if (inBrowser() && this.session === null) this.offer();
    // Another practice may have ended this session of R in the meantime
    else this.start();
  }

  draw() {
    /** Worked step in front of the next text. @type {Cell | null} */
    let before = null;
    const bench = h(
      "div.workbench",
      {},
      this.practice.blocks.map((block) => {
        if (block.type === "text") {
          const prose = rendered("div.prose", block.html);
          addNotes(prose);
          connectSkips(prose, this.practice.sections);
          before?.holdBack(prose);
          return prose;
        }
        const cell = new Cell(block, this);
        this.cells.set(block.label, cell);
        before = block.kind === "worked" ? cell : null;
        return cell.element;
      }),
    );
    fill(
      this.page,
      h("h1", {}, PARTS.practice),
      h(
        "p.lead",
        {},
        `The same concept with real data, in ${inBrowser() ? "an R that runs inside this page" : "your own R"}. Run each step, read its output, and complete the tasks. You can change any code.`,
      ),
      this.state,
      h(
        "div.reading-tools",
        {},
        h(
          "button.button.small",
          { type: "button", id: "save-copy", onclick: () => this.saveCopy() },
          "Save a copy for RStudio",
        ),
        h(
          "button.button.small",
          { type: "button", id: "restart-r", onclick: () => this.restart() },
          "Restart R",
        ),
        h(
          "span.soft",
          { id: "editor-help" },
          `Ctrl+Enter${inBrowser() ? " or Cmd+Enter" : ""} runs a step. Esc and then Tab leaves the code.`,
        ),
      ),
      ...openPackage().data.map(aboutData),
      bench,
      endOfPart("practice"),
    );
  }

  // R ---------------------------------------------------------------------------------------------

  /** Starts R if necessary and shows its version and missing packages. */
  async connect() {
    this.connecting = true;
    const waiting = setTimeout(() => fill(this.state, h("p.soft", {}, "Starting R…")), PATIENCE);
    try {
      this.showStatus(await api.practiceStatus(this.id));
    } catch (error) {
      fill(this.state, this.explain(error));
      throw error;
    } finally {
      clearTimeout(waiting);
      this.connecting = false;
    }
  }

  /**
   * R of the web app is large, so the learner decides when it is loaded. Later visits find it in the
   * browser, and it starts on its own.
   */
  async offer() {
    let size;
    try {
      size = await api.rToLoad(this.practice.packages);
    } catch (error) {
      fill(this.state, this.explain(error));
      return;
    }
    if (this.running || this.connecting || this.session !== null) return;
    if (size === 0) {
      this.start();
      return;
    }
    fill(
      this.state,
      h(
        "p.soft",
        {},
        `R is loaded once, up to ${size} MB, when you run the first step. It then stays in this browser.`,
      ),
      h(
        "div.actions",
        {},
        h("button.button.small", { type: "button", id: "load-r", onclick: () => this.start() }, "Load R now"),
      ),
    );
  }

  /** Starts R. A problem stands at the top of the page, so nobody has to hear of it once more. */
  start() {
    this.connect().catch(() => {});
  }

  /** Shows how much of R the browser has fetched. @param {number} loaded @param {number} total */
  showLoading(loaded, total) {
    if (!this.connecting || total === 0) return;
    const megabytes = (/** @type {number} */ bytes) => Math.round(bytes / 1_000_000);
    const text = loaded < total ? `Loading R: ${megabytes(loaded)} of ${megabytes(total)} MB` : "Starting R…";
    const bar = this.state.querySelector("progress");
    if (bar) {
      bar.value = loaded;
      fill(/** @type {HTMLElement} */ (bar.nextElementSibling), text);
      return;
    }
    fill(
      this.state,
      h(
        "div.loading-r",
        {},
        h("progress", { max: total, value: loaded, "aria-label": "Loading R" }),
        h("span.soft", {}, text),
      ),
    );
  }

  /** Box with a problem of R and what the learner can do about it. @param {unknown} error */
  explain(error) {
    const again = () =>
      h("button.button.small", { type: "button", onclick: () => this.start() }, "Try again");
    const allow = h(
      "button.button.small",
      {
        type: "button",
        "data-action": "trust",
        onclick: async () => {
          await api.trustPackage(this.id);
          this.start();
        },
      },
      "Allow this code",
    );
    return problemBox(error, asProblem(error).kind === "untrusted" ? allow : again());
  }

  /** @param {T.RStatus} status */
  showStatus(status) {
    if (this.session !== status.session) {
      this.forgetRuns();
      this.session = status.session;
    }
    const missing = status.packages.filter((entry) => entry.version === null).map((entry) => entry.name);
    const present = status.packages
      .filter((entry) => entry.version !== null)
      .map((entry) => `${entry.name} ${entry.version}`);
    if (missing.length === 0) {
      this.state.replaceChildren(
        h("p.soft", {}, `R ${status.version} is ready, with ${list(present) || "no further packages"}.`),
      );
      return;
    }
    const names = list(missing);
    this.state.replaceChildren(
      h(
        "div.problem",
        {},
        h(
          "p",
          {},
          `R ${status.version} is ready. The practice also needs ${names}, which your R does not have yet.`,
        ),
        h(
          "div.actions",
          {},
          h(
            "button.button.small.primary",
            { type: "button", id: "install-packages", onclick: () => this.install(names) },
            `Install ${names} from CRAN`,
          ),
        ),
      ),
    );
  }

  /** The workspace of R is empty again. Outputs stay on the page. */
  forgetRuns() {
    for (const cell of this.cells.values()) cell.setRan(false);
  }

  /** R has ended. The next run starts it again. */
  forgetSession() {
    this.forgetRuns();
    if (inBrowser()) this.session = null;
  }

  /** @param {string} names */
  async install(names) {
    const log = h("div.output", { role: "log" });
    let installing = true;
    fill(
      this.state,
      h(
        "div.actions",
        {},
        h("p.soft", {}, `Installing ${names}. This can take a few minutes the first time.`),
        h(
          "button.button.small",
          { type: "button", onclick: () => stop(api.stopStep, () => installing) },
          "Stop",
        ),
      ),
      log,
    );
    try {
      const status = await api.installPackages(this.id, (update) => {
        if (update.type === "output") addText(log, update.kind, update.text);
      });
      this.showStatus(status);
      if (status.packages.some((entry) => entry.version === null)) {
        this.state.append(
          h(
            "p.soft",
            {},
            "The installation did not work. If the messages below mention a connection or a server, check your internet connection and try again.",
          ),
          log,
        );
      }
    } catch (error) {
      fill(this.state, this.explain(error), log);
    } finally {
      installing = false;
    }
  }

  async restart() {
    await api.restartR();
    this.forgetRuns();
    try {
      await this.connect();
    } catch {
      return; // the page already shows why
    }
    notify("R was restarted. Its workspace is empty, and your code is still here.");
  }

  async saveCopy() {
    await this.storeAll();
    const place = await api.savePractice(this.id);
    if (place) notify(inBrowser() ? `Saved as ${place} in your downloads` : `Saved in ${place}`);
  }

  // Cells -----------------------------------------------------------------------------------------

  /** Saves the code shortly after the last change, also if the learner leaves the page. @param {string} label */
  save(label) {
    clearTimeout(this.timers.get(label));
    this.timers.set(
      label,
      setTimeout(() => this.store(label), SAVE_DELAY),
    );
  }

  async storeAll() {
    for (const label of [...this.timers.keys()]) await this.store(label);
  }

  /** @param {string} label */
  async store(label) {
    clearTimeout(this.timers.get(label));
    this.timers.delete(label);
    const cell = this.cells.get(label);
    if (cell) await api.saveCode(this.id, label, cell.editor.text);
  }

  /** @param {Cell} cell */
  async run(cell) {
    if (this.running) return;
    this.runs += 1;
    this.setRunning(cell);
    cell.prepare();
    try {
      if (inBrowser() && this.session === null) await this.connect();
      // Earlier steps can run as well, so their code has to be saved, too.
      await this.storeAll();
      const result = await api.runStep(this.id, cell.step.label, cell.editor.text, (update) =>
        this.cells.get(update.step)?.receive(update),
      );
      if (result.stopped) this.forgetSession();
      cell.finish(result);
    } catch (error) {
      if (asProblem(error).kind === "r") this.forgetSession();
      cell.fail(error);
    } finally {
      this.setRunning(null);
    }
  }

  /** Stops the code of the running cell. */
  stopRun() {
    const number = this.runs;
    return stop(api.stopStep, () => this.running !== null && this.runs === number);
  }

  /** @param {Cell | null} cell */
  setRunning(cell) {
    this.running = cell;
    for (const other of this.cells.values()) other.drawActions();
  }
}

class Cell {
  /**
   * @param {T.Step} step
   * @param {PracticeView} view
   */
  constructor(step, view) {
    this.step = step;
    this.view = view;
    this.editor = codeEditor(step.code, {
      name: `R code, ${this.name}`,
      onChange: () => {
        view.save(step.label);
        this.drawActions();
      },
      onRun: () => view.run(this),
    });
    this.head = h("div.cell-head");
    this.actions = h("div.actions");
    this.help = h("div.hints");
    this.output = h("div.output", { hidden: true });
    this.verdict = h("div", { "aria-live": "polite" });
    this.solution = h("div.solution", { hidden: true });
    /** Whether the code has run in the current R session. */
    this.ran = false;
    /** Opens the text about the result. @type {() => void} */
    this.openReading = () => {};
    this.element = h(
      "section.cell",
      { class: step.kind.replace("_", "-"), "data-step": step.label, "aria-label": this.name },
      this.head,
      this.editor.element,
      this.actions,
      this.help,
      this.output,
      this.verdict,
      this.solution,
    );
    connectCites(this.element);
    this.drawHead();
    this.drawActions();
    this.drawHelp();
    if (step.task?.solved) this.drawExplanation(step.task);
  }

  get name() {
    const { kind, label, task } = this.step;
    if (task) return `task ${task.number}: ${task.title}`;
    return kind === "own_data" ? "your own data" : `step ${label}`;
  }

  drawHead() {
    const { kind, task, outdated } = this.step;
    /** @type {(HTMLElement | null)[]} */
    const parts = [];
    if (task) {
      parts.push(
        h(
          "div.cell-title",
          {},
          h("h3", {}, `Task ${task.number}: ${task.title}`),
          task.solved ? h("span.solved", {}, symbol("right"), "Solved") : null,
        ),
        h("p.soft", {}, `Learning goal: ${task.goal}`),
      );
    }
    if (kind === "own_data") {
      parts.push(
        h(
          "p.soft",
          {},
          inBrowser()
            ? "This step stays in your browser. Neither your data nor your code are sent anywhere. After a new start of the page, choose the file again."
            : "This step stays on your computer. The tutor receives neither its code nor its output.",
        ),
      );
    }
    if (outdated) {
      parts.push(
        h(
          "p.new-code",
          {},
          "A new version of the package has other code here. ",
          h(
            "button.button.small",
            {
              type: "button",
              onclick: () => {
                this.step.outdated = false;
                this.editor.text = this.step.original;
                this.drawHead();
              },
            },
            "Use the new code",
          ),
        ),
      );
    }
    fill(this.head, ...parts);
    this.head.hidden = parts.length === 0;
  }

  /** Draws the buttons again. The keyboard focus stays on the button that has it. */
  drawActions() {
    const focused = document.activeElement;
    const action = this.actions.contains(focused) ? focused?.getAttribute("data-action") : null;
    this.fillActions();
    if (!action) return;
    const next = ["run", action]
      .map((name) => this.actions.querySelector(`[data-action="${name}"]:not(:disabled)`))
      .findLast((button) => button !== null);
    if (next instanceof HTMLElement) next.focus({ preventScroll: true });
  }

  fillActions() {
    const { view, step } = this;
    const { kind, task } = step;
    const active = view.running === this;
    const run = /** @type {HTMLButtonElement} */ (
      active
        ? h(
            "button.button.small",
            { type: "button", "data-action": "run", onclick: () => view.stopRun() },
            "Stop",
          )
        : h(
            "button.button.small",
            {
              type: "button",
              class: this.ran || task?.solved ? "" : "primary",
              "data-action": "run",
              onclick: () => view.run(this),
            },
            task ? "Run and check" : this.ran ? "Run again" : "Run",
          )
    );
    run.disabled = view.running !== null && !active;
    const changed = this.editor.text.trimEnd() !== step.original.trimEnd();
    fill(
      this.actions,
      run,
      kind === "own_data"
        ? h(
            "button.button.small",
            { type: "button", "data-action": "file", onclick: () => this.chooseFile() },
            "Choose a file",
          )
        : null,
      task && !task.solved && task.hints.length < task.hints_available
        ? h(
            "button.button.small.plain",
            { type: "button", "data-action": "hint", onclick: () => this.change(api.openTaskHint) },
            task.hints.length === 0 ? "Show a hint" : "Show the next hint",
          )
        : null,
      task && task.solution === null
        ? task.may_see_solution
          ? h(
              "button.button.small.plain",
              { type: "button", "data-action": "solution", onclick: () => this.change(api.openSolution) },
              "Show the solution",
            )
          : h("span.soft", {}, "The solution opens after your first check.")
        : null,
      changed
        ? h(
            "button.button.small.plain",
            {
              type: "button",
              "data-action": "reset",
              onclick: () => {
                this.editor.text = step.original;
              },
            },
            "Undo my changes",
          )
        : null,
      kind === "own_data" || inBrowser()
        ? null
        : h(
            "button.button.small.plain.to-the-right",
            { type: "button", "data-action": "ask", onclick: () => this.askTutor() },
            "Ask the tutor",
          ),
    );
  }

  /** Hints and solution of a task. */
  drawHelp() {
    const { task } = this.step;
    fill(
      this.help,
      task?.hints.map((hint, index) =>
        h("div.hint", {}, h("strong", {}, `Hint ${index + 1}`), rendered("div", hint)),
      ) ?? [],
    );
    this.help.hidden = this.help.childElementCount === 0;
    fill(this.solution, task?.solution ? this.solutionOf(task, task.solution) : null);
    this.solution.hidden = !task?.solution;
  }

  /**
   * Those who have solved the task compare on request. Everyone else has asked for the solution.
   *
   * @param {T.Task} task
   * @param {string} code
   */
  solutionOf(task, code) {
    const content = h(
      "div.script",
      {},
      codeBlock(code, "Solution"),
      h(
        "button.button.small",
        {
          type: "button",
          onclick: () => {
            this.editor.text = code;
          },
        },
        "Put it into the cell",
      ),
    );
    return task.solved
      ? h("details.answer", {}, h("summary", {}, "Compare with another way to solve it"), content)
      : h("div", {}, h("strong", {}, "One way to solve it"), content);
  }

  /** @param {T.Task} task */
  drawExplanation(task) {
    if (!task.explanation) return;
    this.verdict.append(rendered("div.explanation", task.explanation));
    if (task.claims.length === 0) return;
    this.verdict.append(h("p.cites", {}, h("span", {}, "Evidence:"), citeButtons(task.claims)));
  }

  /** Opens a hint or the solution. @param {(id: string, label: string) => Promise<T.Task>} command */
  async change(command) {
    try {
      this.step.task = await command(this.view.id, this.step.label);
      this.drawActions();
      this.drawHelp();
      if (this.step.task.solution && !this.verdict.querySelector(".explanation")) {
        this.drawExplanation(this.step.task);
      }
    } catch (error) {
      this.fail(error);
    }
  }

  async chooseFile() {
    try {
      const path = await api.chooseDataFile();
      if (path) this.editor.enterFile(path);
    } catch (error) {
      this.fail(error);
    }
  }

  askTutor() {
    const output = this.output.hidden ? "" : textOf(this.output);
    announce("ask", {
      step: { label: this.step.label, code: this.editor.text, output },
      about: this.step.task
        ? `R task ${this.step.task.number}: ${this.step.task.title}`
        : `R step ${this.step.label}`,
    });
  }

  // Run -------------------------------------------------------------------------------------------

  prepare() {
    this.clear();
    const seconds = h("span", { "aria-hidden": "true" });
    this.verdict.replaceChildren(h("p.soft", {}, "Running…", seconds));
    const begin = Date.now();
    const clock = setInterval(() => {
      const time = Date.now() - begin;
      if (!seconds.isConnected) clearInterval(clock);
      else if (time >= LONG) seconds.textContent = ` ${Math.round(time / 1000)} seconds so far`;
    }, 1000);
  }

  clear() {
    this.output.replaceChildren();
    this.output.hidden = true;
  }

  /** @param {boolean} ran */
  setRan(ran) {
    this.ran = ran;
    this.drawActions();
    if (ran) this.openReading();
  }

  /**
   * The text after a worked step, up to the next heading, says what the result means. It opens when the
   * step has run, so the learner looks at the output first.
   *
   * @param {HTMLElement} prose
   */
  holdBack(prose) {
    const key = `${this.view.id} ${this.step.label}`;
    const parts = [...prose.children];
    const end = parts.findIndex((part) => part.tagName === "H2");
    const reading = /** @type {HTMLElement[]} */ (end < 0 ? parts : parts.slice(0, end));
    if (reading.length === 0 || read.has(key)) return;
    const showNow = () => {
      this.openReading();
      // The button is gone, so the keyboard goes on with the text
      reading[0].tabIndex = -1;
      reading[0].focus();
    };
    const notice = h(
      "p.held-back",
      {},
      "The text goes on when the step has run. ",
      h("button.button.small.plain", { type: "button", onclick: showNow }, "Show it now"),
    );
    this.openReading = () => {
      read.add(key);
      notice.remove();
      for (const part of reading) part.hidden = false;
      this.openReading = () => {};
    };
    for (const part of reading) part.hidden = true;
    prose.prepend(notice);
  }

  /** @param {T.RunUpdate} update */
  receive(update) {
    switch (update.type) {
      case "started":
        this.clear();
        this.setRan(false);
        break;
      case "output":
        this.output.hidden = false;
        addText(this.output, update.kind, update.text);
        break;
      case "plot": {
        const plot = h(
          "div.plot",
          {},
          h("img", { src: update.image, alt: this.step.alt || "Plot of this step" }),
        );
        addEnlargers(plot);
        this.output.hidden = false;
        this.output.append(plot);
        break;
      }
      case "finished":
        this.setRan(update.ok);
        break;
    }
  }

  /** @param {T.RunResult} result */
  finish(result) {
    this.verdict.replaceChildren();
    if (result.stopped) {
      this.verdict.append(
        h(
          "p.soft",
          {},
          "Stopped. R starts again with the next run, and earlier steps then run on their own.",
        ),
      );
    } else if (result.blocked_by) {
      const earlier = this.view.cells.get(result.blocked_by);
      this.verdict.append(
        h(
          "div.problem",
          {},
          h("p", {}, "An earlier step has an error, so this one did not run."),
          h(
            "div.actions",
            {},
            h(
              "button.button.small",
              {
                type: "button",
                onclick: () => earlier?.element.scrollIntoView({ block: "center" }),
              },
              "Go to that step",
            ),
          ),
        ),
      );
    }
    if (result.task) {
      this.step.task = result.task;
      this.drawHead();
      this.drawHelp();
    }
    if (result.judgement) this.drawJudgement(result.judgement);
  }

  /** @param {T.Judgement} judgement */
  drawJudgement({ passed, checks }) {
    this.verdict.append(
      h(
        "p.verdict",
        { class: passed ? "right" : "wrong" },
        symbol(passed ? "right" : "wrong"),
        passed ? "Solved" : "Not yet",
      ),
      h(
        "ul.checked",
        {},
        checks.map((check) =>
          h(
            "li",
            { class: check.passed ? "right" : "wrong" },
            symbol(check.passed ? "right" : "wrong"),
            h(
              "div",
              {},
              h("p", {}, check.result),
              check.advice ? rendered("div", check.advice) : null,
              h("p.soft.expression", {}, "Compared: ", h("code", {}, check.expression)),
            ),
          ),
        ),
      ),
    );
    if (this.step.task && (passed || this.step.task.solution)) this.drawExplanation(this.step.task);
  }

  /** @param {unknown} error */
  fail(error) {
    const untrusted = asProblem(error).kind === "untrusted";
    fill(this.verdict, untrusted ? this.view.explain(error) : problemBox(error));
  }
}

/**
 * Adds text to an output. Printed text continues the last block.
 *
 * @param {HTMLElement} output
 * @param {T.OutputKind} kind
 * @param {string} text
 */
function addText(output, kind, text) {
  const last = output.lastElementChild;
  if (kind === "text" && last?.classList.contains("text")) last.append(text);
  else output.append(h("pre", { class: kind, tabindex: 0 }, text));
}

/** Text of an output for the tutor. Pictures are described by their alternative text. @param {HTMLElement} output */
function textOf(output) {
  return [...output.children]
    .map((part) => {
      const plot = part.querySelector("img");
      return plot ? `[Plot: ${plot.alt}]` : (part.textContent ?? "");
    })
    .join("\n")
    .replace(/^\n+/, "")
    .trimEnd();
}

/** @param {T.DataFile} data */
function aboutData(data) {
  const source = openPackage().sources.find((entry) => entry.id === data.source);
  return h(
    "details.about-data",
    {},
    h("summary", {}, `About the data: ${data.title}`),
    h(
      "div",
      {},
      h("p", {}, `${data.rows.toLocaleString("en-GB")} rows. ${data.preparation}`),
      h(
        "p",
        {},
        source?.reference ?? "",
        source?.address ? [" ", h("a", { href: source.address }, "Open the source")] : null,
      ),
      h("p.soft", {}, `Terms of use: ${data.licence}`),
      h(
        "dl.pairs",
        {},
        data.variables.map((variable) =>
          h("div", {}, h("dt", {}, h("code", {}, variable.name)), h("dd", {}, variable.description)),
        ),
      ),
    ),
  );
}

/** Joins names as in a sentence. @param {string[]} names */
function list(names) {
  return names.length < 2 ? names.join("") : `${names.slice(0, -1).join(", ")} and ${names.at(-1)}`;
}
