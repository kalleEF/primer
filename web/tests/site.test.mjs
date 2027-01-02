// The web app in a browser: learning, progress, phones, no tutor, and nothing from other addresses.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { after, test } from "node:test";
import {
  addProgress,
  completed,
  findStatement,
  ID,
  isReleased,
  packages,
  PLANNED,
  SECTION,
  sections,
  TITLE,
  withCopy,
} from "./library.mjs";
import { DEVICES, disconnect, endBrowser, ENGINE, textOf, until, visit } from "./visit.mjs";

after(endBrowser);

/** All pages of a primer besides its overview. */
const PARTS = ["explainer", "toy", "case", "quiz", "practice", "refresher", "evidence"];

test("a visitor learns what Primer is, and can begin at once", async () => {
  const { page, open, end } = await visit("computer", { settings: null });
  await open();
  assert.match(await textOf(page, "#introduction"), /Every statement names its source/);
  assert.match(await textOf(page, "#introduction"), /The program for Windows also has a tutor/);
  assert.equal(await textOf(page, "#next-steps h2"), "Where to start");
  assert.ok((await page.locator("#next-steps .button.primary").count()) >= 1);
  assert.equal(await page.locator("#update").count(), 0, "a visitor cannot look for packages");

  const first = page.locator("#next-steps [data-package]").first();
  const id = await first.getAttribute("data-package");
  await first.locator(".button.primary").click();
  await page.waitForSelector("#chooser");
  assert.equal(await page.evaluate(() => location.hash), `#/package/${id}`);
  await page.click("#start-plan");
  await page.waitForSelector(".prose h2");
  await page.locator(".end-of-part .button.primary").click();
  await page.waitForSelector("iframe.toy-frame");

  await open();
  assert.equal(await page.locator("#introduction").count(), 0, "the introduction is for new visitors");
  assert.equal(await textOf(page, "#next-steps h2"), "Next steps for you");
  assert.match(await textOf(page, `#next-steps [data-package="${id}"]`), /1 of 5 parts done/);
  assert.match(await textOf(page, `[data-primer="${id}"]`), /Started/);
  await end();
});

test("a link in a text leads to another primer", async () => {
  const { page, open, end } = await visit();
  await open(`#/package/${ID}/explainer`);
  const link = page.locator('.prose a[href^="#/package/"]').first();
  const target = await link.getAttribute("href");
  await link.click();
  await page.waitForSelector("#chooser");
  assert.equal(await page.evaluate(() => location.hash), target);
  await page.goBack();
  await page.waitForSelector(".prose");
  await end();
});

