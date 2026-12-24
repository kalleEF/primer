# Independent review and release

A learner sees a package only after its release. Three reviewers judge the complete package first. They have not taken part in writing it, and they know neither your notes nor each other's report. Someone who has written a text reads what was meant; an outsider reads what is there.

The user has asked for these separate agents as a fixed part of every package. Start them without asking again.

| Reviewer | Task | Criteria |
| :-- | :-- | :-- |
| `learner` | Works through the package as the stated learner, solves quiz and tasks, reports every stumble | clarity, level, engagement, pace |
| `teaching` | Judges the course design | didactic quality, teaching practice, coherence, accessibility, assessment, alignment, focus, transfer, self-regulation, tutoring |
| `method` | Checks every statement, number and line of code | correctness, evidence, method rigour, code transparency, depth, responsibility |

The standard is a postgraduate course at a leading research university. A release needs a rating of at least 3 of 4 everywhere, 4 for correctness and evidence, every finding settled by the reviewer who raised it, and the approval of all three.

## Steps

1. **Prepare.** Your own checks are done, and `validate_package.py --draft` reports nothing except important texts that are still missing. Then:

   ```text
   python review_brief.py FOLDER WORKFOLDER/review --texts WORKFOLDER/texts
   ```

   `--texts` gives the method reviewer the texts of the sources that you have collected. While important texts are missing, the briefs name them. Such an early round saves time later. It cannot release the package, because a new round follows when the texts have been read.

2. **Start three agents at the same time**, one for each brief. Give each one only this message, with its own path, so that your view of the package does not influence the result:

   ```text
   You are an independent reviewer. Read <path>/brief.md and carry it out completely. Work only in this folder. Your result is the finished report.json in this folder.
   ```

3. **Collect.** `python collect_reviews.py FOLDER WORKFOLDER/review/round-1` checks the reports, writes `reviews.json` and lists what is open. If a report is incomplete, send its agent the messages of the script.

4. **Improve.** Work through the findings, serious ones first. Look for the cause, because one weak definition can lead to several findings. A finding can be wrong; then keep the text and give the reason. Write your answer to each finding into `resolution`: what you changed, or why you did not. Never touch ratings, verdicts or `settled`.

5. **Repeat.** `review_brief.py` prepares the next round for every reviewer who has not approved the current content. Use new agents. They see the open findings with your answers and all changes. A change of the content also ends an earlier approval, so solve everything that is open before you start the next round.

6. **Release.** When all three have approved, run `seal_package.py`. The release is final: a later correction becomes a new version and goes through the review again.

If a point is still disputed after the third round, describe both positions to the user in one sentence each and let them decide.

**Without separate agents.** The package stays in preparation. Tell the user that the review needs three new conversations, and give them the three folders with the message above. Reviewing your own text in the same conversation does not count.

## Where the criteria come from

The user named eight criteria: didactic quality, coherence, correctness, good teaching practice, method rigour, clarity, engagement and code transparency. Published guidance of leading universities and research on learning suggested the others.

| Criterion | Basis |
| :-- | :-- |
| Alignment, assessment | Start from the desired results, then decide on the evidence, then plan the teaching [1]. Align questions with the goals, use distractors that stem from misconceptions, phrase stems positively, avoid "all of the above" [2]. Objectives, teaching and assessment belong together [3]. Rules for multiple-choice items from textbooks and research [4]. |
| Didactic quality, level, self-regulation | State objectives, find out what learners know, divide material into units, show the reasoning, let learners practise in varied contexts, and explain in the feedback how and why to change [5]. New information passes through a working memory of limited capacity [6]. Learners need prompts and structures to monitor their learning [7]. |
| Teaching practice, transfer | Learning is promoted by real problems, activated prior knowledge, demonstration, application and integration into the learner's world [8]. Principles for combining words and pictures [9]. Transfer depends on how far the new situation lies from the training [10]. |
| Engagement | Learning is expected to grow from passive to active to constructive to interactive work with the material [11]. In a randomised comparison, students learned more in active classes and felt that they had learned less [12]. The learner reviewer therefore judges what can be done afterwards. |
| Feedback in quiz and practice | Feedback has a strong influence that can be positive or negative, depending on its type and the way it is given [13]. |
| Accessibility | Digital material should follow the Web Content Accessibility Guidelines [14]. |
| Code transparency | Organised data, documented steps and a structure that others can run again [15, 16]. |
| Responsibility | Say openly whether a question is causal, since this reduces ambiguity in the question and excess in the interpretation [17]. |

