# Primer: concept note

Status: 28 December 2026. This note explains what Primer is for, how it should help the learner, and which rules keep its content trustworthy. The technical specification in `spec.md` builds on it.

## 1. Purpose

Primer helps a researcher learn new scientific concepts and refresh old ones. It has three components:

1. **A skill** that Claude follows to turn a concept into a learning package. It works from textbooks, methods papers, teaching material and policy documents, it checks every statement against its source, and it has every package judged by three independent reviewers. Author and reviewers are AI agents, and every primer says so.
2. **Learning packages**, called primers: small, sealed folders with an explainer, a toy example, a real-world example, a quiz and an R practice with real data. They stand in a **skill tree** that grows with the wishes of the learner.
3. **An application**, written in Rust, that presents the released packages, runs the R practice, records progress and collects what has been learned on cheat sheets. It comes in two forms with the same rules and the same interface: a **program for Windows**, which also offers a tutor who knows the package on screen, and a public **web app** for the browser of a computer, tablet or phone, which has no tutor.

The measure of success is the learner's progress. After the first session with a package, the learner can do what its learning goals say, in their own words and with numbers. After the second session, they can do it with data in R. A few months later, a short refresher shows what has stayed and what needs another look.

## 2. The learner and the setting

- A public health researcher with a solid foundation in statistics who works mainly in R, is still learning to code well, and wants to learn from every line.
- Learns topics that are new, and refreshes those that are known. All packages therefore have one level: they are written for somebody with basic knowledge in the area who meets the topic for the first time or has forgotten it.
- Wants concise and critical explanations in which every step can be followed.
- Requests packages in Claude, often from a phone, and works through them on a Windows PC, or in the browser wherever there is time.
- Uses the material alone, without a class or teacher. The quiz feedback and, in the program, the tutor fill that gap.

Primer is made for this user. The web app is public, so everybody can learn with the same packages. It has no accounts and knows nothing about its visitors. Classroom functions are outside the scope.

## 3. How the design supports learning

Each part of a package has one job. The table links the job to published evidence. The effect of the complete combination has not been tested, so the design is an informed starting point.

| Design decision | Why it should help | Evidence |
| :-- | :-- | :-- |
| Primers build on each other, and one opens when its foundations are completed | A new idea needs what it rests on | In a meta-analysis of 108 controlled evaluations, programmes in which students master one unit before the next raised examination results. Versions at the students' own pace often lowered the completion rates in college classes [32]. The relation between earlier knowledge and learning gains varies widely between studies [33]. So a line in the tree stands only where the text needs it, quiz and practice are enough for a completion, and a setting opens everything. |
| Each explainer says early why its topic matters, with a case from the real world | A reason to learn comes before the effort | The evidence is mixed. In laboratory studies with a technique of mental arithmetic, being told about its use harmed learners with little confidence, unless they could also think of examples of their own [34]. Pupils who wrote about the relevance of their science lessons for their own lives gained interest and better grades if they had expected little success [35]. Primers therefore begin with a decision by the learner and end with the learner's own data. |
| Every package ends in a quiz, and refreshers start with recall | Retrieving knowledge strengthens it | Practice tests improved learning more than restudying in a meta-analysis [1]. After two days and one week, tested students remembered more than students who had restudied [2]. |
| The first page shows when a concept was last studied and suggests a refresher | Returning to material after a pause supports retention | Practice testing and distributed practice are the two techniques rated as highly useful in a review of ten learning techniques [3]. The best gap grows with the time over which knowledge should last [4]. |
| Each answer gets an explanation that names the reason and points to the section | Informative feedback supports learning | A meta-analysis found a medium average effect of feedback (d = 0.48), with large variation that depends on how much information the feedback carries [5]. |
| The learner rates their confidence before seeing the result | Shows where certainty and knowledge diverge | Errors made with high confidence were the most likely to be corrected after feedback [6]. Feedback also doubled the retention of correct answers given with low confidence [7]. |
| Explanations contain a worked example with real steps | Worked examples support the first phase of skill acquisition | Review and theory of example-based learning [8]. |
| Quiz questions ask for explanations in the learner's own words | Explaining to oneself deepens understanding | Prompts for self-explanation improved learning outcomes in a meta-analysis (g = 0.55) [9]. |
| The toy example asks for a prediction before each experiment | A prediction shows what one has understood, and the result can correct it | In a university course in physics, students who watched demonstrations passively understood no more than students who had not seen them. Those who first predicted the outcome understood significantly more [16]. |
| The R practice leads from worked steps over tasks with blanks to a script for the learner's own data | Support fades step by step, and the concept meets a real problem | A review of cognitive load theory describes worked examples, completion problems and guidance that fades as expertise grows [14]. Principles shared by several instructional theories include real problems, demonstration, application and integration into the learner's world [15]. |
| Every package explains everything, notes on skipping name the ability that makes a section unnecessary, and the learner chooses at the start what to work through | Support that helps beginners can hinder experienced learners, so whoever knows a part passes it | The expertise reversal effect [10]. |
| The tutor gives hints before solutions and closes each explanation with a check question | Keeps the thinking with the learner | In a field experiment with nearly a thousand pupils, unrestricted access to GPT-4 lowered later unaided results by 17 per cent. A version with safeguards largely avoided this [11]. A randomised trial found that a carefully designed AI tutor led to more learning in less time than an active-learning class [12]. |

