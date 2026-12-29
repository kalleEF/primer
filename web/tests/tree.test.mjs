// The skill tree in a browser: its lines, what is locked and why, the next steps, the way back, and wishes.
import assert from "node:assert/strict";
import { after, test } from "node:test";
import {
  addProgress,
  completed,
  ID,
  packages,
  PLANNED,
  primers,
  quiz,
  SECTION,
  TITLE,
  withCopy,
} from "./library.mjs";
import { DEVICES, endBrowser, ENGINE, textOf, until, visit } from "./visit.mjs";

after(endBrowser);

/** The primer on which the one of the tests builds in a copy of the site. */
const FOUNDATION = packages.find((/** @type {any} */ entry) => entry.id !== ID);
const BEFORE = FOUNDATION.card.title;

/** A copy of the site in which one primer locks another one, and nothing else is locked. @param {(site: string) => Promise<void>} work */
const withLock = (work) =>
  withCopy(async (site, change) => {
    change("library.json", (text) => {
      const library = JSON.parse(text);
      for (const area of library.tree.areas) {
        for (const { primers } of area.sections) {
          for (const primer of primers) primer.builds_on = primer.id === ID ? [FOUNDATION.id] : [];
        }
      }
      return JSON.stringify(library);
    });
    await work(site);
  });

/** Name of a primer as the page shows it. @param {string} id */
const titleOf = (id) =>
  packages.find((/** @type {any} */ entry) => entry.id === id)?.card.title ??
  primers.find((primer) => primer.id === id).title;

/** @param {import("playwright").Page} page */
const addressOf = (page) => page.evaluate(() => location.hash);

/** Opens an address as a link does, without a new start of the page. @param {import("playwright").Page} page @param {string} hash */
const goTo = (page, hash) =>
  page.evaluate((target) => {
    location.hash = target;
  }, hash);

test("the lines lead from each primer to those that build on it", async () => {
  const inSection = new Set(SECTION.primers.map((/** @type {any} */ primer) => primer.id));
  const children = SECTION.primers.filter((/** @type {any} */ primer) =>
    primer.builds_on.some((/** @type {string} */ id) => inSection.has(id)),
  );
  for (const device of ["computer", "phone"]) {
    const { page, open, end } = await visit(device);
    await open(`#/tree/${SECTION.id}`);
    const section = page.locator(`#section-${SECTION.id}`);
    assert.equal(await section.locator("li").count(), SECTION.primers.length);
    const lines = section.locator(".lines path");
    await until(async () => (await lines.count()) === children.length, "each of them has its line");
    // A line begins at the card of its foundation and ends at the one that builds on it
    const ends = () =>
      section.evaluate((root) =>
        [...root.querySelectorAll("li[data-parent]")].map((entry, index) => {
          const box = root.querySelector(".branches")?.getBoundingClientRect();
          const parent = root.querySelector(`[data-primer="${entry.getAttribute("data-parent")}"]`);
          const [from, to] = [parent, entry].map((one) => one?.firstElementChild?.getBoundingClientRect());
          const path = /** @type {SVGPathElement} */ (root.querySelectorAll(".lines path")[index]);
          if (!box || !from || !to) return "a card is missing";
          const [start, end] = [path.getPointAtLength(0), path.getPointAtLength(path.getTotalLength())];
          const starts =
            Math.abs(start.x + box.left - from.right) < 2 || Math.abs(start.y + box.top - from.bottom) < 2;
          const stops =
            Math.abs(end.x + box.left - to.left) < 2 &&
            Math.abs(end.y + box.top - (to.top + to.bottom) / 2) < 2;
          return starts && stops ? "right" : JSON.stringify({ start, end, from, to, box });
        }),
      );
    assert.deepEqual([...new Set(await ends())], ["right"], device);
    if (device === "computer") {
      // In a narrower window, the cards move and the lines with them
      await page.setViewportSize({ width: 820, height: 800 });
      await until(async () => (await ends()).every((entry) => entry === "right"), "the lines follow");
    }
    await end();
  }
});

test("every card names all foundations of its primer, also if it is only planned", async () => {
  const { page, open, end } = await visit("computer", { settings: null });
  await open();
  /** @type {Record<string, string>} */
  const cards = await page.evaluate(() =>
    Object.fromEntries(
      [...document.querySelectorAll("[data-primer]")].map((card) => [
        card.getAttribute("data-primer"),
        card.textContent,
      ]),
    ),
  );
  for (const { id, builds_on } of primers) {
    const missing = builds_on
      .map(titleOf)
      .filter((/** @type {string} */ title) => !cards[id].includes(title));
    assert.deepEqual(missing, [], `foundations of ${id}`);
  }
  await end();
});