The pages of the universities were read on 24 December 2026. References 3, 4, 6, 8 to 13 and 15 to 17 were confirmed in Crossref on the same day; the statements above rest on their abstracts.

1. Poorvu Center for Teaching and Learning, Yale University. Teaching and Learning Frameworks. https://poorvucenter.yale.edu/BackwardDesign
2. Poorvu Center for Teaching and Learning, Yale University. Designing Assessment Questions. https://poorvucenter.yale.edu/MultipleChoiceQuestions
3. Biggs J. Enhancing teaching through constructive alignment. *Higher Education* 1996;32(3):347–364. doi:10.1007/BF00138871
4. Haladyna TM, Downing SM, Rodriguez MC. A review of multiple-choice item-writing guidelines for classroom assessment. *Applied Measurement in Education* 2002;15(3):309–333. doi:10.1207/S15324818AME1503_5
5. Harvard Initiative for Learning and Teaching. Simple Principles from the Science of Learning: Implications for the Art of Teaching. https://hilt.harvard.edu/resource/event-handoutworksheet-simple-principles-science-learning-implications-art-teaching
6. Sweller J, van Merriënboer JJG, Paas F. Cognitive architecture and instructional design: 20 years later. *Educational Psychology Review* 2019;31(2):261–292. doi:10.1007/s10648-019-09465-5
7. Columbia Center for Teaching and Learning. Metacognition Resource. Columbia University, 2018. https://ctl.columbia.edu/resources-and-technology/resources/metacognition/
8. Merrill MD. First principles of instruction. *Educational Technology Research and Development* 2002;50(3):43–59. doi:10.1007/BF02505024
9. Mayer RE. Applying the science of learning: evidence-based principles for the design of multimedia instruction. *American Psychologist* 2008;63(8):760–769. doi:10.1037/0003-066X.63.8.760
10. Barnett SM, Ceci SJ. When and where do we apply what we learn? A taxonomy for far transfer. *Psychological Bulletin* 2002;128(4):612–637. doi:10.1037/0033-2909.128.4.612
11. Chi MTH, Wylie R. The ICAP framework: linking cognitive engagement to active learning outcomes. *Educational Psychologist* 2014;49(4):219–243. doi:10.1080/00461520.2014.965823
12. Deslauriers L, McCarty LS, Miller K, Callaghan K, Kestin G. Measuring actual learning versus feeling of learning in response to being actively engaged in the classroom. *Proceedings of the National Academy of Sciences* 2019;116(39):19251–19257. doi:10.1073/pnas.1821936116
13. Hattie J, Timperley H. The power of feedback. *Review of Educational Research* 2007;77(1):81–112. doi:10.3102/003465430298487
14. Center for Teaching Innovation, Cornell University. Accessibility & Accommodations. https://teaching.cornell.edu/teaching-resources/building-inclusive-classrooms/accessibility-accommodations
15. Wilson G, Bryan J, Cranston K, Kitzes J, Nederbragt L, Teal TK. Good enough practices in scientific computing. *PLOS Computational Biology* 2017;13(6):e1005510. doi:10.1371/journal.pcbi.1005510
16. Sandve GK, Nekrutenko A, Taylor J, Hovig E. Ten simple rules for reproducible computational research. *PLOS Computational Biology* 2013;9(10):e1003285. doi:10.1371/journal.pcbi.1003285
17. Hernán MA. The C-word: scientific euphemisms do not improve causal inference from observational data. *American Journal of Public Health* 2018;108(5):616–619. doi:10.2105/AJPH.2018.304337