Two limits deserve attention. Many of these studies worked with pupils or students, so transfer to an experienced researcher is an assumption. The two tutor studies tested specific designs, and Primer's tutor is a different one.

## 4. The learning package

A package covers one concept and takes two sessions. The target is 60 minutes for the first four parts and 30 minutes for the R practice on another day. More is accepted if every part serves a goal. The first seven packages take 87 to 106 and 60 to 75 minutes, estimated from the length of the texts and the number of questions and steps. Three to five learning goals define the scope. Whatever goes beyond them becomes a suggested follow-up topic.

| Part | Job | Content | Time |
| :-- | :-- | :-- | :-- |
| Explainer | Build a correct mental model | Why the topic matters, intuition, definition, worked example by hand, interpretation, typical mistakes, points of disagreement. Formal derivations sit in sections that open on request. | 31 to 43 min |
| Toy example | Let the learner experiment | An interactive figure with a few controls, three to four guided experiments in the order predict, try, explain, two or three challenges for free exploration, and a fully commented R script (data.table, top to bottom) that reproduces the same numbers. | 20 min |
| Real-world example | Show how the concept works in practice | A published study or policy document: the question, the data, the published numbers, how to read them, what they support and what they leave open. The learner calculates and judges part of it. | 15 to 22 min |
| Quiz | Test progress | Multiple choice, calculations, explanations in the learner's own words, and a confidence rating for each answer. Ten to twelve questions at first, five or six more reserved for refreshers. | 20 to 25 min |
| R practice | Bring the concept into the learner's work | Real open data, if possible from Germany or Europe, from the raw table to an interpreted result: worked steps, the interval of each main result, tasks that the application checks, at least one of them without a template, and the complete analysis as a script for the learner's own data. | 60 to 75 min, second session |

The practice runs in the R installation of the learner's computer. In the web app, R itself runs inside the page, so nothing has to be installed. The practice is an R Markdown document, so it also opens in RStudio.

**Choice.** Before the first part, the learner decides what to work through: the full primer, the quiz first and then only the sections behind the mistakes, only the quiz, only the practice, or a selection of parts. Quiz and practice are therefore understandable without the other parts. Every part stays open, whatever the choice.

Each package also carries its sources, a list of all checked statements, a verification record, the record of the independent review, a briefing for the tutor, and an entry for the cheat sheet of its section.

### 4.1 The skill tree

Concepts build on each other. The slope index of inequality makes sense to somebody who knows why a gap can shrink in points and grow as a ratio, and its decomposition makes sense after the index. Primer therefore orders all primers in a tree with three levels:

- An **area** is a field with its own way of asking, such as social epidemiology or causal inference.
- A **section** holds primers that answer one question together, such as "How large is an inequality in health, and has it grown?"
- A **primer** teaches one idea. It names the primers on which it builds. Simple topics are primers like all others and form the lower steps.

A primer is completed with at least 75 per cent of the points in its quiz and with a finished R practice. It then opens the primers that build on it. A primer that is only planned keeps nobody out, a started one stays open, and whoever knows the foundations already can open everything in the settings. The tree is the first page of the application: next steps for the learner, then all areas and sections with the progress, and planned primers in grey.

**The tree grows from wishes.** The learner names a question, a method or an article. Claude looks for its place, cuts it to the size of a primer, goes down to the foundations that are still missing, and proposes the result before anything is written. Over many wishes, the tree has to remain one course. Four measures serve this aim:

1. Every idea has one home, where it is explained in full. Other primers recall it in a sentence and link to it.
2. A list of shared terms fixes names, symbols, signs and conventions for all primers. A script finds circles, detours, dead links and methods that are mentioned without a link.
3. Author and reviewers receive the surroundings of each new primer: goals, examples, data and terms of its neighbours.
4. An independent agent reads the primers of a section one after the other, as soon as there are three, and looks for contradictions, repetitions and gaps that nobody sees in a single package.

### 4.2 Cheat sheets

Each section of the tree has one **cheat sheet**, a page for looking things up during an analysis or while writing. It grows with the learner. A completed primer opens its entry: the question that the method answers, what it needs and gives, the formula, a few lines of R, how to read the result, typical mistakes, sentences for a methods section, and references. From the second entry on, a table compares the completed methods: which method for which question.

The sheet comes last on purpose. Before the quiz, a summary would invite reading in place of remembering. Afterwards it saves the way back into the primer. Its content is a shortened form of what the primer has explained, contains no new statement, and passes the same checks and the same review.

## 5. Evidence standards

### 5.1 Which sources count

Every package draws on at least four kinds of source:

- **Textbook or handbook** for definitions and standard notation.
- **Original or leading methods paper** for the reasoning and the assumptions.
- **Teaching resource**, such as a university course, a tutorial paper or software documentation, for proven ways of explaining the topic.
- **Application**: a peer-reviewed study, a policy document, or both.

Where experts disagree, the package presents each position with its own source and explains what the disagreement is about.

### 5.2 Verification

Language models can produce references that look right and do not exist. In a 2023 study, 18 per cent of the references generated by GPT-4 were fabricated [13]. The preparation of this project gave its own example: of 14 paper identifiers written down from recall, 5 were wrong. Verification therefore follows fixed steps. The learner can open the source of every checked statement in the application.

1. **Identity.** A registry (Crossref, OpenAlex, DataCite or PubMed) confirms that each reference exists and matches in title, first author and year. The same check reports retractions and corrections.
2. **Support.** Each factual statement becomes an entry in a list with its source and the exact place in that source. A separate check reads the source and decides whether it supports the statement. Statements without support are removed or reworded until they have it.
3. **Numbers.** The toy example is computed twice, in the interactive figure and in R. Every result of the R practice is computed a second time by another route. The results have to agree. Figures from publications are compared with the original table.
4. **Quiz.** Each question is solved without sight of the answer key. Differences lead to a correction of the question or the key. For questions in own words, sample answers of known quality are marked with the rules of the application, so that ambiguous criteria come to light.
5. **Structure.** Two validators check the format, all references inside the package, and the rules for its code.

What remains uncertain after these steps is written down as an open point and shown to the learner.

### 5.3 Independent review

The author of a text reads what was meant. Three reviewers who have not taken part in writing therefore judge the complete package, separately from each other. They are AI agents of the same model as the author, each with a fresh conversation:

| Reviewer | Question | Criteria |
| :-- | :-- | :-- |
| Learner | What is it like to work through this alone? | Clarity, level, engagement, pace |
| Teaching | Is this a well-designed course? | Didactic quality, teaching practice, coherence, accessibility, assessment, alignment, focus, transfer, self-regulation, tutoring |
| Method | Is everything right and well founded? | Correctness, evidence, method rigour, code transparency, depth, responsibility |

The yardstick is the best teaching of a leading research university. Correctness and evidence have to be without fault, and every serious objection has to be settled before the release. Any change of the content requires a new look.

Ratings alone would not show that somebody has done the work. The learner therefore answers every question and task in writing, the teaching reviewer locates where each goal is taught, practised and tested, and the reviewer for method states for every statement what the source says.

The reviewers also receive the wishes that the learner has for every package, such as one level, honest minutes, own calculation of every interval, and data from Germany or Europe. A wish that is not met leads to a change or to a question to the learner. A reason written by the author does not settle it.

Eight criteria were named by the learner for whom Primer is made: didactic quality, coherence, correctness, good teaching practice, method rigour, clarity, engagement and code transparency. Published guidance of leading universities and research on learning suggested the others.

