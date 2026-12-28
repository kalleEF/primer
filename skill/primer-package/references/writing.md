# Explainer, real-world example, figures, cheat sheet and briefing

## How to explain

Each rule has a reason that helps to decide in cases the rule does not cover.

- **Start with a decision.** Open with a question from the learner's work that cannot be answered without the concept, ask for a guess, and answer it at the end with everything that was learned.
- **Then say why the topic matters.** The section `motivation` comes next, before any method. See "Motivation" below.
- **Concrete before abstract.** Start with a situation or a small set of numbers. The formula then names something the learner has already seen.
- **One running example.** Use the start of the toy example throughout. New numbers cost attention that the concept needs.
- **Show every step.** In a worked example, each line follows from the line above by one operation. State what is done and why.
- **Meaning with every symbol.** Explain a symbol in the sentence in which it first appears. Keep one name for one thing. If the literature uses several names, list them once in a table. Name a place in a figure by its meaning ("the top of the ranking"), because "the upper end" can be the opposite on the page.
- **Rules hold for a stated case.** Give a rule for single people and for groups if the learner will meet both. A rule of thumb needs its condition, and the direction for negative values.
- **Say what each number belongs to.** "It was 8 per cent" after a sentence on three points can be read in two ways. Name the unit and the comparison each time: "each further point went along with an 8 per cent higher risk". This holds for the two sides of a ratio and for the studies in a comparison, too.
- **Interpretation is part of the calculation.** Each result ends in a sentence that a colleague outside the field would understand, on its direction and on its size.
- **Name what each version solves.** If a method has versions, a table shows for each one what it corrects, what it leaves, and which values it can take. Show one justified choice in two sentences, as they would stand in a methods section.
- **Say when to use it.** Name the conditions under which the method fits, and the neighbouring method for the other cases.
- **Let the learner act.** Put a `check` block after each main idea, three to five in total, also in the last third, where the ideas are hardest. Its question needs the idea just explained.
- **Mistakes are teaching material.** A `pitfall` describes a situation, the consequence, and the way out.
- **Close the circle.** The last section answers the opening question and the goals in a few sentences.

## Motivation

The user missed this in the first seven primers: they began with a good example and went straight into the method. A reader wants to know first why people care about the question. So the explainer has a section with the identifier `motivation`, directly after the opening example and with a heading that names the purpose, such as "Why put inequality into one number?". Write 150 to 300 words of connected prose, the way a good teacher speaks before the first formula:

1. **The question of the field.** Pick up the opening example and say what kind of question it is, and for whom it matters. "In social epidemiology, we often want to know how health differs between social groups."
2. **A real case, with its source.** One fact from the world makes the question concrete: "In Germany, 20 per cent of people in the poorest income fifth rated their health as bad or very bad in 2024, compared with 4 per cent in the richest." Every real example is a statement in `claims.json` with an exact place, and the text marks it. Look for a case from Germany or Europe, and from the reader's kind of work.
3. **What one does at first, and where it falls short.** The obvious approach is usually a good one with a gap. Name both fairly.
4. **What this method adds.** One or two sentences on the idea, where it comes from, and who uses it today.
5. **What remains difficult, and what the reader can do afterwards.** This leads to the first section.

Read the section aloud: if it sounds like an abstract, it needs more connection between its sentences. Reviewers of the first seven motivations found these weaknesses, each in more than one of them:

- **Something is given away**: the answer to the opening question, or a result that this package or a neighbour wants the learner to find.
- **A promise that the method cannot keep.** Each question in this section has to be one that the method answers. A slope index cannot say whether a campaign reached the poorest or the middle, because both can leave it unchanged.
- **A size without a source.** "Most outcomes have two values" is a statement about frequency. Find a source, or write "many", or name an example.
- **A comparison without its partner.** "The score predicted better" needs the words "than each of its two parts alone".
- **The voice of the neighbour.** Primers that open with the same case, or close with the same words, such as "After this text, you can", read like a form. Look at the first two sections of the neighbours before you write.