test("an overview is named as such, and a card says what helps without a lock", async () => {
  await withCopy(async (site, change) => {
    change("library.json", (text) => {
      const library = JSON.parse(text);
      for (const { sections } of library.tree.areas) {
        for (const { primers } of sections) {
          primers.forEach((/** @type {any} */ primer) => {
            primer.builds_on = [];
            primer.after = primer.id === ID ? [FOUNDATION.id] : [];
            primer.overview = primer.id === ID;
          });
        }
      }
      return JSON.stringify(library);
    });
    const { page, open, end } = await visit("phone", { site });
    await open();
    const card = page.locator(`[data-primer="${ID}"]`);
    assert.equal(await card.locator(".kind").textContent(), "Overview");
    assert.match((await card.textContent()) ?? "", new RegExp(`Ready.*Best after: ${BEFORE}`));
    assert.equal(await page.locator(".kind").count(), 1);
    await open(`#/package/${ID}`);
    assert.match(await textOf(page, ".surroundings"), new RegExp(`Best after\\s+${BEFORE}, ready`));
    assert.equal(await page.locator("#locked").count(), 0);
    await end();
  });
});

test("a primer opens when its foundation is completed, or by a setting", async () => {
  await withLock(async (site) => {
    const visitor = await visit("computer", { site, settings: null });
    const { page, open, end } = visitor;
    await open();
    assert.match(await textOf(page, `[data-primer="${ID}"]`), new RegExp(`Opens after ${BEFORE}`));
    await open(`#/package/${FOUNDATION.id}`);
    assert.match(
      await textOf(page, ".surroundings"),
      new RegExp(`${TITLE}, opens after this one`),
      "the foundation says what waits for it",
    );

    await open("#/settings");
    await page.check("#open-all");
    await open(`#/package/${ID}`);
    await page.waitForSelector("#chooser");
    await open("#/settings");
    await page.uncheck("#open-all");
    await open(`#/package/${ID}`);
    await page.waitForSelector("#locked");
    await page.locator("#locked h3 a").click();
    await page.waitForSelector(`h1:has-text("${BEFORE}")`);

    await addProgress(visitor, { events: completed([FOUNDATION]) });
    await open(`#/package/${FOUNDATION.id}`);
    assert.match(
      await textOf(page, "#cheat-sheet"),
      new RegExp(`In the skill tree, it leads to ${TITLE}\\.`),
    );
    await open();
    assert.match(await textOf(page, "#next-steps li"), new RegExp(TITLE), "it is the next step");
    await page.locator(`[data-primer="${ID}"] a`).click();
    await page.waitForSelector("#chooser");
    await end();
  });
});

test("a locked primer says at once what opens it, and leads to nothing that is closed", async () => {
  await withLock(async (site) => {
    for (const device of ["computer", "phone"]) {
      const { page, open, reload, end } = await visit(device, { site, settings: null });
      const own = page.locator(`#page a[href^="#/package/${ID}/"]:not([href$="/evidence"])`);
      await open(`#/package/${ID}/quiz`);
      assert.equal(await textOf(page, "#locked h2"), `The quiz opens after ${BEFORE}`);
      assert.equal(await addressOf(page), `#/package/${ID}`);
      assert.equal(await page.evaluate(() => document.activeElement?.id), "lock-title");
      const box = await page.locator("#locked h2").boundingBox();
      assert.ok(box && box.y + box.height < 420, "the reason stands at the top");
      assert.equal(await page.locator("#chooser").count(), 0);
      assert.equal(await own.count(), 0, "no link leads to a page that is closed");
      assert.match(await textOf(page, "#cheat-sheet .conditions li"), new RegExp(`^First: ${BEFORE}$`));
      if (device === "phone") await page.click("#menu");
      assert.equal(await page.locator('#contents .later [aria-label="opens later"]').count(), 5);

      await reload();
      assert.equal(await textOf(page, "#locked h2"), `Opens after ${BEFORE}`);
      await open(`#/sheet/${SECTION.id}`);
      const entry = page.locator("li.closed", { has: page.locator("h3", { hasText: TITLE }) });
      assert.match(await entry.innerText(), new RegExp(`First: ${BEFORE}`));
      assert.equal(await own.count(), 0, "the cheat sheet has no such link either");
      await end();
    }
  });
});

test("whoever has begun a primer can always go on", async () => {
  await withLock(async (site) => {
    const reader = await visit("computer", { site });
    await reader.open(`#/package/${ID}/explainer`);
    await reader.open("#/settings");
    await reader.page.uncheck("#open-all");
    await reader.open(`#/package/${ID}`);
    await reader.page.waitForSelector("#chooser");
    await reader.end();

    // Before version 1.5, code in a practice left no other trace
    const writer = await visit("computer", { site, settings: null });
    const change = { text: "x <- 1", original: "x <- 2" };
    await addProgress(writer, { practices: { [ID]: { code: { load: change } } } });
    await writer.open();
    assert.match(await textOf(writer.page, `[data-primer="${ID}"]`), /Started/);
    await writer.open(`#/package/${ID}/practice`);
    await writer.page.waitForSelector("#r-state");
    await writer.end();
  });
});