test("the tutor appears nowhere except where the page explains that it is missing", async () => {
  const { page, open, end } = await visit();
  await open();
  const pages = [
    "",
    `#/package/${PLANNED.id}`,
    "#/sheets",
    `#/sheet/${SECTION.id}`,
    "#/remarks",
    "#/settings",
  ];
  for (const hash of [...pages, `#/package/${ID}`, ...PARTS.map((part) => `#/package/${ID}/${part}`)]) {
    await open(hash);
    await page.locator("#introduction").evaluateAll((all) => all.forEach((part) => part.remove()));
    assert.doesNotMatch(await page.locator("body").innerText(), /\btutor\b/i, hash);
  }
  await open("#/about");
  assert.match(await textOf(page, "#page"), /The tutor works only in the program\./);
  const program = page.getByRole("link", { name: "How to get the program for Windows" });
  assert.match((await program.getAttribute("href")) ?? "", /^https:\/\/github\.com\/kalleEF\/primer#/);
  await end();
});

/** Whether the page of the provider is complete. @param {import("playwright").Page} page */
async function isImpressum(page) {
  await page.waitForSelector('h1:has-text("Impressum")');
  const text = await textOf(page, "body");
  assert.match(text, /80809 München\s+Email: \S+@\S+/);
  assert.match(text, /not an official web presence of the Technical University/);
}

test("every page leads to the Impressum", async () => {
  for (const device of ["phone", "computer"]) {
    const { page, context, address, open, end } = await visit(device);
    const height = page.viewportSize()?.height ?? 0;
    for (const hash of ["", "#/settings", `#/package/${ID}/explainer`, `#/package/${ID}/quiz`]) {
      await open(hash);
      await page.locator("#page footer").getByRole("link", { name: "Impressum" }).waitFor();
      if (device === "phone") await page.click("#menu");
      // Without scrolling, also in the longest menu
      const lowest = await page.evaluate(() => {
        const link = document.querySelector('#contents a[href="impressum.html"]');
        return link?.getBoundingClientRect().bottom ?? Infinity;
      });
      assert.ok(lowest > 0 && lowest <= height, `${hash} on a ${device}: ${lowest} of ${height}`);
    }
    const [opened] = await Promise.all([
      context.waitForEvent("page"),
      page.locator("#contents").getByRole("link", { name: "Impressum" }).click(),
    ]);
    await isImpressum(opened);

    // Another tab has no Primer, but the Impressum all the same
    await opened.goto(address);
    await opened.waitForSelector('h1:has-text("Primer is open in another tab")');
    await opened.getByRole("link", { name: "Impressum" }).click();
    await isImpressum(opened);
    await end();
  }
});

test("the toy example works inside its closed frame", async () => {
  const { page, open, end } = await visit();
  await open(`#/package/${ID}/toy`);
  const toy = page.frameLocator("iframe.toy-frame");
  await toy.getByRole("button", { name: "Go to the first experiment" }).click();
  await toy.getByRole("tab", { selected: true, name: /1/ }).waitFor();
  const height = () => page.locator("iframe.toy-frame").evaluate((frame) => frame.clientHeight);
  await until(async () => (await height()) > 500, "the frame takes the height of its content");
  const frame = page.frames().find((entry) => entry !== page.mainFrame());
  const reached = await frame?.evaluate(() =>
    fetch("https://example.org").then(
      () => "yes",
      () => "no",
    ),
  );
  assert.equal(reached, "no", "the rules keep the frame from the network");
  await page.waitForTimeout(200);
  await end().catch((error) => {
    // The browser reports this refusal, which the test has asked for
    const rest = error.actual?.filter((/** @type {string} */ fault) => !fault.includes("example.org"));
    if (!Array.isArray(rest) || rest.length > 0) throw error;
  });
});

test(
  "a finger moves a bar of the toy example, and the page stays",
  { skip: ENGINE !== "chromium" },
  async () => {
    const { page, context, open, end } = await visit("phone");
    await open(`#/package/${ID}/toy`);
    const toy = page.frameLocator("iframe.toy-frame");
    const bar = toy.locator("#bars .column").nth(1);
    const share = toy.locator("input[type=number]").nth(1);
    await bar.waitFor();
    const height = () => page.locator("iframe.toy-frame").evaluate((frame) => frame.clientHeight);
    await until(async () => (await height()) > 500, "the frame takes the height of its content");
    await bar.scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);
    const [before, place, box] = [
      Number(await share.inputValue()),
      await page.evaluate(() => scrollY),
      await bar.boundingBox(),
    ];
    assert.ok(box);

    // The commands of Playwright know only a short tap, so Chrome receives the finger directly
    const chrome = await context.newCDPSession(page);
    const x = box.x + box.width / 2;
    const y = box.y + box.height * 0.6;
    /** @type {(type: "touchStart" | "touchMove" | "touchEnd", way?: number) => Promise<unknown>} */
    const finger = (type, way) =>
      chrome.send("Input.dispatchTouchEvent", {
        type,
        touchPoints: way === undefined ? [] : [{ x, y: y - way, id: 1 }],
      });
    await finger("touchStart", 0);
    for (let way = 7; way <= 84; way += 7) {
      await finger("touchMove", way);
      await page.waitForTimeout(20);
    }
    await finger("touchEnd");
    await until(async () => Number(await share.inputValue()) > before + 30, "the bar follows to the end");
    assert.equal(await page.evaluate(() => scrollY), place, "the page does not scroll with the bar");
    await end();
  },
);