**Link the sections in the same voice.** A section that begins abruptly leaves the reader to guess why it is there. Its first sentence picks up what the last one has left open. "The area has a shortcut" became "Nobody wants to measure areas in a figure, and most data come as a table. Fortunately, the area has a shortcut." One or two sentences are enough. They stand after the skip note, and a reader who has skipped the section before has to understand them: "In the first survey, the slope index is 32 points. Is this much?" works for everybody, and "Are 32 points much?" only for those who have just calculated them.

The other parts need less. The real-world example says who asked and why the answer mattered, and the practice names its question.

## Links between primers

Whenever a text names a method that has a released primer, it links to it at the first mention in this part: `[slope index of inequality](primer:slope-and-relative-index-of-inequality)`. With `#` and the identifier of a section, the link leads into the explainer: `(primer:slope-and-relative-index-of-inequality#trend)`. The words of the link say what the reader will find there. The motivation names the released primers on which this one builds and those that belong beside it. A primer that is only planned gets no link yet. `scripts/tree.py` reports a link that leads nowhere, and it lists methods that are mentioned without one.

## One level for everybody

Every package is written for the same reader: basic knowledge in the area, no memory of the topic. This holds for subjects that the user works with every day, too.

- **Take nothing for granted, except the released foundations.** A term beyond a first course in statistics or epidemiology is explained where it first appears, in the text or in the list of prerequisites. What a released foundation in the skill tree teaches is known, though perhaps weeks old: recall it in a sentence and link to it. Read the finished text once with this question only: which word would somebody have to look up?
- **Depth stays.** One level means that everything is explained. It does not mean that assumptions, choices and debates are left out. They come later in the text, after the basics.
- **Offer a way past.** Usually every section of the explainer starts with a skip note, except the first, which introduces the example, and the last. The format requires two. In the practice, the method in short and the section on data.table have one. The note names an ability that the reader can test in ten seconds, best with numbers: "Skip this section if you can give the ranks of three groups that hold 50, 30 and 20 per cent of the people." A note such as "if you know ranks" helps nobody, because knowing a word feels like knowing the thing. What follows a section with a note has to be understandable for somebody who has the ability and has skipped the section. So list first what the section introduces: terms, rules, numbers. The note asks for everything on this list that a later passage, a question or a task uses, and numbers that come up again are repeated there. Reviewers found the opposite in five of seven packages: a note asked for a calculation, and the section also taught when to use the method. A preference ("if you want equal weights only") is no ability. Only a section whose heading calls it optional may have the note "Skip this section if you want to go straight on. No later step needs it."
- **The prerequisites** name everything else that the package takes, such as variance, standard error, p value, logarithm or product term, in at most six entries. Related terms share one.
- **Names at first use, in every part.** Quiz, practice and cheat sheet are opened on their own. Each writes an abbreviation out where it first appears, also in the rows of a table, such as "HDL (a blood fat), mg/dL", says which end of a scale is which, and names the score or index that a question is about.
- **One place for a break.** The introduction of the practice and the open points name the same one, after about half of the time.
- **The learner note** in `package.json` has the form "Knows …, from a first course in …, and … from the primer on …. Does not know …, or has forgotten …."

## One course

`scripts/tree.py packages --place ID` prints what surrounds a primer: goals, examples and data of its neighbours, shared terms and conventions. `references/tree.md` says how to use this for the goals and the examples. In the texts, it means the following.

The explainer names the released neighbours where they matter, in its main text and not in a closed box: what both methods have in common, what each one answers, and how to translate if names, signs or the order of a ranking differ. Calculate both methods for one small example, so that the reader sees the relation in numbers. The cheat sheet of the section puts the primers side by side, so every difference in names will be noticed there.

Use the terms and symbols of `packages/terms.json`, in the texts, the figure, the questions and the R lines. A new term that others will need goes into this file, with its home.