test("a finished plan is not the end while another primer waits", async () => {
  await withLock(async (site) => {
    const visitor = await visit("computer", { site, settings: null });
    const { page, open, end } = visitor;
    const step = () => textOf(page, `#next-steps [data-package="${FOUNDATION.id}"]`);
    const ways = async () => {
      await page.waitForSelector("#way-on");
      return page.locator("#way-on .button").allInnerTexts();
    };
    await open(`#/package/${FOUNDATION.id}`);
    assert.match(await textOf(page, "#about-plan"), /Every part stays open/);
    await page.getByRole("radio", { name: "Only the quiz" }).click();
    assert.match(
      await textOf(page, "#about-plan"),
      /Without the R practice, this does not complete the primer or open those that wait for it/,
    );

    const about = { package: FOUNDATION.id, version: FOUNDATION.card.version };
    const plan = { ...about, at: "2026-12-19T10:00:00Z", event: "plan_chosen", parts: ["quiz"] };
    await addProgress(visitor, { events: [plan, quiz(FOUNDATION, 5)] });
    await open();
    assert.match(await step(), /you still need 75 per cent in the quiz and the R practice\./);
    await open(`#/package/${FOUNDATION.id}`);
    assert.deepEqual(await ways(), ["Take the quiz again", "Refresh this concept", "Change the plan"]);

    await addProgress(visitor, { events: [quiz(FOUNDATION, 9, "2026-12-21T10:00:00Z")] });
    await open();
    assert.match(await step(), new RegExp(`you still need the R practice\\. ${TITLE} waits for it`));
    await page.getByRole("button", { name: `Continue: ${BEFORE}` }).click();
    assert.deepEqual(await ways(), ["Go to the R practice", "Refresh this concept", "Change the plan"]);
    await end();
  });
});

test("the way back to the tree leads to the same place", async () => {
  for (const device of ["computer", "phone"]) {
    const { page, open, end } = await visit(device, { settings: null });
    await open();
    // The introduction above the tree disappears once the learner has begun, and an opened area stays open
    const area = page.locator("details.area:not([open])").first();
    const name = await area.getAttribute("id");
    await area.locator("summary").click();
    const card = page.locator(".primer-card.open").last();
    const link = await card.getAttribute("href");
    const place = () =>
      page
        .locator(`.primer-card[href="${link}"]`)
        .evaluate((element) => Math.round(element.getBoundingClientRect().top));
    await card.evaluate((element) => {
      const desk = document.getElementById("desk");
      const { top } = element.getBoundingClientRect();
      (desk && desk.scrollHeight > desk.clientHeight ? desk : window).scrollBy(0, top - 400);
    });
    const before = await place();
    assert.ok(Math.abs(before - 400) < 5, "the card is on screen");
    await card.focus();
    // The focus counts as one of the keyboard as soon as a key has moved it. Safari can pass over links.
    await page.keyboard.press("Shift+Tab");
    await page.keyboard.press("Tab");
    const byKey = await card.evaluate((element) => element.matches(":focus-visible"));
    assert.ok(byKey || ENGINE !== "chromium");
    if (byKey) await page.keyboard.press("Enter");
    else await card.evaluate((element) => /** @type {HTMLElement} */ (element).click());
    await page.click("#start-plan");
    await page.waitForSelector(".prose h2");
    await page.goBack();
    await page.waitForSelector("#way-on, #chooser");
    await page.goBack();
    await page.waitForSelector("#tree");
    await until(async () => Math.abs((await place()) - before) < 5, `the card is at ${before} again`);
    assert.equal(await page.locator("#introduction").count(), 0);
    assert.ok(await page.locator(`#${name}`).evaluate((one) => one.hasAttribute("open")), "it is still open");
    // The same primer also stands among the next steps now
    assert.ok((await page.locator(`#page a[href="${link}"]`).count()) > 1);
    const focused = await page.evaluate(() =>
      document.activeElement?.closest("[data-primer]")?.getAttribute("data-primer"),
    );
    if (byKey) assert.equal(focused, link?.split("/").pop(), "the keyboard goes on from the card");

    // A section that does not exist leaves the page at its top
    await goTo(page, "#/tree/no-section");
    await until(
      () => page.evaluate(() => scrollY + (document.getElementById("desk")?.scrollTop ?? 0) === 0),
      "the top",
    );

    // A link to a section leads the keyboard there as well
    await goTo(page, `#/tree/${SECTION.id}`);
    await until(
      () => page.evaluate((id) => document.activeElement?.id === `title-${id}`, SECTION.id),
      "the heading of the section has the focus",
    );
    await end();
  }
});