test("the quiz marks answers, and the learner compares an own text with the criteria", async () => {
  const { page, open, reload, end } = await visit();
  await open(`#/package/${ID}/quiz`);
  await page.waitForSelector(".question");
  const total = await page.locator(".steps button").count();
  let texts = 0;
  for (let number = 1; number <= total; number += 1) {
    await page.waitForSelector(`.question .number:has-text("Question ${number} of ${total}")`);
    const choice = (await page.locator("button.option").count()) > 0;
    const text = (await page.locator("#text").count()) > 0;
    if (choice) await page.locator("button.option").first().click();
    else await page.fill(text ? "#text" : "#number", text ? "An answer in own words" : "0.5");
    await page.locator('[data-confidence="unsure"]').click();
    if (number === 1) {
      // The input is still there after a new start, and so is everything that was answered
      await page.waitForTimeout(900);
      await reload();
      await page.waitForSelector(".question");
      const chosen = page.locator('.question [aria-checked="true"]');
      assert.equal(await chosen.count(), choice ? 2 : 1);
    }
    await page.locator(text ? "#mark-myself" : "#check").click();
    if (text) {
      texts += 1;
      await page.waitForSelector(".self-marking");
      assert.equal(await page.locator("#check").count(), 0);
      const rows = await page.locator(".rubric li").all();
      for (const row of rows) await row.locator('input[value="met"]').check();
      await page.click("#save-marking");
    }
    await page.waitForSelector(".result .verdict");
    if (text) assert.match(await textOf(page, ".result"), /Marked by yourself/);
    await page.click("#next");
  }
  assert.ok(texts > 0, "the quiz has a question for own words");
  await page.waitForSelector(".score");
  assert.match(await textOf(page, ".score"), new RegExp(`of ${total} points`));
  await open();
  assert.match(await textOf(page, `[data-package="${ID}"]`), /Quiz on .* points/);
  await end();
});

test("a remark is saved and goes to the clipboard", async () => {
  const { page, context, open, end } = await visit();
  if (ENGINE === "chromium") await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await open(`#/package/${ID}/explainer`);
  await page.locator(".prose p").nth(1).selectText();
  await page.click("#mark-selection");
  await page.fill("#remark-comment", "This needs an example.");
  await page.getByRole("button", { name: "Save the remark" }).click();
  await page.waitForSelector(".notice");
  await open("#/remarks");
  assert.match(await textOf(page, ".remark"), /This needs an example\./);
  await page.click("#copy-remarks");
  if (ENGINE === "chromium") {
    await page.waitForSelector("#copied-remarks");
    const copied = await page.evaluate(() => navigator.clipboard.readText());
    assert.match(copied, /This needs an example\./);
  }
  await end();
});

test("a passage on a cheat sheet can be marked, and its old address still works", async () => {
  const visitor = await visit();
  const { page, open, end } = visitor;
  await addProgress(visitor, { events: completed(packages) });
  // Earlier versions had sections with other names
  await open(`#/sheet/health-inequality/${ID}`);
  await page.waitForSelector(`#sheet-${ID}`);
  assert.equal(await page.evaluate(() => location.hash), `#/sheet/${SECTION.id}/${ID}`);
  assert.equal(await page.evaluate(() => document.activeElement?.id), `entry-${ID}`);
  const passage = page.locator(`#sheet-${ID} [data-field="reading"] p`).first();
  await passage.scrollIntoViewIfNeeded();
  await passage.selectText();
  await page.click("#mark-selection");
  await page.fill("#remark-comment", "Which direction is meant?");
  await page.getByRole("button", { name: "Save the remark" }).click();
  await page.waitForSelector(".notice");
  await open("#/remarks");
  assert.match(await textOf(page, ".remark"), /Cheat sheet, field “Reading the result”/);
  await page.locator(".remark a").click();
  // Without a passage, for example with the keyboard alone, the whole entry can be marked
  await page.locator(`#sheet-${ID}`).getByRole("button", { name: "Mark as wrong or unclear" }).press("Enter");
  assert.match(await textOf(page, "#remark"), /Cheat sheet/);
  await page.keyboard.press("Escape");
  await open("#/sheet/no-section/no-primer");
  await page.waitForSelector('h1:has-text("Cheat sheets")');

  // Only the sheet itself goes to the printer
  await open(`#/sheet/${SECTION.id}`);
  await page.waitForSelector(`#sheet-${ID}`);
  assert.ok(await page.locator(".foot").isVisible());
  await page.emulateMedia({ media: "print" });
  assert.ok(await page.locator(`#sheet-${ID}`).isVisible());
  assert.ok(!(await page.locator(".foot").isVisible()));
  await end();
});

