import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
D = "/home/claude/work/v16/draft/occupational-status-and-prestige"
edit(D + "/explainer.md", [("where 11 per cent of the people have farmed.", "where 9 per cent of the people between 25 and 64 work on a farm or did so in their last job.")])
edit("/home/claude/work/v16/p/osp/toy.html", [
 (".dot.earlier { fill: var(--accent, #b4540a); opacity: 0.3; }", ".dot.earlier { fill: var(--accent, #b4540a); opacity: 0.3; }\n.dot.before { fill: var(--ink-soft); opacity: 0.35; }"),
 ("      <span><svg viewBox=\"0 0 16 9\" aria-hidden=\"true\"><path class=\"same\" d=\"M0 8L16 1\"/></svg>equal on both scales</span>\n",
  "      <span><svg viewBox=\"0 0 16 9\" aria-hidden=\"true\"><path class=\"same\" d=\"M0 8L16 1\"/></svg>equal on both scales</span>\n      <span><svg viewBox=\"0 0 16 9\" aria-hidden=\"true\"><circle class=\"dot before\" cx=\"8\" cy=\"4.5\" r=\"4\"/></svg>place before a change</span>\n"),
 ("      <span><svg viewBox=\"0 0 16 9\" aria-hidden=\"true\"><path class=\"fit\" d=\"M0 1L16 8\"/></svg>straight line through the dots</span>\n",
  "      <span><svg viewBox=\"0 0 16 9\" aria-hidden=\"true\"><path class=\"fit\" d=\"M0 1L16 8\"/></svg>straight line through the dots</span>\n      <span><svg viewBox=\"0 0 16 9\" aria-hidden=\"true\"><path class=\"fit before\" d=\"M0 1L16 8\"/></svg>line before a change</span>\n"),
 ("""    title: "Where do the farmers go?",
    text: "By prestige, the farmers (44 points) stand beside the clerks (42) and far above the cleaners (20). Now a status score is made. Farmers have 10 years of schooling and 1,600 euros a month on average, clerks 13 years and 2,600 euros, cleaners 9 years and 1,500 euros.",
    question: "Where do the farmers stand on the status score, which runs from 0 to 100?",
    options: ["Beside the clerks, as before", "Halfway between clerks and cleaners", "Beside the cleaners, almost at the bottom"],
    correct: 2,
    button: "Make the status score",
    hide: ["farmer", "linkStatus"],
    before: { now: { ...START }, labels: ["Prestige"] },
    after: { now: { ...START, scale: 1 }, other: { ...START }, labels: ["Status score", "Prestige"] },
    explanation: [
      "They get 6 points, the cleaners 0 and the clerks 30. For schooling, farmers stand at 10 per cent of the way from the lowest to the highest occupation, for pay at 2 per cent.",
      "Nothing has happened to the farmers. Prestige asks how others see their work, the status score what schooling and pay they have.",
    ],""",
  """    title: "Another recipe",
    text: "The status score is made half from schooling and half from pay. Doctors have 19 years of schooling and 7,000 euros a month on average, developers 15 years and 5,000 euros, nurses 16 years and 2,900 euros, clerks 13 years and 2,600 euros. Now schooling is taken out, and only pay counts.",
    question: "Which of these occupations loses the most points on the status score?",
    options: ["The doctor", "The developer", "The nurse", "The clerk"],
    correct: 2,
    button: "Let only pay count",
    before: { now: { ...START, scale: 1 }, labels: ["Half and half"] },
    after: { now: { ...START, scale: 1, weight: 0 }, other: { ...START, scale: 1 }, labels: ["Pay alone", "Half and half"] },
    explanation: [
      "Nurses fall from 48 to 25 points. On the way from the lowest to the highest occupation, they stand at 70 per cent for schooling and at 25 per cent for pay. Clerks lose 10 points, developers gain 2, and doctors stay at 100, because they are first in both.",
      "Nurses do the same work as before. A status score carries the choice of its ingredients with it, so a report names the scale and its source. Prestige has not moved, because nobody was asked again.",
    ],"""),
 ("poor health falls by 5.1 points in place of 7.4. Per standard deviation of prestige, it falls by 6.0 in place of 6.1.", "poor health falls by 5.1 points in place of 7.3. Per standard deviation of prestige, it falls by 5.9 in place of 6.1."),
 ("The link with the status score (−7.4) is stronger", "The link with the status score (−7.3) is stronger"),
 ("Without the farmers, poor health falls by 6.4 points per standard deviation of prestige and by 6.5 points per standard deviation of the status score. One occupation out of eight made nearly the whole difference.",
  "Without the farmers, poor health falls by 6.4 points per standard deviation on both scales. One occupation out of eight had made nearly the whole difference."),
 ("  names.forEach((name, k) => {\n    if (noStatus) {", "  // Faint dots show the places before a change of the recipe\n  const old = view.other ? toyModel.scores(view.other) : null;\n  names.forEach((name, k) => {\n    if (!noStatus && old && Math.abs(old[k] - status[k]) > 0.5) map.dot(prestige[k], old[k], \"dot before\", 5);\n    if (noStatus) {"),
 ("    const old = toyModel.compute(view.other);\n    link.line([[0, old.level], [100, old.level + 100 * old.slope]], \"fit before\");", "    const earlier = toyModel.compute(view.other);\n    link.line([[0, earlier.level], [100, earlier.level + 100 * earlier.slope]], \"fit before\");"),
])
