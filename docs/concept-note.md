# Primer: concept note

Status: 24 December 2026. Owner: Karl. This note explains what Primer is for, how it should help its owner learn, and which rules keep its content trustworthy. The technical specification in `spec.md` builds on it.

## 1. Purpose

Primer helps one researcher learn new scientific concepts and refresh old ones. It has three components:

1. **A skill** that Claude follows to turn a concept into a learning package. It works from textbooks, methods papers, teaching material and policy documents, and it checks every statement against its source.
2. **A learning package**: a small, sealed folder with an explainer, a toy example, a real-world example and a quiz.
3. **A Windows application**, written in Rust, that presents the packages, records progress, and offers a tutor who knows the package on screen.

The measure of success is the learner's progress. After about one hour with a package, the learner can do what its learning goals say, in their own words and with numbers. A few months later, a short refresher shows what has stayed and what needs another look.

## 2. The learner and the setting

- A public health researcher with a solid foundation in statistics who works mainly in R.
- Wants concise and critical explanations in which every step can be followed.
- Requests packages in Claude, often from a phone, and works through them on a Windows PC.
- Uses the material alone, without a class or teacher. The tutor and the quiz feedback fill that gap.

Primer serves this single user. Accounts, sharing and classroom functions are outside its scope.

## 3. How the design supports learning

Each part of a package has one job. The table links the job to published evidence. The effect of the complete combination has not been tested, so the design is an informed starting point.

| Design decision | Why it should help | Evidence |
| :-- | :-- | :-- |
| Every package ends in a quiz, and refreshers start with recall | Retrieving knowledge strengthens it | Practice tests improved learning more than restudying in a meta-analysis [1]. After two days and one week, tested students remembered more than students who had restudied [2]. |
| The library shows when a concept was last studied and offers a refresher on demand | Returning to material after a pause supports retention | Practice testing and distributed practice are the two techniques rated as highly useful in a review of ten learning techniques [3]. The best gap grows with the time over which knowledge should last [4]. |
| Each answer gets an explanation that names the reason and points to the section | Informative feedback supports learning | A meta-analysis found a medium average effect of feedback (d = 0.48), with large variation that depends on how much information the feedback carries [5]. |
| The learner rates their confidence before seeing the result | Shows where certainty and knowledge diverge | Errors made with high confidence were the most likely to be corrected after feedback [6]. Feedback also doubled the retention of correct answers given with low confidence [7]. |
| Explanations contain a worked example with real steps | Worked examples support the first phase of skill acquisition | Review and theory of example-based learning [8]. |
| Quiz questions ask for explanations in the learner's own words, and the toy example asks for a prediction before each experiment | Explaining to oneself deepens understanding | Prompts for self-explanation improved learning outcomes in a meta-analysis (g = 0.55) [9]. |
| A short intake sets the level of each package | Support that helps beginners can hinder experienced learners | The expertise reversal effect [10]. |
| The tutor gives hints before solutions and closes each explanation with a check question | Keeps the thinking with the learner | In a field experiment with nearly a thousand pupils, unrestricted access to GPT-4 lowered later unaided results by 17 per cent. A version with safeguards largely avoided this [11]. A randomised trial found that a carefully designed AI tutor led to more learning in less time than an active-learning class [12]. |

Two limits deserve attention. Most of these studies took place with pupils and students, so transfer to an experienced researcher is an assumption. The two tutor studies tested specific designs, and Primer's tutor is a different one.

## 4. The learning package

A package covers one concept and takes about 60 minutes. Three to five learning goals define its scope. Whatever goes beyond them becomes a suggested follow-up topic.

| Part | Job | Content | Time |
| :-- | :-- | :-- | :-- |
| Explainer | Build a correct mental model | Intuition, definition, worked example by hand, interpretation, typical mistakes, points of disagreement. Formal derivations sit in sections that open on request. | 15 min |
| Toy example | Let the learner experiment | An interactive figure with a few controls, three to four guided experiments in the order predict, try, explain, and a fully commented R script (data.table, top to bottom) that reproduces the same numbers. | 15 min |
| Real-world example | Show how the concept works in practice | A published study or policy document: the question, the data, the published numbers, how to read them, what they support and what they leave open. | 12 min |
| Quiz | Test progress | Multiple choice, calculations, explanations in the learner's own words, and a confidence rating for each answer. Ten questions at first, five more reserved for refreshers. | 18 min |

