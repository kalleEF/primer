# The skill tree: how it grows and stays one course

The tree turns single primers into a course. Areas hold sections, sections hold primers, and lines lead from each primer to those that build on it. It is the first page of the app, and it decides which primers are open: a primer opens when its foundations are completed. A line too many keeps somebody out for hours, and a missing one sends them into a text that they cannot follow.

The user feeds the tree with wishes. Each wish is small, and nobody sees the damage of a careless one: the same idea explained twice, two symbols for one thing, a method that everybody mentions and nobody teaches. So every change follows the steps below.

Two files in `packages/` hold the tree. `tree.json` has areas, sections, primers and foundations. `terms.json` has the words, symbols and conventions that all primers share. `package-format.md` defines their fields in the last two sections.

```text
python tree.py packages               checks both files and all links, prints the tree with suggestions
python tree.py packages --place ID    what surrounds one primer: goals, examples, data, terms, conventions
```

## Three levels

| Level | What holds it together | Usual size | Example |
| :-- | :-- | :-- | :-- |
| Area | A field with its own way of asking | 2 to 8 sections | Social epidemiology |
| Section | One question, which its primers answer together. They share a cheat sheet. | 3 to 8 primers | How large is an inequality in health, and has it grown? |
| Primer | One idea that somebody can use afterwards | 3 to 5 goals | Absolute and relative inequality |

- **One idea for each primer.** Its goals fit into one sentence that begins with "After this, I can". Two ideas that can be understood apart are two primers. An idea that needs less than a page is a passage or a term in another primer.
- **Simple topics are primers like all others**, with the same parts and the same care. They are the lower steps of the tree. Absolute and relative inequality comes before the slope index, because the index only makes sense to somebody who knows why a gap can shrink in points and grow as a ratio.
- **One home for each idea.** One primer explains it in full and may build its toy example on it. The others recall it in a sentence or two and link to it. If two primers need the same long explanation, one becomes the foundation of the other, or the shared part becomes a primer below both. Before you write several primers of an area, list the ideas that stand in the goals of more than one of them, and name the home of each.
- **A primer stands where its question is asked**, and only there. Lines cross sections and areas: difference in differences belongs to natural experiments, and an economic evaluation can build on it.

## Overview primers

A section can be a field of its own, such as life-course epidemiology or the measures of social position. It can then begin with an overview, marked with `overview`. The overview has the same five parts as every primer and about the same length, and it differs in three points:

- **It asks one question that no other primer of the section asks**, usually which of them to take: "Which life-course question can my data answer?" A list of the other primers is a table of contents and no overview.
- **It says which concept answers which question**, with a link to each primer, and explains none of them in full.
- **It comes first and locks nothing.** Whoever knows the field can begin with any other primer.

A section has at most one, and most sections need none, because their first primer opens the subject.

## Foundations

`builds_on` names a primer if the new one uses its idea all the way through, so that somebody who has never met it would have to learn two things at once. Test this with the first half of the explainer: which idea would you have to explain before the new one can begin? A primer that is similar, older or useful as well is a neighbour, and the texts mention it.

- **A primer that helps locks nothing.** An index of education, income and occupation is easier to judge for somebody who knows the three, and it can be understood without them. Such primers stand in `after`, and the card says "Best after".
- **Direct foundations only.** If C builds on B, and B on A, then C names B.
- **One or two are usual.** Each foundation means about two and a half hours before the next door opens. With three or more, the new primer is probably too large, or a reminder in the text would do.
- **The way down ends at basic knowledge**, which is a first course in statistics and epidemiology: share and mean, risk, rate and prevalence, standard deviation, standard error and 95 per cent interval, linear and logistic regression with several variables, odds ratio, confounding, a short script in R. The prerequisites of a package recall what it takes from there. The user can wish for a primer on these subjects as well. It then stands at the bottom of its section, and only those primers get a line to it whose idea grows out of it.

## A wish

A wish is a question, a method, an article or a whole field. It comes in the conversation or from the app, where it begins with "I have a wish for the skill tree of Primer". Handle several wishes together, because they often share foundations.

1. **Read the tree and the terms.** Run `tree.py packages`, and read `terms.json`.
2. **Say in one sentence what the user wants to be able to do.** For an article, list the methods on which its results rest. Ask only if the answer would lead to another place.
3. **Look for its home.** Search with the words of other fields too, because one idea has many names: titles, `also`, terms, and the goals of the primers nearby. There are four cases:
   - A released primer teaches it. Name the primer and the section, and offer to explain it as a tutor. Nothing new is needed.
   - It is planned. Check its size and its foundations with steps 4 and 6.
   - It is a passage or a term of another primer. Say where it stands. If this is not enough, extend that primer or make the idea a primer of its own.
   - It is new.
