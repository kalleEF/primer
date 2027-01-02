# Toy example

The toy example lets the learner form a prediction, test it, and see why it was right or wrong. It has one small model, few controls, three to four experiments and two to three challenges.

## Design

1. **List the insights** that surprise people who meet the concept. Keep three or four, each tied to a learning goal.
2. **Find the smallest model** that shows all of them. Invented numbers, small enough to follow by hand, with results that come out even.
3. **Define each experiment** as a state before and a state after. One thing changes between them. A second distribution in grey (`other`) allows a comparison.
4. **Set two or three challenges** for free exploration, such as "Build a second table with the same index". The learner changes the figure until a condition is met, and the page says when it is reached.
5. **Write `compute`**, then the reference values, then the R script, then the figure, and the texts last.

**New numbers.** The explainer uses the start of the figure. Experiments that repeat its other numbers test memory, so give every experiment a case that no text has answered before. New numbers are not enough if the rule was just taught. Ask for what follows from it: after "the mean score stays the same", the question about the gap between two groups makes the learner think.

**The effect comes from the concept.** In a group of eight, one extreme value changes the mean and the spread so much that results appear which no survey would show. Enter the same values into the data of the practice. If the lesson does not hold there, choose another state, or let the explanation say what the small group causes.

**Reference values.** Take them from a third route: exact fractions, a published example, or an established package. Two versions written from the same idea can share the same error. `reference.json` covers the start, every state of the experiments and every example of the challenges.

## Page

`new_package.py` creates a working page. Replace the parts marked "Content" and the model, and delete the mark TODO. Keep the parts marked "Shell": they bring the look of the app, the order predict, try, explain, both themes, keyboard use, and the messages to the app.

| Part | Content |
| :-- | :-- |
| `toyModel` | `defaults` and `compute(state)`. States are flat objects of numbers and short texts. |
| `INTRODUCTION` | How to read the figure, in two short paragraphs |
| `EXPERIMENTS` | Title, situation, question, options, `correct`, button, `before`, `after`, explanation, and in `hide` the values that would give the answer away before the prediction. If the text describes a case that the figure does not show yet, `still` says what it shows until then, and `labels` in `before` names it. |
| `CHALLENGES` | Task, `solved(state, values)`, a hint for a learner who is stuck, an example that solves it, and a comment that names the idea |
| `inWords` | The settings that solved a challenge, in words, for its tick. `changes(state, words)` names only those that differ from the start, so that the note keeps what mattered |
| `ROWS` | Rows of the table of values |
| `buildControls`, `drawFigure` | Controls and figure. Controls stay locked until the prediction has been tested. |

Figures use the colour variables: `--mark` for the current state, `--other` for the comparison, `--ink-soft` for axes and labels. Label values at the marks and lines at their end, for the comparison as well, for example "3 → 1", and name both in the text for screen readers. Two lines that may lie on each other differ in more than colour. Give every control a visible name. A field for numbers shows its range in this name. If the learner enters a number outside the range, the field returns to its last value at once, also after Enter, and a message (`role="status"`) says so. The message names the field, and its group if several groups share the names. It stands below the button for the start values, because a message above it would push the button away under the pointer. A control calls `change`, which also renames the case of the experiment to "Your setting". A control that decides how something is counted, calculated or shown, such as a rule, a weight or a threshold, changes both states of a comparison and calls `changeBoth`. The exception is the experiment that compares exactly this choice. Everything that can be dragged also needs a field or a button for the keyboard. What the experiments rely on, such as cut-offs and names, stays in view at 600 pixels without scrolling. The page has to work at 320 pixels width. This is what a window of 1,280 pixels leaves at a magnification of 400 per cent.

**Dragging.** Learners also use a finger, and the browser scrolls the page with it. The rule against this has to stand on the drawing, because browsers ignore it on the shapes inside, and it applies only while the controls are open: `svg.classList.toggle("movable", !locked())` in `drawFigure`, with `.movable { touch-action: none; touch-action: pinch-zoom; }`. This function has been tried out with finger and mouse. `follow` receives the pointer and the place of the drawing:

```js
/* Follows one finger, or the left button of the mouse, until it is released. The shape under it is drawn anew
   with every movement, and the mouse can leave the page, so the drawing keeps hold of both. If a second finger
   joins to enlarge the page, the figure returns to the values from before. */
function drag(event, follow) {
  if (locked() || !event.isPrimary || event.button !== 0) return;
  event.preventDefault();
  const before = view;
  const svg = event.currentTarget.ownerSVGElement;
  const listeners = { pointermove: move, pointerup: stop, pointercancel: stop, pointerdown: join };
  function move(pointer) {
    if (pointer.pointerId === event.pointerId) follow(pointer, svg.getBoundingClientRect());
  }
  function stop(pointer) {
    if (pointer.pointerId !== event.pointerId) return;
    for (const [name, listener] of Object.entries(listeners)) removeEventListener(name, listener);
    svg.style.cursor = "";
    if (pointer.type !== "pointerup") view = before;
    refresh();
  }
  function join(pointer) {
    if (!pointer.isPrimary) stop({ type: "pointercancel", pointerId: event.pointerId });
  }
  for (const [name, listener] of Object.entries(listeners)) addEventListener(name, listener);
  svg.setPointerCapture(event.pointerId);
  svg.style.cursor = getComputedStyle(event.currentTarget).cursor;
  move(event);
}
```

A finger needs an area of about 44 pixels, as far as there is room between two handles. A phone held sideways is lower than most drawings, so limit the width of the drawing. The page then keeps a place beside it where a finger can scroll.

**Good questions.** The answer follows from the explainer, and one wrong option is tempting for a reason you can name. The situation describes what will change without revealing the result. All options have the same form, so that wording gives nothing away.

**Good challenges.** The statement contains every condition that `solved` tests. The comment is true in general and not only for the figure at that moment, because it closes the toy example and is remembered as a rule.

**Good explanations.** 40 to 80 words: what happened, why, what it means in practice. Numbers appear exactly as in the table. If the explanation names two of them, each gets its own reason: the mean stays because of the rule, the gap because nobody has changed places. The page has no evidence marks. A fact in its texts therefore also stands in the explainer, where the learner finds its source.

**Notes under the figure.** The learner can reach every setting, so a note has to be true in all of them, or it names its reason only where the reason holds. Test it with some hundred random settings, among them zero and the ends of each range.

**Visible changes.** Choose states in which the effect can be seen without reading a number. A crossing that departs by three points looks like no crossing.

## R script

`toy.R` runs from top to bottom with data.table. The learner reads it to improve their R, so each step has a comment that says what happens and why, in terms of the concept. Use the formula of the explainer. If another form is needed, the explainer and a comment say why both agree. Name columns after the concept. Prefer several simple steps to one clever expression, and avoid self-written functions. End with a `data.table` named `results` with the columns `case`, `quantity`, `value`. Where it helps, add a last step that shows the same calculation on individual data, as the learner would meet it in a survey. The rules for code in `r-practice.md` apply here as well.

## Check

`check_toy.py FOLDER --shots WORKFOLDER/results` compares both versions with the reference values, plays through experiments and challenges, and takes pictures in both themes. It prints the marked answer of each experiment next to the values before and after. Compare them, look at each picture, and ask:

- Is the marked answer true for the printed values?
- Is the change between before and after visible at a glance?
- Do labels overlap or leave the figure?
- Does the explanation match the figure and the table?
- Would the learner know what to do first?
- Does the figure work on a phone: a window of 390 pixels, with a finger in place of a mouse?