test("a planned primer has a page, and a wish goes to the project", async () => {
  const { page, context, faults, open, close } = await visit("phone");
  await context.route("https://github.com/**", (route) => route.fulfill({ body: "GitHub" }));
  const sent = async (/** @type {() => Promise<void>} */ click) => {
    const [opened] = await Promise.all([context.waitForEvent("page"), click()]);
    await opened.waitForURL("https://github.com/**");
    const { pathname, searchParams } = new URL(opened.url());
    assert.equal(pathname, "/kalleEF/primer/issues/new");
    await opened.close();
    return `${searchParams.get("title")}: ${searchParams.get("body")}`;
  };
  const published = /publishes it under your name/;
  await open(`#/package/${PLANNED.id}`);
  assert.equal(await textOf(page, "h1"), PLANNED.title);
  assert.match(await textOf(page, "#planned"), /has not been written yet/);
  assert.match(await textOf(page, "#planned"), published);
  assert.match(await sent(() => page.click("#planned a")), new RegExp(`^Wish: ${PLANNED.title}: `));

  // Earlier versions had a page for the roadmap
  await open("#/roadmap");
  assert.equal(await textOf(page, "h1"), "Skill tree");
  assert.match(await textOf(page, "#wishes"), published);
  await page.click("#wishes .wish a");
  await page.waitForSelector('#wishes .problem:has-text("Write down first what you want to learn.")');
  assert.equal(context.pages().length, 1, "without a text, nothing is sent");
  await page.fill("#wish", "Why do trends & levels differ?");
  assert.equal(await page.locator("#wishes .problem").count(), 0);
  await goTo(page, `#/package/${PLANNED.id}`);
  await page.waitForSelector("#planned");
  await page.goBack();
  await page.waitForSelector("#wish");
  assert.equal(await page.inputValue("#wish"), "Why do trends & levels differ?", "the text is still there");
  assert.match(
    await sent(() => page.click("#wishes .wish a")),
    /skill tree: [^]*Why do trends & levels differ\?/,
  );
  assert.equal(faults.filter((fault) => !fault.includes("github.com")).length, 0);
  await close();
});

test("with large text, the name of an area and its progress stand apart", async () => {
  const { page, open, end } = await visit();
  await open("#/settings");
  await page.locator("#text-size").fill("160");
  const size = () => page.evaluate(() => document.documentElement.style.getPropertyValue("--text-size"));
  await until(async () => (await size()) === "1.6", "the text gets larger");
  await goTo(page, "#/tree");
  await page.waitForSelector("#tree");
  for (let width = 700; width <= 1240; width += 60) {
    await page.setViewportSize({ width, height: 800 });
    const overlaps = await page.evaluate(() =>
      [...document.querySelectorAll(".area > summary")].flatMap((summary) => {
        const text = document.createRange();
        const [name, progress] = [...summary.children].map((child) => {
          text.selectNodeContents(child);
          return text.getBoundingClientRect();
        });
        const apart = name.right <= progress.left || name.bottom <= progress.top + 1;
        return apart ? [] : [summary.textContent];
      }),
    );
    assert.deepEqual(overlaps, [], `in a window of ${width} pixels`);
  }
  await end();
});

test("on the smallest screen with the largest text, nearly every word fits onto its card", async () => {
  DEVICES.phone.viewport = { width: 320, height: 700 };
  const { page, open, end } = await visit("phone", { settings: { open_all: true, text_size: 160 } });
  await open();
  const cut = await page.evaluate(() => {
    for (const area of document.querySelectorAll("details.area")) area.setAttribute("open", "");
    return [...document.querySelectorAll(".primer-card strong")].flatMap((title) => {
      const { style } = /** @type {HTMLElement} */ (title);
      style.overflowWrap = "normal";
      return title.scrollWidth > title.clientWidth + 1 ? [title.textContent] : [];
    });
  });
  assert.ok(cut.length <= 4, cut.join(", "));
  await end();
});

test("a gap in the file of the tree costs no more than its entry", async () => {
  await withCopy(async (site, change) => {
    change("library.json", (text) => {
      const library = JSON.parse(text);
      const [area] = library.tree.areas;
      delete area.description;
      for (const primer of area.sections[0].primers) delete primer.why;
      area.sections[0].primers.push({ title: "A primer without its identifier" });
      library.tree.areas.push({ title: "An area without its identifier", sections: [] });
      return JSON.stringify(library);
    });
    const { page, open, end } = await visit("computer", { site, settings: null });
    await open();
    assert.equal(await page.locator("[data-primer]").count(), primers.length);
    await end();
  });
});