Each package also carries its sources, a list of all checked statements, a verification record, and a briefing for the tutor.

## 5. Evidence standards

### 5.1 Which sources count

Every package draws on at least four kinds of source:

- **Textbook or handbook** for definitions and standard notation.
- **Original or leading methods paper** for the reasoning and the assumptions.
- **Teaching resource**, such as a university course, a tutorial paper or software documentation, for proven ways of explaining the topic.
- **Application**: a peer-reviewed study, a policy document, or both.

Where experts disagree, the package presents each position with its own source and explains what the disagreement is about.

### 5.2 Verification

Language models can produce references that look right and do not exist. In a 2023 study, 18 per cent of the references generated by GPT-4 were fabricated [13]. The preparation of this project gave its own example: of 14 paper identifiers written down from recall, 5 were wrong. Verification therefore follows fixed steps, and each step leaves a record that the learner can open in the application.

1. **Identity.** A registry (Crossref, OpenAlex, DataCite or PubMed) confirms that each reference exists and matches in title, first author and year. The same check reports retractions and corrections.
2. **Support.** Each factual statement becomes an entry in a list with its source and the exact place in that source. A separate check reads the source and decides whether it supports the statement. Statements without support are removed or reworded until they have it.
3. **Numbers.** The toy example is computed twice, in the interactive figure and in R. The results have to agree. Figures from publications are compared with the original table.
4. **Quiz.** Each question is solved without sight of the answer key. Differences lead to a correction of the question or the key.
5. **Seal.** A checksum, which is a digital fingerprint, is stored for every file. The application recalculates it and reports any later change.

What remains uncertain after these steps is written down as an open point and shown to the learner.

### 5.3 Sources behind a paywall

When a key source is closed, the skill asks for the PDF. If none is available, it continues with open sources and lists the closed one as further reading. A statement that rests on an abstract alone carries a visible note.

## 6. The tutor

The tutor is Claude, reached through Claude Code on the learner's PC. It receives the package as its teaching material and has no tools that write files, so the content stays as verified.

**Teaching style.** When the learner does not understand something, the tutor gives a short, plain explanation with an example and then asks one question to check whether it helped. For quiz questions that are still open, it offers hints of increasing strength and leaves the answer to the learner.

**Boundaries.** Answers from the package point to the statement and source they rest on. The tutor may search the web when the package has no answer. The application marks such replies and lists the pages used. When the tutor is unsure, it says so.

**Marking.** For answers in the learner's own words, the tutor applies a rubric stored in the package. It judges each criterion separately, and the application calculates the points.

## 7. From request to refresher

1. The learner names a concept in Claude and answers a short intake: prior knowledge, goals, preferred example.
2. Claude searches, proposes the scope, asks for closed sources if needed, writes the parts and verifies them.
3. The sealed package goes to the private GitHub repository `kalleEF/primer`.
4. The application fetches new packages when it starts.
5. The learner works through the parts, asks the tutor, and takes the quiz.
6. Later, a refresher of about ten minutes starts with free recall, continues with five questions chosen from earlier weak points and unused questions, and names the sections to read again.

## 8. Principles for the application

- **Reading comes first.** Text, figures and formulas receive the space, and controls stay in the background.
- **Evidence is always one step away.** Each supported passage shows its source in the margin.
- **It works offline.** Only the tutor and the search for new packages need a connection.
- **The data belongs to the learner.** Progress is stored on the PC in an open text format.
- **One purpose.** Features that do not help with learning or refreshing stay out.

## 9. Risks and responses

