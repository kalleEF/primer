// @ts-check
/** Page of a primer that nobody can open yet, because it is planned or in preparation. */

import { api } from "../api.js";
import { inBrowser } from "../app.js";
import { fill, h } from "../dom.js";
import { closedNote, ON_GITHUB, requestButton } from "../preparing.js";
import { placeBlock } from "../tree.js";

/** @import * as T from "../types.js" */

/** @param {HTMLElement} page @param {T.Place} place */
export async function plannedView(page, place) {
  const { area, section, primer } = place;
  const { packages } = await api.library();
  const waiting = packages.find((entry) => entry.id === primer.id);
  const request = () =>
    `Please create the Primer package "${primer.title}" (${primer.id}). It stands in the skill tree under "${area.title}", section "${section.title}". ${primer.why}`;
  fill(
    page,
    h("h1", {}, primer.title),
    h("p.lead", {}, waiting?.subtitle || primer.why),
    placeBlock(place),
    waiting
      ? h(
          "section.block-of-page",
          { id: "in-preparation" },
          h("h2", {}, "In preparation"),
          h(
            "p",
            {},
            "This primer opens once all important sources were read and three independent AI reviewers have approved it.",
          ),
          closedNote(waiting),
        )
      : h(
          "section.block-of-page",
          { id: "planned" },
          h("h2", {}, "Planned"),
          h(
            "p",
            {},
            inBrowser()
              ? `This primer has not been written yet. Would it help you? Say so on GitHub. ${ON_GITHUB}`
              : "This primer has not been written yet. Claude can prepare it when you send the request.",
          ),
          h("div.actions.after-list", {}, requestButton(`Wish: ${primer.title}`, request)),
        ),
  );
}