test("the first link of a page leads to its content, and to no other page", async () => {
  const { page, open, end } = await visit();
  await open(`#/package/${ID}/explainer`);
  await page.focus(".skip");
  await page.keyboard.press("Enter");
  assert.equal(await page.evaluate(() => location.hash), `#/package/${ID}/explainer`);
  assert.equal(await textOf(page, "h1"), TITLE);
  assert.equal(await page.evaluate(() => document.activeElement?.id), "page");
  await end();
});

test("a visitor reports a remark to the project", async () => {
  const { page, context, faults, open, close } = await visit("phone");
  await context.route("https://github.com/**", (route) => route.fulfill({ body: "GitHub" }));
  await open(`#/package/${ID}/quiz`);
  await page.click("#menu");
  await page.click("#mark-page");
  await page.fill("#remark-comment", "The first question & its answer do not fit.");
  await page.getByRole("button", { name: "Save the remark" }).click();
  await page.waitForSelector(".notice");
  await open("#/remarks");
  const [opened] = await Promise.all([context.waitForEvent("page"), page.click(".report-remarks")]);
  await opened.waitForURL("https://github.com/**");
  await page.waitForSelector('#copied-remarks:has-text("Passed on")');
  const target = new URL(opened.url());
  assert.equal(target.pathname, "/kalleEF/primer/issues/new");
  assert.equal(target.searchParams.get("title"), `Remarks on ${TITLE}`);
  assert.match(target.searchParams.get("body") ?? "", /The first question & its answer do not fit\./);
  assert.deepEqual(faults, [`asked ${target}`], "nothing else goes to another address");
  await close();
});

test("a marked formula appears in its source form", async () => {
  const { page, open, end } = await visit();
  await open(`#/package/${ID}/explainer`);
  await page.evaluate(() => {
    const paragraph = [...document.querySelectorAll(".prose > p")].find((one) => one.querySelector(".katex"));
    paragraph?.scrollIntoView({ block: "center" });
    if (paragraph) getSelection()?.selectAllChildren(paragraph);
  });
  await page.click("#mark-selection");
  const passage = await textOf(page, "#remark .passage");
  assert.match(passage, /\$[^$]+\$/);
  assert.doesNotMatch(passage, /[\u200b\u2061]/, "no signs of the drawn formula are left");
  await end();
});

test("a long report is copied, and the way to GitHub follows", { skip: ENGINE !== "chromium" }, async () => {
  const { page, context, open, end } = await visit();
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await open(`#/package/${ID}/case`);
  for (const letter of ["a", "b", "c"]) {
    await page.click("#mark-page");
    await page.fill("#remark-comment", letter.repeat(1900));
    await page.getByRole("button", { name: "Save the remark" }).click();
    await page.waitForSelector("#remark", { state: "hidden" });
  }
  await open("#/remarks");
  assert.equal(await page.locator("a.report-remarks").count(), 1, "three of them still fit");
  await open(`#/package/${ID}/case`);
  await page.click("#mark-page");
  await page.fill("#remark-comment", "d".repeat(1900));
  await page.getByRole("button", { name: "Save the remark" }).click();
  await open("#/remarks");
  await page.click("button.report-remarks");
  await page.waitForSelector('a.report-remarks:has-text("Open GitHub and paste them")');
  assert.match(await page.evaluate(() => navigator.clipboard.readText()), /a{1900}[^]*d{1900}/);
  await end();
});