Before a text sends the reader to a neighbouring method, run the lines of its cheat sheet with the data of this package. They show what the method accepts, for example only values from 0 to 1, and the text names this condition.

## Style

Complete sentences with one idea each, in connected prose. A text in which every sentence stands alone reads like notes: words such as "therefore", "however" and "for example" show how the ideas hang together, and a longer sentence between short ones gives them rhythm. Active verbs. British English. Say what is the case; a sentence that first rejects something nobody claimed can go. Commas, colons and full stops do the work of dashes. Headings name content, for example "Why the ceiling moves". Words such as "simply", "obviously" and "of course" discourage a learner who does not find it simple.

Speak of people as people: "people with low incomes" says more than "the poor". An amount in dollars is written `US\$5,000`, because a dollar sign alone starts a formula.

## Marking the evidence

A passage in square brackets with `{C3}` tells the learner that a source supports exactly this. In the R practice, a dot precedes the identifier: `{.C3}`. The app shows the source beside it and can highlight all such passages, so unsupported text becomes visible.

- **Mark** definitions, properties, published numbers, historical facts, recommendations and positions.
- **Leave unmarked** your own calculations with invented numbers, instructions, transitions, and the learner's own reasoning steps.
- Mark the shortest passage that carries the statement, usually a clause or a sentence.
- A general statement, such as "the score predicts death", rests on a review if there is one. Single studies then show the size in a known setting, each with its population.
- The passage may be simpler than the statement in `claims.json`, never stronger. If the source says "can", the text says "can". A condition in the statement also stands in the passage.
- A statement you calculated from published numbers has the basis `computed`. Its note states the calculation, and the text says that the package calculated it.

## Explainer

900 to 3,000 words. About 1,800 come close to the target of 60 minutes for the first session. The number is no reason to write tersely: if a text becomes too long, move a derivation or a special case into a `formal` block or into another primer, and keep the motivation, the links between sections and the explanations. Leave about 100 words free below the limit in the first version, because corrections need room. A structure that works for most methods: the question, the motivation, the idea in words, the definition, a worked example, reading the result, where it goes wrong, the versions and how to choose, when to use it, in short. Derivations go into `formal` blocks that open on request.

Say that a result from a sample needs a measure of its uncertainty, even if the package leaves its calculation out.

If a text sends the learner back to an earlier figure or question, the answer has to stand where they come back. If you shorten a text, read it once more for conditions that went with the cut words.

## Real-world example

450 to 1,300 words about one study or document:

1. **Question and data.** Who asked, about whom, measured how, and why the answer mattered to somebody.
2. **Published numbers.** A small table with the few values that carry the example. Name the table in the original.
3. **How to read them.** Work through one result step by step. Then let the learner calculate and judge the next ones: put the question into a `check` block before the text gives the answer, two to four times.
4. **What they support and what stays open.** Separate what the numbers show, what the authors conclude, and what would need other evidence. For a policy document, describe the recommendation or decision itself. A claim that a study caused a decision needs a source that says so. So does the claim that nobody knows its part: read the full guideline with its evidence tables, because press releases and summaries rarely name studies. If two volumes of a document disagree, name both or leave the point out.

Choose an example in which the concept changes the conclusion, and set it against a comparison that holds in every view. Before you rank countries or groups, look for published intervals. A difference that chance could explain cannot carry the example. Say how far rounding of the published values limits a calculation.

## Figures

The app shows images from `figures/` across the full width of the text on a white background, by day and by night. Draw an SVG with a width of 640 units, texts of at least 14 units, dark ink `#1b2c4f`, grey `#51607c` for axes, and blue `#2446c8` for what matters. Label lines and bars directly. The difference between two lines needs a second sign besides colour, such as a dash. The description between the square brackets states the message with its main numbers.

## Cheat sheet

