# Independent review and release

A learner sees a package only after its release. Three reviewers judge the complete package first. They have not taken part in writing it, and they know neither your notes nor the reports of the other roles. Someone who has written a text reads what was meant; an outsider reads what is there.

The user has asked for these separate agents as a fixed part of every package. Start them without asking again.

| Reviewer | Task | Criteria |
| :-- | :-- | :-- |
| `learner` | Works through the package as the stated learner, solves quiz and tasks, reports every stumble | clarity, level, engagement, pace |
| `teaching` | Judges the course design | didactic quality, teaching practice, coherence, accessibility, assessment, alignment, focus, transfer, self-regulation, tutoring |
| `method` | Checks every statement, number and line of code | correctness, evidence, method rigour, code transparency, depth, responsibility |

They judge every part, the entry for the cheat sheet included: whether it can be understood in the middle of work, whether it agrees with the other parts, and whether its statements and R lines are right.

The yardstick is the best teaching of a leading research university. A release needs a rating of at least 3 of 4 everywhere, 4 for correctness and evidence, no serious finding that is open, and the approval of all three. `docs/concept-note.md` in the repository explains where the criteria come from.

## Steps

1. **Prepare.** Your own checks are done, and `validate_package.py --draft` reports nothing except important texts that are still missing. Then:

   ```text
   python review_brief.py FOLDER WORK/review --texts WORK/texts --results WORK/results --wishes WORK/wishes.md
   ```

   `--texts` gives the method reviewer the texts of the sources, `--results` gives everybody the pictures and the printed output of your checks, and `--wishes` tells them what the learner has asked for in this package. The standing wishes for all packages are always part of the brief. They also learn where the primer stands in the skill tree, with the goals, terms and cheat sheets of its neighbours, so tree and terms have to be in order before the review begins. If the draft lies outside the folder with the packages, add `--packages` with that folder. The work folder of the review therefore contains texts of others and stays outside the repository.

   While important texts are missing, the script prepares only the reviewers `learner` and `teaching`. Such an early round saves time later. The method reviewer starts when all texts have been read, and the others look again.

2. **Start the agents at the same time**, one for each brief, and at most six at once, because some sessions refuse more. Give each one only this message, with its own path, so that your view of the package does not influence the result:

   ```text
   You are an independent reviewer. Read <path>/brief.md and carry it out completely. Work only in this folder. Your result is the finished report.json in this folder.
   ```

   For the reviewers `learner` and `teaching`, add: "Work with the local files only, and use no tool that opens web pages. Another role compares the statements with the sources."

   **No reviewer opens web pages.** The tool for this asks the user for permission whenever an address has not appeared in the conversation of the same agent, also if it stands in a file. The agent then waits, often for hours, and the user is disturbed without reason. Therefore the reviewer `method` gets everything as files: put the text of every source into `--texts`, or notes on what you have read, with the address, the place and the passage in other words. `README.txt` says what each file is. Add for this reviewer: "Do not open web pages. sources/ contains what the author has read, and WebSearch is allowed. Use an excerpt in the results as well if it contains the passage. Enter not_opened only if you have neither the source nor an excerpt nor notes on it."

3. **Read the reports.** The next script sees whether a report is complete. Whether the reviewer has worked carefully, you have to judge: a good report names places, numbers and sources, and its reasons differ from part to part. If a report could have been written without opening the package, start a new agent.

4. **Collect.** `python collect_reviews.py FOLDER WORK/review/round-1` checks the reports, writes `reviews.json` and lists what is open. If a report is incomplete, send its agent the messages of the script. Do not change the package before the reports are collected.

5. **Improve.** Work through the findings, serious ones first. Look for the cause, because one weak definition can lead to several findings. A finding can be wrong; then keep the text and give the reason. Write your answer to each finding into `resolution`: what you changed, or why you did not. Never touch ratings, verdicts or `settled`.

   **A finding on a wish of the learner cannot be answered with an explanation.** Length, level, uncertainty, own work, data, and the fit with other packages are wishes. Either the package changes, or the user decides, and `resolution` states the decision. The first seven packages show why: reviewers objected to their length in every single one, the author explained the reasons seven times, and nobody asked the user. If the same finding comes up in a second package, the instructions of this skill are the cause. Tell the user, and change them.

   Then repeat the checks of stage 6, because corrections break numbers and code more often than one expects. **A more exact wording is a new statement**, so check it like the first one. In one package, a reviewer asked what "the method fails" means, and the correction said "its standard error is too small". A simulation showed something else: this standard error is unreliable, and the interval misses the truth too often. If a name changes, such as a column, an object or a term, search for the old one in every file: a renamed column of the cheat sheet once lived on in its formula, whose line then stopped. Many findings of later rounds come from cuts that a correction forced at the word limit: shorten wordings first, and before you remove a sentence, look for the check, question or answer that rests on it.

6. **Repeat.** `review_brief.py` prepares the next round. After a small change (the added and removed words make up at most a tenth of the package, not counting the data of the practice; a paragraph or a question that has only moved does not count), each role judges the changes and its open findings only, together with statements whose source nobody could open in the round before. After a larger one, each role judges the complete package again and needs a new agent. For the reviewer `method`, the results of statements that have not changed since they were confirmed are filled in, and a sample of them is enough. The reviewer `learner` also does this if the note on the learner in `package.json` has changed. Reviews use much of the user's allowance, so solve everything that is open before you start a round, and keep the corrections small. For a look at the changes, the agent of the round before may go on, because it knows the package.

7. **Release.** When all three have approved, run `seal_package.py`. It repeats all calculations and writes the seal. The release is final: a later correction becomes a new version and goes through the review again.

Minor findings may stay open. Solve them together with other changes, or leave them with a reason, since every change needs another look, and each look finds new small points. After three approvals, change the package again only if a finding could lead to a wrong result in the learner's own work or stops somebody who meets the topic for the first time. Keep the others for the next version.

If a point is still disputed after the third round, describe both positions to the user in one sentence each and let them decide. Write their decision into `resolution`; a reviewer settles the finding in the next round.

## The section as a whole

Each reviewer sees one package and the cheat sheets around it. Contradictions between two explainers, the same example twice, or a method that everybody mentions and nobody explains only show when somebody reads the primers one after the other. `references/tree.md` says when a section is due for this. `scripts/section_brief.py` prepares the folder for one independent agent.

## Without separate agents

The package stays closed until three other conversations have reviewed it. Add `--zip` to `review_brief.py` and send the user the three ZIP files with this message to start each conversation:

```text
You are an independent reviewer. Unpack the attached file, read brief.md in it and carry it out completely. Your result is the finished report.json, which you send me as a file.
```

Ask for the three `report.json` files back, put each one into the folder of its reviewer, and go on with step 3. Reviewing your own text in the same conversation does not count.