test("a page opens where the learner has left it, also after a new start", async () => {
  const { page, open, reload, end } = await visit("phone");
  await open(`#/package/${ID}/explainer`);
  assert.equal(await page.title(), `Explainer | ${TITLE} | Primer`);
  const heading = page.locator(".prose h2").nth(3);
  await heading.evaluate((element) => scrollBy(0, element.getBoundingClientRect().top - 120));
  const place = () => heading.evaluate((element) => Math.round(element.getBoundingClientRect().top));
  // Formulas change their height a little when their letters arrive
  const isBack = () =>
    until(async () => Math.abs((await place()) - 120) < 30, "the page is at its old place");
  await isBack();
  // A click of Playwright would scroll the page first
  await page.evaluate((part) => {
    location.hash = part;
  }, `#/package/${ID}/quiz`);
  await page.waitForSelector(".question");
  await page.goBack();
  await isBack();
  await reload();
  await isBack();

  // "Back" also leaves a page, and the browser must not move it before that
  const goTo = (/** @type {string} */ hash) =>
    page.evaluate((target) => {
      location.hash = target;
    }, hash);
  await goTo("#/tree");
  await page.waitForSelector(".tree");
  await goTo(`#/package/${ID}/explainer`);
  await isBack();
  await page.goBack();
  await page.waitForSelector(".tree");
  await goTo(`#/package/${ID}/explainer`);
  await isBack();

  // A link leads to its section. After that, the place counts again.
  const section = await page
    .locator('.prose [id^="sec-"]')
    .nth(1)
    .evaluate((one) => one.id.slice(4));
  await goTo(`#/package/${ID}/explainer/${section}`);
  await until(async () => (await place()) > 300, "the link leads to an earlier section");
  await heading.evaluate((element) => scrollBy(0, element.getBoundingClientRect().top - 120));
  await reload();
  await isBack();
  await goTo(`#/package/${ID}/toy`);
  await page.waitForSelector("iframe.toy-frame");
  const height = () => page.evaluate(() => document.documentElement.scrollHeight);
  await until(async () => (await height()) > 1600, "the figure has its height");
  await page.evaluate(() => scrollTo(0, 700));
  await reload();
  await until(async () => (await page.evaluate(() => scrollY)) > 650, "the place in the toy example");
  await goTo(`#/package/${ID}/explainer`);
  await isBack();

  // A part that is done begins at its top the next time
  await page.locator(".end-of-part .button.primary").click();
  await page.waitForSelector("iframe.toy-frame");
  await reload();
  await open(`#/package/${ID}/explainer`);
  await page.waitForTimeout(300);
  assert.equal(await page.evaluate(() => scrollY), 0);
  await end();
});

test("a figure opens larger, and closes with a tap beside it or with Back", async () => {
  const { page, open, end } = await visit("phone");
  await open("#/tree");
  await page.evaluate((id) => (location.hash = `#/package/${id}/explainer`), ID);
  await page.getByRole("button", { name: "Enlarge the figure" }).first().press("Enter");
  await page.waitForSelector("#picture[open] img");
  await page.mouse.click(20, 780);
  await page.waitForSelector("#picture", { state: "hidden" });
  await page.locator(".prose img").first().click();
  await page.waitForSelector("#picture[open] img");
  await page.goBack();
  await page.waitForSelector(".tree");
  assert.equal(await page.locator("#picture[open]").count(), 0);
  await end();
});

test("a figure that does not appear leads to a new start of the page", async () => {
  const { page, context, open, close } = await visit();
  await context.clock.install();
  await page.route("**/toy/index.html", (route) => route.abort());
  await open(`#/package/${ID}/toy`);
  await context.clock.fastForward("00:10");
  await page.waitForSelector('.problem:has-text("The figure has not appeared")');
  await close();
});

test("progress moves to another browser as a file", async () => {
  const first = await visit();
  await first.open(`#/package/${ID}/explainer`);
  await first.page.locator(".end-of-part .button.primary").click();
  await first.page.waitForSelector("iframe.toy-frame");
  await first.open("#/settings");
  const [file] = await Promise.all([first.page.waitForEvent("download"), first.page.click("#save-progress")]);
  assert.match(file.suggestedFilename(), /^primer-progress-\d{4}-\d{2}-\d{2}\.json$/);
  const path = await file.path();

  const second = await visit("phone");
  const load = async () => {
    const [chooser] = await Promise.all([
      second.page.waitForEvent("filechooser"),
      second.page.click("#load-progress"),
    ]);
    await chooser.setFiles({
      name: "progress.json",
      mimeType: "application/json",
      buffer: readFileSync(path),
    });
  };
  await second.open("#/settings");
  await load();
  await second.page.waitForSelector('.notice:has-text("Your progress was added")');
  await load();
  await second.page.waitForSelector('.notice:has-text("Everything in this file was already here.")');
  await second.open();
  assert.match(await textOf(second.page, `[data-package="${ID}"]`), /1 of 5 parts done/);

  // Whoever leaves can take everything along
  first.page.on("dialog", (dialog) => dialog.accept());
  await first.page.click("#delete-everything");
  await first.page.waitForSelector("#introduction");
  await first.end();
  await second.end();
});