`sheet.md` is the entry of this primer on the cheat sheet of its section. The learner opens it months later, in the middle of an analysis or a manuscript, and looks for one thing. Write for this moment: 120 to 450 words in ten fields, and on paper the entry fills one page.

- **Nothing new.** Each statement also stands in another part, where it was explained and checked. The sheet shortens it, and a condition that changes the reading stays.
- **Promise and lines agree.** The lines in R print every result that "You get" names. A comment that warns of one result also says whether another one on the page is better. "Trust neither if …" does this, while "Do not trust it if …" sent a reader back to a worse interval a few lines above.
- **Question, You need, You get** stand side by side with the other completed methods of the section. Word them so that a reader can choose between methods: what the method answers, one row per what, which scale the result has.
- **Another method** names the case in which this one is the wrong choice, and what to take then.
- **Formula** with every symbol, or with the steps if the method is a procedure. A small table suits versions that are often confused.
- **In R**: at most 24 lines that a colleague can paste, flat as in the practice. A function of your own is right for one purpose only: a calculation that has to be repeated for an interval, by a bootstrap or with replicate weights. The lines give everything that "In a paper" claims, the interval included. Do literally what each comment says, and look at the result: a comment that sends the reader into a wrong calculation is worse than none. The first line says what the lines expect. Plain names such as `dt`, `outcome` and `weight` stand for the columns, and the last line prints the result. The lines cover the usual case and leave the rest to the script for own data. Take results by name, such as `coef(model)[["rank"]]`, and give names to constants such as limits, because a position moves as soon as the reader adds or removes a variable. `stopifnot()` catches the case in which the lines would give a wrong number without a message, for example a name that is no column, groups without a stated order, or a group that has nobody in one of the age groups. If the lines need sampled areas, a comment says what to write for people who were drawn one by one.
- **Reading the result**: direction, size, and what has to hold before it may be called an effect. A published number keeps its condition here as well, such as "at the same age".
- **Typical mistakes**: the two to five that cost most, each with its consequence or the way out.
- **In a paper**: the sentences for a methods section, with the choices that a reader has to know. Take the study of the practice or of the real-world example, so that nothing is invented.
- **References**: the one to four sources that a manuscript would cite for the method.

`practice/sheet_test.R` proves the lines: the first section makes their objects from the data of the practice, the second compares the results with another calculation. Test what the lines are for, such as each version of an index, and the case that is easy to get wrong. Then run every variant that a comment, "You need" or the formula promises, for example a further variable in the model, no weights, or a table of groups. Use a table that also has gaps and columns of its own. If a variant needs more than its comment can say, the comment names the place that explains it.

## Tutor briefing

`tutor.md` prepares someone who has to teach the package tomorrow with nothing else. The tutor in the app receives it together with all texts and statements. Write what these do not contain:

- **Misunderstandings** that you met in the literature or that the reviewers had, each with a question that reveals it and an answer that helps.
- **Other explanations**: a different picture or example for each main idea. For a disputed point, the best arguments of each side.
- **Toy example**: what each state variable means, and tasks the tutor can set. Calculate every task yourself, because the figure will contradict a wrong instruction in front of the learner.
- **Real-world example**: what the learner calculates, where the reading is contested, what the numbers cannot show. An answer that the briefing calls good is a statement about the study, so open the article before you write it. General knowledge about a method, for example about imputed values, can be wrong for the way in which these authors used it.
- **Quiz**: for each question in own words, a typical incomplete answer and the question that leads on.
- **R practice**: typical errors in each task, and what the messages of R mean. For the script for own data, separate what stops it with a message from what it cannot notice, such as 999 for a missing answer or another unit.
- **Limits**: what the package leaves out, and which follow-up topic fits.

Every task of the practice, every experiment, every task under "Your turn" and every topic to which a text sends the learner has an entry. Read the briefing again after each change of another part: in the last rounds of the first seven packages, it was the file that corrections forgot most often. The reviewers check its facts like all others.
