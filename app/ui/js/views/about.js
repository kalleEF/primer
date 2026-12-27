// @ts-check
/** What Primer is, what happens to the visitor's data, and the Impressum. Only the web app has these pages. */

import { address, app, PROJECT } from "../app.js";
import { fill, h } from "../dom.js";

/** Provider of the public web app. Whoever publishes a copy of it has to enter their own details. */
const PROVIDER = {
  lines: ["Dr. Karl Emmert-Fees", "Technische Universität München", "Am Olympiacampus 11", "80809 München"],
  email: "karl.emmert-fees@tum.de",
  note: "This website is not an official web presence of the Technical University of Munich (TUM).",
};

/** Name and address of the provider, which German law asks for. @param {HTMLElement} page */
export function impressumView(page) {
  const { lines, email, note } = PROVIDER;
  fill(
    page,
    h("h1", {}, "Impressum"),
    h("p.lead", {}, "Legal notice: the provider of this website"),
    h(
      "address.impressum",
      {},
      lines.map((line) => h("p", {}, line)),
      h("p.email", {}, "Email: ", h("a", { href: `mailto:${email}` }, email)),
    ),
    h("p.block-of-page", {}, note),
  );
}

/** @param {HTMLElement} page @param {string | undefined} section */
export function aboutView(page, section) {
  const link = (/** @type {string} */ href, /** @type {string} */ text) => h("a", { href }, text);
  /** @param {string} id @param {string} title @param {...HTMLElement} content */
  const block = (id, title, ...content) =>
    h("section.block-of-page.about", { id: `about-${id}` }, h("h2", {}, title), content);
  fill(
    page,
    h("h1", {}, "About Primer"),
    h(
      "p.lead",
      {},
      "Primer teaches one scientific concept at a time, in about an hour and a half, with a practice in R on another day.",
    ),
    block(
      "making",
      "How a primer is made",
      h(
        "p",
        {},
        "Claude, an AI model by Anthropic, writes each primer and checks every statement against its source. Three independent reviewers, which are AI agents as well, judge it for errors, method and teaching. A primer appears here once they have approved it. Mistakes are still possible, so each primer names its sources and what remains uncertain.",
      ),
    ),
    block(
      "differences",
      "Web app and program",
      h(
        "p",
        {},
        "The web app has the same primers, quizzes, cheat sheets and practices as the program for Windows. Two things differ:",
      ),
      h(
        "ul.bullets",
        {},
        h(
          "li",
          {},
          h("strong", {}, "The tutor works only in the program. "),
          "It answers questions about the page and marks answers in your own words. Here, you compare such an answer with the criteria yourself.",
        ),
        h(
          "li",
          {},
          h("strong", {}, "R runs inside the page. "),
          "Nothing has to be installed. It is slower than the R of your computer, and it forgets your own data file when the page is closed. Code and output need space, so a computer or a tablet suits the practice better than a phone.",
        ),
      ),
      h("p", {}, link(`${PROJECT}#install-the-program`, "How to get the program for Windows")),
    ),
    block(
      "data",
      "Your data",
      h(
        "p",
        {},
        "Your progress, answers, code and remarks are stored only in this browser. The page loads nothing from other addresses, sets no cookies and does not count its visitors.",
      ),
      h(
        "p",
        {},
        "The site lies on GitHub Pages. For security reasons, GitHub stores the internet address of every visitor. More about this is in its ",
        link(
          "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement",
          "privacy statement",
        ),
        ".",
      ),
      h("p", {}, "What is stored here gets lost in these cases:"),
      h(
        "ul.bullets",
        {},
        h("li", {}, "You delete the data of websites in your browser, or you use a private window."),
        h(
          "li",
          {},
          "Safari deletes the data of a website that you have not opened during seven days of using Safari. Primer on the home screen is not affected.",
        ),
      ),
      h(
        "p",
        {},
        "On an iPhone or iPad, Primer on the home screen has a store of its own, separate from Safari. Put it there before you begin, or take your progress along: the settings save it as a file and load it again.",
      ),
    ),
    block(
      "project",
      "The project",
      h(
        "p",
        {},
        `Primer is an open project by Karl Emmert-Fees. This is version ${app.start.version}. `,
        link(PROJECT, "Its page on GitHub"),
        " has the program, the primers, the code and all licences. If something is wrong, mark the passage and ",
        link(`${PROJECT}/issues`, "report it there"),
        ". The ",
        link(address("impressum"), "Impressum"),
        " has a postal address and an email address.",
      ),
      h("p", {}, PROVIDER.note),
    ),
  );
  if (section) document.getElementById(`about-${section}`)?.scrollIntoView({ block: "start" });
}