test("a phone that can hand over files asks where the progress should go", async () => {
  const { page, context, open, end } = await visit("phone");
  await context.addInitScript(() => {
    const phone = /** @type {any} */ (navigator);
    phone.canShare = () => true;
    phone.share = async (/** @type {{ files: File[] }} */ { files }) => {
      document.title = `${files[0].name} ${(await files[0].text()).includes("primer_progress")}`;
    };
  });
  await open("#/settings");
  await page.click("#save-progress");
  await until(
    async () => /^primer-progress-.*json true$/.test(await page.title()),
    "the file is handed over",
  );
  assert.equal(await page.locator(".notice").count(), 0, "nothing lies in the downloads");
  await end();
});

test("Primer works in one tab at a time", async () => {
  const { page, context, address, open, end } = await visit();
  await open();
  const other = await context.newPage();
  await other.goto(address);
  await other.waitForSelector('h1:has-text("Primer is open in another tab")');
  await other.click("#use-this-tab");
  await other.waitForSelector(".primer-card");
  await page.waitForSelector('h1:has-text("Primer has moved to another tab")');
  assert.deepEqual(page.workers(), [], "R has ended in the tab that was left");
  await page.click("#use-this-tab");
  await page.waitForSelector(".primer-card");
  await other.waitForSelector('h1:has-text("Primer has moved to another tab")');
  await end();
});

// Playwright lets the service worker of Firefox and WebKit not see that the connection is gone
test(
  "after the first visit, Primer works without a connection",
  { skip: ENGINE !== "chromium" },
  async () => {
    const { page, open, reload, faults, close } = await visit();
    await open();
    await page.evaluate(() => navigator.serviceWorker.ready);
    await disconnect(page);
    await reload();
    for (const part of PARTS.filter((part) => part !== "practice")) {
      await open(`#/package/slope-and-relative-index-of-inequality/${part}`);
    }
    await open(`#/package/${ID}/toy`);
    await page.frameLocator("iframe.toy-frame").getByRole("tab").first().waitFor();
    assert.deepEqual(faults, []);
    await close();
  },
);

test("a new version takes over at the next start", { skip: ENGINE !== "chromium" }, async () => {
  await withCopy(async (site, change) => {
    const { page, open, reload, end } = await visit("computer", { site });
    await open();
    await page.evaluate(() => navigator.serviceWorker.ready);
    change("library.json", (text) => text.replaceAll(TITLE, "A new title"));
    change("js/views/about.js", (text) => text.replaceAll("About Primer", "About the new Primer"));

    await reload();
    assert.match(await textOf(page, "#page"), new RegExp(TITLE), "the first version is still complete");
    const fetched = () =>
      page.evaluate(async () => Boolean(await (await caches.open("primer-site")).match("./?next")));
    await until(fetched, "the browser has fetched the new version");
    await reload();
    await page.waitForSelector('.primer-card:has-text("A new title")');
    // Chrome keeps scripts in its memory. They have to be new as well.
    await open("#/about");
    assert.equal(await textOf(page, "#page h1"), "About the new Primer");
    await end();
  });
});

test("a source stands beside its passage, with its place directly below the name", async () => {
  const { page, open, end } = await visit();
  await open(`#/package/${ID}/explainer`);
  const gaps = await page.locator(".note").evaluateAll((notes) =>
    notes.map((note) => {
      const name = document.createRange();
      name.selectNode(/** @type {Node} */ (note.firstChild));
      const place = note.querySelector(".place");
      return place
        ? Math.round(place.getBoundingClientRect().top - name.getBoundingClientRect().bottom)
        : NaN;
    }),
  );
  assert.ok(gaps.length > 10 && gaps.every((gap) => Math.abs(gap) <= 4), `${gaps}`);
  await end();
});

