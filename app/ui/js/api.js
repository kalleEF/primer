// @ts-check
/**
 * All commands of the core. The Rust functions are in `src-tauri/src/commands.rs` for the program and in
 * `crates/primer-web/src/dispatch.rs` for the web app.
 */

import { Channel, invoke } from "./bridge.js";

/** @import * as T from "./types.js" */

/** Changes of the progress that the core has not confirmed yet. @type {Set<Promise<unknown>>} */
const underway = new Set();

/** Keeps a change of the progress in mind until it is stored. @template T @param {Promise<T>} change */
function track(change) {
  const end = () => underway.delete(change);
  underway.add(change);
  change.then(end, end);
  return change;
}

export const api = {
  /** @returns {Promise<T.Start>} */
  start: () => invoke("start"),
  /** @returns {Promise<void>} */
  showWindow: () => invoke("show_window"),
  /** Messages that no other command could deliver. @returns {Promise<string[]>} */
  takeNotices: () => invoke("take_notices"),

  /** @returns {Promise<T.Library>} */
  library: () => invoke("library"),
  /** @returns {Promise<{ changed: boolean, library: T.Library }>} */
  updateLibrary: () => invoke("update_library"),
  /** @returns {Promise<T.Library | null>} */
  importPackage: () => invoke("import_package"),

  /** @param {string} id @returns {Promise<T.PackageView>} */
  openPackage: (id) => invoke("open_package", { id }),
  /** @param {string} id @returns {Promise<T.CompletionView>} */
  completion: (id) => invoke("completion", { id }),
  /** Where a primer stands in the skill tree, also if it has no package yet. @param {string} id @returns {Promise<T.Place>} */
  place: (id) => invoke("place", { id }),
  /** @param {string} section @returns {Promise<T.Sheet>} */
  cheatSheet: (section) => invoke("cheat_sheet", { section }),
  /** Notes that the learner has begun with a primer. @param {string} id @param {T.Part} part @returns {Promise<void>} */
  openPart: (id, part) => track(invoke("open_part", { id, part })),
  /** @param {string} id @param {T.Part} part @param {boolean} done @returns {Promise<T.Part[]>} */
  markPart: (id, part, done) => track(invoke("mark_part", { id, part, done })),
  /** @param {string} id @param {T.Part[]} parts @returns {Promise<T.Part[]>} */
  choosePlan: (id, parts) => invoke("choose_plan", { id, parts }),
  /** Waits until opened and marked parts are stored. Whatever reads the progress afterwards is up to date. */
  partsStored: () => Promise.allSettled(underway),

  /** @param {string} id @param {T.Mode} mode @param {boolean} fresh @returns {Promise<T.Session>} */
  openSession: (id, mode, fresh) => invoke("open_session", { id, mode, fresh }),
  /** @param {string} id @param {T.Mode} mode @param {string} question @returns {Promise<T.Session>} */
  openHint: (id, mode, question) => invoke("open_hint", { id, mode, question }),
  /**
   * @param {string} id @param {T.Mode} mode @param {string} question @param {string} text
   * @param {T.Confidence | null} confidence @returns {Promise<void>}
   */
  saveDraft: (id, mode, question, text, confidence) =>
    invoke("save_draft", { id, mode, question, text, confidence }),
  /**
   * @param {string} id @param {T.Mode} mode @param {string} question @param {T.Answer} answer
   * @param {T.Confidence} confidence @returns {Promise<T.Session>}
   */
  answer: (id, mode, question, answer, confidence) =>
    invoke("answer", { id, mode, question, answer, confidence }),
  /**
   * @param {string} id @param {T.Mode} mode @param {string} question @param {string} text
   * @param {T.Confidence} confidence @returns {Promise<T.Session>}
   */
  answerText: (id, mode, question, text, confidence) =>
    invoke("answer_text", { id, mode, question, text, confidence }),
  /** @param {string} id @returns {Promise<void>} */
  stopMarking: (id) => invoke("stop_marking", { id }),
  /**
   * @param {string} id @param {T.Mode} mode @param {string} question @param {string} text
   * @param {T.Confidence} confidence @returns {Promise<T.Session>}
   */
  revealRubric: (id, mode, question, text, confidence) =>
    invoke("reveal_rubric", { id, mode, question, text, confidence }),
  /**
   * @param {string} id @param {T.Mode} mode @param {string} question
   * @param {{ id: string, verdict: T.Verdict }[]} criteria @returns {Promise<T.Session>}
   */
  markOwnText: (id, mode, question, criteria) => invoke("mark_own_text", { id, mode, question, criteria }),
  /** @param {string} id @param {string} text @param {boolean} compared @returns {Promise<T.Session>} */
  saveRecall: (id, text, compared) => invoke("save_recall", { id, text, compared }),

  /** @param {string} id @returns {Promise<T.Practice>} */
  openPractice: (id) => invoke("open_practice", { id }),
  /** @param {string} id @param {string} label @param {string} code @returns {Promise<void>} */
  saveCode: (id, label, code) => invoke("save_code", { id, label, code }),
  /** @param {string} id @returns {Promise<void>} */
  trustPackage: (id) => invoke("trust_package", { id }),
  /** @param {string} id @returns {Promise<T.RStatus>} */
  practiceStatus: (id) => invoke("practice_status", { id }),
  /**
   * @param {string} id @param {(update: T.RunUpdate) => void} onUpdate @returns {Promise<T.RStatus>}
   */
  installPackages: (id, onUpdate) => {
    const updates = new Channel();
    updates.onmessage = onUpdate;
    return invoke("install_packages", { id, updates });
  },
  /**
   * @param {string} id @param {string} label @param {string} code
   * @param {(update: T.RunUpdate) => void} onUpdate @returns {Promise<T.RunResult>}
   */
  runStep: (id, label, code, onUpdate) => {
    const updates = new Channel();
    updates.onmessage = onUpdate;
    return invoke("run_step", { id, label, code, updates });
  },
  /** @returns {Promise<void>} */
  stopStep: () => invoke("stop_step"),
  /** @returns {Promise<void>} */
  restartR: () => invoke("restart_r"),
  /** @param {string} id @param {string} label @returns {Promise<T.Task>} */
  openTaskHint: (id, label) => invoke("open_task_hint", { id, label }),
  /** @param {string} id @param {string} label @returns {Promise<T.Task>} */
  openSolution: (id, label) => invoke("open_solution", { id, label }),
  /** @param {string} id @returns {Promise<string | null>} */
  savePractice: (id) => invoke("save_practice", { id }),
  /** @returns {Promise<string | null>} */
  chooseDataFile: () => invoke("choose_data_file"),
  /** @returns {Promise<T.RStatus>} */
  rStatus: () => invoke("r_status"),
  /**
   * Megabytes of R that the browser does not have yet. Only the web app knows this command.
   *
   * @param {string[]} packages @returns {Promise<number>}
   */
  rToLoad: (packages) => invoke("r_to_load", { packages }),

  /** @returns {Promise<{ path: string, version: string, account: string }>} */
  tutorStatus: () => invoke("tutor_status"),
  /** @param {string} id @returns {Promise<{ messages: T.Message[], forgotten: number }>} */
  conversation: (id) => invoke("conversation", { id }),
  /**
   * @param {string} id @param {T.Situation} situation @param {string} text
   * @param {(update: { html: string, web: T.WebUse[] }) => void} onUpdate
   * @returns {Promise<T.Message>}
   */
  askTutor: (id, situation, text, onUpdate) => {
    const updates = new Channel();
    updates.onmessage = onUpdate;
    return invoke("ask_tutor", { id, situation, text, updates });
  },
  /** @param {string} id @returns {Promise<void>} */
  stopTutor: (id) => invoke("stop_tutor", { id }),
  /** @param {string} id @returns {Promise<void>} */
  clearConversation: (id) => invoke("clear_conversation", { id }),

  /** @returns {Promise<T.Remark[]>} */
  remarks: () => invoke("remarks"),
  /** @param {T.RemarkEntry} entry @returns {Promise<T.Remark[]>} */
  addRemark: (entry) => invoke("add_remark", { entry }),
  /** @param {string} id @returns {Promise<T.Remark[]>} */
  deleteRemark: (id) => invoke("delete_remark", { id }),
  /** @param {string[]} ids @returns {Promise<string>} */
  remarksMessage: (ids) => invoke("remarks_message", { ids }),
  /** @param {string[]} ids @returns {Promise<T.Remark[]>} */
  noteCopied: (ids) => invoke("note_copied", { ids }),

  /** @param {T.Settings} settings @returns {Promise<T.Settings>} */
  saveSettings: (settings) => invoke("save_settings", { settings }),
  /** Place of the file, or `null` after "Cancel". @returns {Promise<string | null>} */
  saveProgress: () => invoke("save_progress"),
  /** Number of new entries, or `null` after "Cancel". @returns {Promise<number | null>} */
  loadProgress: () => invoke("load_progress"),
  /** Only the web app knows this command. It starts the page again. @returns {Promise<void>} */
  deleteEverything: () => invoke("delete_everything"),
  /** @param {string} address @returns {Promise<void>} */
  openLink: (address) => invoke("open_link", { address }),
  /** @returns {Promise<null>} */
  openDataFolder: () => invoke("open_data_folder"),
};

/** Milliseconds between two requests to stop. */
const PAUSE = 250;

/**
 * Stops running work. A request that arrives before the program has registered the work changes
 * nothing there, so it is repeated until the work has ended.
 *
 * @param {() => Promise<void>} request
 * @param {() => boolean} running
 */
export async function stop(request, running) {
  while (running()) {
    await request();
    await new Promise((resolve) => setTimeout(resolve, PAUSE));
  }
}
