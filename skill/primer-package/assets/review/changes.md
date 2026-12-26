A reviewer in your role has judged the complete package in an earlier round. Little has changed since then. Your task is to judge the changes, so that the judgement also covers the current version. Do not work through the whole package again. This should be a short task.

1. Read `changes.diff`. A line with a minus was removed, a line with a plus was added. If the file is empty, only the answers in `earlier` are new (step 5).
2. Read every changed passage in its place in `package/`, together with the text around it.
3. Check it with the criteria of your role, which stand in `ratings` of `report.json`. Compare changed statements with their source, recalculate changed numbers, run changed code, and answer changed questions before you look at the key.
4. Look for other places that the change should have reached: the same number, term or statement in another part, in the quiz, in `tasks.json` or in `tutor.md`.
5. If `earlier` in `report.json` contains findings, decide on each of them. They can be the reason why the package was not approved.
6. State in `work`, for each changed file, what you checked and with which result.

The ratings and reasons of the earlier reviewer are already filled in. If a rating is still empty, the criterion or the part is new since then: judge it now. Correct a rating and its reason, upwards or downwards, if the changes alter them. Then decide about the approval of the current version. If you see that the change is larger than it seemed, or that something else is wrong, write a finding.