| Risk | Response |
| :-- | :-- |
| A statement is misread or oversimplified although its source exists | Separate support check with exact locations, open points shown to the learner, tutor instructed to quote the evidence |
| The learner relies on the tutor and thinks less | Hints before solutions, check questions, refreshers that start without help |
| Packages grow too large | Three to five learning goals, word limits, follow-up list |
| Claude Code changes its interface | The connection sits in one small module with its own tests, and all other parts work without it |
| Unsigned program on a university computer | Installation for the current user without administrator rights. Windows may show a warning at first start. |
| Copyright | Packages paraphrase, quote at most one short phrase per source, and link to the original |

## 10. Outside the scope

Reminders and automatic schedules, several users, editing packages inside the application, a phone version, and grading for third parties.

## References

All references were confirmed in Crossref and OpenAlex on 24 December 2026. None is marked as retracted. The statements above rest on the abstracts.

1. Adesope OO, Trevisan DA, Sundararajan N. Rethinking the use of tests: a meta-analysis of practice testing. *Review of Educational Research* 2017;87(3):659–701. doi:10.3102/0034654316689306 (a correction was published in 2017, doi:10.3102/0034654317700823)
2. Roediger HL, Karpicke JD. Test-enhanced learning. *Psychological Science* 2006;17(3):249–255. doi:10.1111/j.1467-9280.2006.01693.x
3. Dunlosky J, Rawson KA, Marsh EJ, Nathan MJ, Willingham DT. Improving students' learning with effective learning techniques. *Psychological Science in the Public Interest* 2013;14(1):4–58. doi:10.1177/1529100612453266
4. Cepeda NJ, Pashler H, Vul E, Wixted JT, Rohrer D. Distributed practice in verbal recall tasks: a review and quantitative synthesis. *Psychological Bulletin* 2006;132(3):354–380. doi:10.1037/0033-2909.132.3.354
5. Wisniewski B, Zierer K, Hattie J. The power of feedback revisited: a meta-analysis of educational feedback research. *Frontiers in Psychology* 2020;10:3087. doi:10.3389/fpsyg.2019.03087
6. Butterfield B, Metcalfe J. Errors committed with high confidence are hypercorrected. *Journal of Experimental Psychology: Learning, Memory, and Cognition* 2001;27(6):1491–1494. doi:10.1037/0278-7393.27.6.1491
7. Butler AC, Karpicke JD, Roediger HL. Correcting a metacognitive error: feedback increases retention of low-confidence correct responses. *Journal of Experimental Psychology: Learning, Memory, and Cognition* 2008;34(4):918–928. doi:10.1037/0278-7393.34.4.918
8. Renkl A. Toward an instructionally oriented theory of example-based learning. *Cognitive Science* 2014;38(1):1–37. doi:10.1111/cogs.12086
9. Bisra K, Liu Q, Nesbit JC, Salimi F, Winne PH. Inducing self-explanation: a meta-analysis. *Educational Psychology Review* 2018;30(3):703–725. doi:10.1007/s10648-018-9434-x
10. Kalyuga S, Ayres P, Chandler P, Sweller J. The expertise reversal effect. *Educational Psychologist* 2003;38(1):23–31. doi:10.1207/S15326985EP3801_4
11. Bastani H, Bastani O, Sungu A, Ge H, Kabakcı Ö, Mariman R. Generative AI without guardrails can harm learning: evidence from high school mathematics. *Proceedings of the National Academy of Sciences* 2025;122(26):e2422633122. doi:10.1073/pnas.2422633122 (a correction was published in August 2025, doi:10.1073/pnas.2518204122; its content has not been checked)
12. Kestin G, Miller K, Klales A, Milbourne T, Ponti G. AI tutoring outperforms in-class active learning: an RCT introducing a novel research-based design in an authentic educational setting. *Scientific Reports* 2025;15:17458. doi:10.1038/s41598-025-97652-6
13. Walters WH, Wilder EI. Fabrication and errors in the bibliographic citations generated by ChatGPT. *Scientific Reports* 2023;13:14045. doi:10.1038/s41598-023-41032-5