| Criterion | Basis |
| :-- | :-- |
| Alignment, assessment | Start from the desired results, then decide on the evidence, then plan the teaching [17]. Align questions with the goals, use distractors that stem from misconceptions, phrase stems positively, avoid "all of the above" [18]. Objectives, teaching and assessment belong together [19]. Rules for multiple-choice items from textbooks and research [20]. |
| Didactic quality, level, self-regulation | State objectives, find out what learners know, divide material into units, show the reasoning, let learners practise in varied contexts, and explain in the feedback how and why to change [21]. New information passes through a working memory of limited capacity [14]. Teachers are advised to give learners prompts and structures with which they can monitor their learning [22]. |
| Teaching practice, transfer | Learning is promoted by real problems, activated prior knowledge, demonstration, application and integration into the learner's world [15]. Principles for combining words and pictures [23]. A framework describes how far a new situation lies from the training [24]. |
| Engagement | Learning is expected to grow from passive to active to constructive to interactive work with the material [25]. In a randomised comparison, students learned more in active classes and felt that they had learned less [26]. The learner reviewer therefore judges what can be done afterwards. |
| Feedback in quiz and practice | Feedback has a strong influence that can be positive or negative, depending on its type and the way it is given [27]. |
| Accessibility | Digital material should follow the Web Content Accessibility Guidelines [28]. |
| Code transparency | Organised data, documented steps and a structure that others can run again [29, 30]. |
| Responsibility | Say openly whether a question is causal, since this reduces ambiguity in the question and excess in the interpretation [31]. |

### 5.4 Release

The application opens a package only after its release. Three conditions apply: no important text is missing, the review is passed for exactly this content, and the checksums stored in the seal fit the files. Until then, the program lists the package as being in preparation. The web app contains released packages only.

The learner sees what matters for learning: which packages are ready, which text is still needed, and what remains uncertain about the content. While a new version is being prepared, the released one stays available. Ratings and objections belong to the work of the author and stay out of the application.

### 5.5 Sources behind a paywall

A package cannot do without some sources, such as the original paper of a method that it teaches. If such a text is closed, the skill looks for a free version, then asks for the PDF, and the package stays closed until the text has been read. The program names the text, says what it is needed for, and offers a ready-made message for the request. Closed texts of minor importance are listed as further reading. In the real-world example, a statement may rest on an abstract and then carries a visible note.

### 5.6 What is public

The repository is public. It holds finished packages in own words, together with the program and the skill, and never the text of a source. This applies to PDF files, excerpts, scans and figures of others, whether they are free or behind a paywall. A text that the learner sends is read for the checks and stays in the work folder of that conversation. Three measures support the rule: `.gitignore` excludes the usual file types, a workflow on GitHub looks for them after every push, and the skill compares each package with the texts of its sources and lists passages that follow their wording.

## 6. The tutor

The tutor works only in the downloaded program. It is Claude, reached through Claude Code on the learner's PC. It receives the package and its place in the skill tree as teaching material and has no tools that write files, so the content stays as verified. In the R practice, it sees the code and output of a step when the learner asks about it. The step for the learner's own data stays on the computer.

**Teaching style.** When the learner does not understand something, the tutor gives a short, plain explanation with an example and then asks one question to check whether it helped. For quiz questions that are still open, it offers hints of increasing strength and leaves the answer to the learner.

**Boundaries.** Answers from the package point to the statement and source they rest on. The tutor may search the web when the package has no answer. The application marks such replies and lists the pages used. When the tutor is unsure, it says so.

**Marking.** For answers in the learner's own words, the tutor applies a rubric stored in the package. It judges each criterion separately, and the application calculates the points. Without the tutor, as in the web app, the learner sees the rubric and a model answer after writing and judges each criterion. The answer can then no longer be changed.

**Why the web app has no tutor.** The tutor needs the learner's own Claude plan. A public page cannot reach Claude Code on a computer, and an access of the author's would be open to everybody. All that matters for learning alone is therefore part of the package: explanations of every answer, hints, solutions, and the way back to the section.

**Remarks.** The learner can mark any passage as wrong or unclear. The program hands the collected remarks to Claude as one message, and visitors of the web app report theirs to the project on GitHub. The package is corrected there and passes the review again, so neither the tutor nor the application ever changes a text.

**Test.** Invented learners with difficult questions and sample answers of known quality show whether tutor and marking follow the rules. Method, results and limits stand in `app/tests/tutor/README.md`.

## 7. From request to refresher

