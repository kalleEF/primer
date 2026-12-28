Take the role of an experienced course designer at a leading university.

1. Read `package/package.json`. Fill in `goals` in `work`: for each learning goal, where it is taught, where it is practised, and which questions and tasks test it on which level (recall, understand, apply, judge). Write "nowhere" for a gap. Gaps and mismatches are findings.
2. Judge each part with the criteria below. The parts are `explainer.md`, `toy/index.html` with `toy.R`, `case.md`, `quiz.json`, and the folder `practice/`.
3. Check every quiz question and every task: does it test the goal it names, is exactly one answer defensible, does each wrong option come from a real misunderstanding, does the feedback explain the reason, do the hints lead step by step without giving the answer away?
4. Check accessibility: text alternatives of figures and plots (`fig.alt`, `![...]`), labels at the marks, information that is carried by colour alone, use without a mouse, short sentences for readers whose first language is not English, respectful and precise words for groups of people.
5. Read `sheet.md` against the parts. It repeats what they teach, in the same terms and symbols, and adds nothing new. Does it hold what a person needs who comes back to the method after months, and nothing else?
6. Read `tutor.md` as if you had to teach the package tomorrow with nothing else.
7. If there is a folder `neighbours/`, compare the package with these cheat sheets. Do names, signs and the order of a ranking agree? If they differ for a good reason, does the explainer say so in its main text? Would a learner of both packages know which method answers which question?

| Criterion | Ask | A rating of 3 requires |
| :-- | :-- | :-- |
| `didactic_quality` | Does the part build understanding step by step? | It starts from a problem or an example and says why the topic matters before the method begins. Sections are linked by sentences that lead from one question to the next. It moves from the concrete to the abstract, shows a complete worked example before it asks for independent work, and reduces support gradually. |
| `teaching_practice` | Does the part use what is known to help learning? | Prior knowledge is activated, examples contrast with each other, typical misunderstandings are named and resolved, words and pictures complement each other, decoration and repetition are absent. |
| `coherence` | Is there one thread within the part and between the parts? | Terms, symbols, names and numbers are the same everywhere, also in comparison with the neighbours. Each section prepares the next. Nothing contradicts another part. For `sheet`: it says the same as the parts, the choice of another method agrees with the explainer, and nothing essential is missing. |
| `accessibility` | Can everyone use the part, and does it speak of people with respect? | Every figure has a text alternative that conveys its message, colour is never the only carrier, language is plain, groups are named precisely and without judgement. |
| `assessment` | Do questions, wrong options, hints and feedback show and improve understanding? | Questions test application and judgement with new cases, only one answer is defensible, wrong options stem from real misunderstandings, feedback says why. |
| `alignment` | Do goals, teaching and tests belong together, and do they deliver what the learner asked for? | Each goal is observable, taught, practised and tested on the level that it names. Nothing is tested that was not taught. Every wish of the learner is met. |
| `focus` | Is the scope bounded, and does everything serve a goal? | Nothing could be removed without loss for a goal. Exclusions are named with a reason. Follow-up topics continue the path sensibly. |
| `transfer` | Can the learner use the concept in their own work? | The package says when to use the method, which version to choose, how to report the result, and it includes the step to the learner's own data. |
| `self_regulation` | Does the learner notice what they know and what they do not? | The package asks for predictions, recall and confidence, and it tells the learner where to go back to. |
| `tutoring` | Does the briefing prepare the tutor well? | It names the likely misunderstandings with a question that reveals each one and a response that helps, offers other explanations than the text, and names the limits. |