4. **Cut it to size** with the table above. "Psychometrics" is a section: reliability, validity, factor analysis. "What is a quintile?" is a sentence. A planned primer can turn out to be too large as well, and then the proposal splits it.
5. **Find its place.** It belongs to the section whose question it answers. A new section needs a question that no other section asks, and three primers that you can name. A new area needs two such sections.
6. **Go down.** List every term and every step that the new primer takes for granted beyond basic knowledge. Each one needs a home: a primer that becomes a foundation, a passage to which the text links, or an explanation in the text itself. If the explanation would take more than a page, it becomes a primer below, and you go down from there in the same way.
7. **Look up and sideways.** Which existing primers should build on the new one? Which ones explain already what it will teach? A new foundation below a released primer closes that primer for everybody who has not started it, from the day on which the foundation is released. The proposal has to say so.
8. **Propose, and let the user decide.** Show the section as a small tree in the conversation: the new primers marked, one sentence on what each is for, the foundations that are missing, the lines that change, the order of preparation, and what you have left out. Name a line that you have considered and rejected if the user could miss it. One screen of text beside the tree is enough. Ask about place, size and order, with your recommendation, and write nothing into the files before.
9. **Write it down.** Change `tree.json`. Put the new primers into `next`, together with planned foundations that they need, foundations first. The wish comes before older entries unless the user wants another order. Into `terms.json` go the names that several primers will have to agree on, above all those with two meanings, such as "incidence". The other terms of a primer follow when it is written. Run `tree.py packages`, solve all problems, and look at each suggestion. Commit and push. The app shows planned primers in grey.
10. **Prepare one primer after the other**, from the bottom up. Each one passes all stages and is released before the next one starts, because the upper one rests on the finished text of the lower one. If the user wants an upper one first, its text explains what it needs itself.

**An example,** from an earlier state of the tree. The user writes: "I want to understand propensity scores." The tree has no primer with this name. It has "Inverse probability weighting and marginal structural models", which is planned and builds on causal diagrams. The propensity score is the probability of being exposed, given the confounders. Weighting uses it, and so do matching and doubly robust estimation, so it is an idea of its own with a place below them. It uses a logistic regression, which is basic knowledge, and it rests on the choice of confounders, which causal diagrams teach. The proposal:

```text
Causal inference, section "Adjusting for measured confounders"
What would the outcome be if everybody had been exposed, or nobody?

  Causal diagrams and the choice of confounders     planned, comes first
  └ Propensity scores                               new: compare people who were equally likely to be exposed
    └ Inverse probability weighting                 planned, now builds on the new one
      └ Doubly robust estimation                    planned, as before

Left out: matching. It would be a further primer above propensity scores. Shall I add it?
```

Inverse probability weighting then names propensity scores alone, because causal diagrams come along with them.

## Before you write a primer

`tree.py packages --place ID` prints everything that the new primer has to agree with. Use it at four points:

- **Goals.** Compare them with those of all neighbours. A goal belongs to one primer.
- **Examples.** Another opening example, another real-world case and other data than the neighbours, so that the learner sees the idea in a new place. One exception helps: the numbers of a foundation's toy example, if they show what the new method adds.
- **Knowledge.** What a released foundation teaches may be used after a reminder of one sentence with a link. While a foundation is only planned, the text explains what it needs itself.
- **Language.** Terms, symbols, signs and conventions as listed. If something has to differ, the text says why and shows how to translate, and `terms.json` records both.

## Shared terms

- A term enters `terms.json` when a second primer uses it, when it is easily confused, or when it is the name of a method with a primer of its own. The last kind has a practical use: `tree.py` finds places that name the method without a link to its primer. An everyday word such as "risk" gets no home, because the script would ask for a link in every text.
- **Two things never share a word.** Several fields use the same word for different things. Calibration checks a prediction model, and it also fits a simulation model to data. Net benefit judges a prediction model, and in economics it is health gain in money minus costs. Each gets a name that says which one is meant.
- **A change of a term reaches every primer that uses it**, so decide early and change rarely.

## After a release

1. **Tree and terms.** `next` no longer names the primer, its title is the same in the tree and in the package, and `terms.json` has the terms of which it is the home. Run `tree.py packages`.
2. **Neighbours.** The suggestions name the primers that mention the new one without a link. Look also for passages that explain at length what it now teaches. Note these changes for the next version of each neighbour. They are no reason for a review of their own, because the app shows the lines of the tree beside every primer.
3. **The section as a whole.** Reviewers see one package at a time. So an agent who has written nothing reads all released primers of a section in their order, as soon as there are three, and again after further ones. `tree.py` says when it is time. Prepare the folder and start the agent with the message that the script prints:

   ```text
   python section_brief.py packages SECTION WORKFOLDER
   ```

   Correct tree and terms at once, serious points in a package with a new version now, and small ones with its next version. Then write the date into the field `read` of the section.

## Changing the tree

- The identifier of a released primer never changes, because the progress of the learner and all links hang on it. Its title changes with a new version of the package.
- Sections can be split and primers can move at any time. The progress belongs to the primer.
- A section with more than eight primers probably asks two questions. A section with one or two is waiting for the wish that completes it, or it belongs to its neighbour.
- Planned primers can be renamed, split or dropped when the user agrees.
- The files are public. They describe topics and never the user's own projects.