1. The learner names a wish, in Claude or in the application. Claude proposes its place in the skill tree and the primers that have to come before it, and the learner decides.
2. For each new primer, from the bottom up, the learner answers a short intake: goals and preferred example. Claude searches, asks for closed sources if needed, writes the parts and verifies them.
3. Three independent AI reviewers judge the package. Claude solves their objections until all three approve, and then releases and seals the package.
4. The package goes to the GitHub repository `kalleEF/primer`. The program fetches it when it starts, and a workflow puts it into the web app.
5. The learner chooses what to work through, asks the tutor in the program, and takes the quiz. The R practice follows in a second session. Whoever passes both opens the entry on the cheat sheet and the next primers of the tree. Remarks on passages go back to Claude.
6. Later, a refresher of about ten minutes starts with free recall, continues with five questions chosen from earlier weak points and unused questions, and names the sections to read again.

## 8. Principles for the application

- **Reading comes first.** Text, figures and formulas receive the space, and controls stay in the background.
- **Evidence is always one step away.** Each supported passage shows its source in the margin.
- **It serves the learner.** The application shows what helps to learn. How a package came about is work of the author.
- **It works offline.** The program needs a connection only for the tutor, the search for new packages and the installation of R packages. The web app works without one after the first visit, and its R after the first practice.
- **The data belongs to the learner.** Progress is stored on the PC or in the browser, in an open text format, and a file takes it from one to the other. Code and output of the step for own data never leave the computer. The web app loads nothing from other addresses and counts nobody. An Impressum names its provider.
- **One set of rules.** Program and web app share the code that marks answers, chooses questions, checks tasks and opens packages. A result means the same in both.
- **One purpose.** Features that do not help with learning or refreshing stay out.

## 9. Risks and responses

| Risk | Response |
| :-- | :-- |
| A statement is misread or oversimplified although its source exists | Separate support check with exact locations, open points shown to the learner, tutor instructed to quote the evidence |
| A package is correct and teaches badly | Independent review of teaching and of the experience as a learner, release only after approval |
| A review is done superficially | Reports with work that a script can check, and a look at each report by the author |
| An important source cannot be read | The package stays closed and names the missing text |
| Code in the practice harms the computer or its files | Rules for code that two validators check, functions that are blocked while the code runs, a separate working folder, R runs only on request |
| The learner relies on the tutor and thinks less | Hints before solutions, check questions, refreshers that start without help |
| Packages grow too large | Three to five learning goals, word limits, follow-up list, an estimate of the minutes from the content |
| The tree grows into a heap of texts that contradict or repeat each other | One home for each idea, shared terms, a script for structure and links, neighbours in every review, an independent reading of each section |
| Locked primers discourage | Only direct foundations count, planned ones lock nothing, a locked primer says at its top what opens it, quiz and practice alone are enough, and a setting opens everything |
| Author and reviewers are the same language model and share blind spots | Statements are compared with their sources, numbers are calculated by several routes, and the learner reports what the reviews have missed |
| Claude Code changes its interface | The connection sits in one small module with its own tests, and all other parts work without it |
| R or its packages are missing | The program says what is missing, installs packages from CRAN on request, and all other parts work without R. The web app brings R and all packages of the practices along. |
| A browser deletes the progress | The web app asks the browser to keep it, says when this can happen, and saves the progress as a file |
| R in a browser is slow or runs out of memory | Every step and solution of all practices is tested in three browsers before a release, and the program for Windows uses the learner's own R |
| Unsigned program on a university computer | Installation for the current user without administrator rights. Windows may show a warning at first start. |
| Copyright | Packages paraphrase, quote at most one short phrase per source, and link to the original |

## 10. Outside the scope

Reminders and automatic schedules, accounts, a tutor in the web app, progress that moves between devices on its own, editing packages inside the application, other programming languages than R, and grading for third parties.

Sources are checked for retractions and corrections whenever a package is created or revised. Released packages are not checked again on a schedule.

## References