test("the evidence of a passage opens and closes with a finger", async () => {
  const { page, open, end } = await visit("phone");
  await open(`#/package/${ID}/explainer`);
  const card = page.locator("#evidence");
  const notes = new Map([
    [findStatement(true), /The passage was checked in the full text/],
    [findStatement(false), /The passage was checked in the parts of the source that were read/],
  ]);
  for (const [id, text] of notes) {
    await page.locator(`.supported[data-claims="${id}"] + .note`).first().tap();
    assert.match(await card.innerText(), text);
    await page.locator(".close-card").tap();
    await card.waitFor({ state: "hidden" });
  }
  await end();
});

test("a phone has a menu", async () => {
  const { page, open, end } = await visit("phone");
  await open(`#/package/${ID}`);
  assert.ok(await page.locator("#menu").isVisible());
  assert.ok(!(await page.locator("#menu-content").isVisible()));
  await page.click("#menu");
  await page.locator("#menu-content").getByRole("link", { name: "Explainer" }).click();
  await page.waitForSelector(".prose h2");
  assert.ok(!(await page.locator("#menu-content").isVisible()), "a new page closes the menu");
  assert.match(await textOf(page, ".here"), /Explainer\s+The concentration index/);
  await end();
});

test("no page is wider than the screen of a phone, not even an open cheat sheet", async () => {
  for (const width of [390, 320]) {
    DEVICES.phone.viewport = { width, height: 800 };
    const visitor = await visit("phone");
    const { page, open, end } = visitor;
    // Chrome widens the view of a phone if the content does not fit, so only the real width counts
    const check = async (/** @type {string} */ place) => {
      const real = await page.evaluate(async () => {
        for (const box of document.querySelectorAll("#page details")) box.setAttribute("open", "");
        await document.fonts.ready;
        // Long formulas get a line of their own before the next picture is drawn
        for (let i = 0; i < 2; i++) await new Promise((drawn) => requestAnimationFrame(drawn));
        return document.documentElement.scrollWidth;
      });
      assert.ok(real <= width, `${place} is ${real} pixels wide on a screen of ${width}`);
    };
    await addProgress(visitor, { events: completed(packages) });

    const pages = ["", `#/package/${PLANNED.id}`, "#/sheets", "#/remarks", "#/settings", "#/about"];
    for (const { id, primers } of sections) {
      if (primers.some((/** @type {any} */ one) => isReleased(one.id))) pages.push(`#/sheet/${id}`);
    }
    for (const { id } of packages) {
      pages.push(`#/package/${id}`, ...PARTS.map((part) => `#/package/${id}/${part}`));
    }
    let entries = 0;
    for (const hash of pages) {
      await open(hash);
      await page.waitForTimeout(60);
      await check(hash);
      entries += await page.locator(".sheet-entry").count();
      if (!hash.endsWith("/quiz")) continue;
      for (const [index, step] of (await page.locator(".steps button").all()).entries()) {
        await step.click();
        await page.waitForSelector(`.question .number:has-text("Question ${index + 1} of")`);
        await check(`${hash}, question ${index + 1}`);
      }
    }
    assert.ok(entries >= 7, "the cheat sheets are open");
    await open("#/settings");
    await page.locator("#text-size").fill("160");
    const size = () => page.evaluate(() => document.documentElement.style.getPropertyValue("--text-size"));
    await until(async () => (await size()) === "1.6", "the text gets larger");
    // The first page comes last, because its address starts the page again
    const some = ["", "/quiz", "/evidence"].map((part) => `#/package/${ID}${part}`);
    for (const hash of ["#/about", "#/remarks", "#/sheets", ...some, ""]) {
      await open(hash);
      await check(`${hash} with large text`);
      assert.equal(await size(), "1.6");
      const [menu, ...cut] = await page.evaluate(() => {
        const edge = document.getElementById("menu")?.getBoundingClientRect().right;
        const buttons = [...document.querySelectorAll("#page button")];
        const wide = buttons.filter((one) => one.scrollWidth > one.clientWidth + 1);
        return [edge, ...wide.map((one) => one.textContent)];
      });
      assert.ok(Number(menu) > 0 && Number(menu) <= width, `the menu is complete on ${hash}`);
      assert.deepEqual(cut, [], `the words fit into their buttons on ${hash}`);
    }
    await end();
  }
});