References 1 to 16, 19, 20, 23 to 27 and 29 to 31 were confirmed in Crossref on 24 and 25 December 2026, and references 32 to 35 on 28 December. None is marked as retracted. The statements above rest on the abstracts, except for reference 14, which was read in the relevant sections. The pages of the universities (17, 18, 21, 22, 28) were read on 24 December 2026.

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
14. Sweller J, van Merriënboer JJG, Paas F. Cognitive architecture and instructional design: 20 years later. *Educational Psychology Review* 2019;31(2):261–292. doi:10.1007/s10648-019-09465-5
15. Merrill MD. First principles of instruction. *Educational Technology Research and Development* 2002;50(3):43–59. doi:10.1007/BF02505024
16. Crouch C, Fagen AP, Callan JP, Mazur E. Classroom demonstrations: learning tools or entertainment? *American Journal of Physics* 2004;72(6):835–838. doi:10.1119/1.1707018
17. Poorvu Center for Teaching and Learning, Yale University. Teaching and Learning Frameworks. https://poorvucenter.yale.edu/BackwardDesign
18. Poorvu Center for Teaching and Learning, Yale University. Designing Assessment Questions. https://poorvucenter.yale.edu/MultipleChoiceQuestions
19. Biggs J. Enhancing teaching through constructive alignment. *Higher Education* 1996;32(3):347–364. doi:10.1007/BF00138871
20. Haladyna TM, Downing SM, Rodriguez MC. A review of multiple-choice item-writing guidelines for classroom assessment. *Applied Measurement in Education* 2002;15(3):309–333. doi:10.1207/S15324818AME1503_5
21. Harvard Initiative for Learning and Teaching. Simple Principles from the Science of Learning: Implications for the Art of Teaching. https://hilt.harvard.edu/resource/event-handoutworksheet-simple-principles-science-learning-implications-art-teaching
22. Columbia Center for Teaching and Learning. Metacognition Resource. Columbia University, 2018. https://ctl.columbia.edu/resources-and-technology/resources/metacognition/
23. Mayer RE. Applying the science of learning: evidence-based principles for the design of multimedia instruction. *American Psychologist* 2008;63(8):760–769. doi:10.1037/0003-066X.63.8.760
24. Barnett SM, Ceci SJ. When and where do we apply what we learn? A taxonomy for far transfer. *Psychological Bulletin* 2002;128(4):612–637. doi:10.1037/0033-2909.128.4.612
25. Chi MTH, Wylie R. The ICAP framework: linking cognitive engagement to active learning outcomes. *Educational Psychologist* 2014;49(4):219–243. doi:10.1080/00461520.2014.965823
26. Deslauriers L, McCarty LS, Miller K, Callaghan K, Kestin G. Measuring actual learning versus feeling of learning in response to being actively engaged in the classroom. *Proceedings of the National Academy of Sciences* 2019;116(39):19251–19257. doi:10.1073/pnas.1821936116
27. Hattie J, Timperley H. The power of feedback. *Review of Educational Research* 2007;77(1):81–112. doi:10.3102/003465430298487
28. Center for Teaching Innovation, Cornell University. Accessibility & Accommodations. https://teaching.cornell.edu/teaching-resources/building-inclusive-classrooms/accessibility-accommodations
29. Wilson G, Bryan J, Cranston K, Kitzes J, Nederbragt L, Teal TK. Good enough practices in scientific computing. *PLOS Computational Biology* 2017;13(6):e1005510. doi:10.1371/journal.pcbi.1005510
30. Sandve GK, Nekrutenko A, Taylor J, Hovig E. Ten simple rules for reproducible computational research. *PLOS Computational Biology* 2013;9(10):e1003285. doi:10.1371/journal.pcbi.1003285
31. Hernán MA. The C-word: scientific euphemisms do not improve causal inference from observational data. *American Journal of Public Health* 2018;108(5):616–619. doi:10.2105/AJPH.2018.304337
32. Kulik CLC, Kulik JA, Bangert-Drowns RL. Effectiveness of mastery learning programs: a meta-analysis. *Review of Educational Research* 1990;60(2):265–299. doi:10.3102/00346543060002265
33. Simonsmeier BA, Flaig M, Deiglmayr A, Schalk L, Schneider M. Domain-specific prior knowledge and learning: a meta-analysis. *Educational Psychologist* 2022;57(1):31–54. doi:10.1080/00461520.2021.1939700
34. Canning EA, Harackiewicz JM. Teach it, don't preach it: the differential effects of directly-communicated and self-generated utility-value information. *Motivation Science* 2015;1(1):47–71. doi:10.1037/mot0000015
35. Hulleman CS, Harackiewicz JM. Promoting interest and performance in high school science classes. *Science* 2009;326(5958):1410–1412. doi:10.1126/science.1177067
