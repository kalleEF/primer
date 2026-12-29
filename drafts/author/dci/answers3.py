import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from resolve import resolve
D = "/home/claude/work/v16/draft/decomposing-the-concentration-index"
resolve(D, [
 ("F43", "The section on the calculation says which version is used, what stays the same in the others and when this fails, and points to the real-world example. The section on the meaning adds the strict view of Kessels and Erreygers with a statement of its own (C23)."),
 ("F57", "The working paper of the three authors from 2001 was read in part (summary and the section on the method). It is a key source now, supports C2 and C3 and stands on the sheet. The article of 2003 stays listed as not read. S6 is marked as key. On the basis: the format separates full text, abstract and own calculation. The excerpts come from the full texts, so the basis stays, and `read: part` with the open points says that only parts were read."),
 ("F58", "The experiment speaks of \"what goes along with much pain\", the explainer of \"3.6 of the 10 points belong to low education\". The licence line names the condition not to distort the content, the date of the public file, the date of the copy and the INE."),
 ("F59 F65 F70 F79", "All four places now describe an even spread: the section on signs (with another example), the feedback of Q4, the notes for the tutor and the model sentences of the task. The sentence for a report names all six characteristics, gives the interval (59 to 104) and says that the index would be -0.113 in place of -0.085. I recalculated both numbers and the -0.125 for people born in Spain alone. The notes for the tutor explain the difference."),
 ("F60 F80", "The lines give one number for each variable, in units of the index and in per cent, so \"You get\", the lines and \"Reading the result\" fit together. The model text says \"new samples of people, or of the primary units of the survey\"."),
 ("F61 F73", "The three models stand in a list with half a sentence on each. C5 and the text no longer give the rule without its condition. I repeated your calculation: with points for an average person, education gets 45.2, 42.9 or 40.8 per cent, depending on the level left out, and 42.3 with averaged points, whatever is left out (new statement C22). The real-world example says that its authors do not name the way."),
 ("F62 F83", "The section begins with \"A characteristic can only make up a part of the inequality if two things are true. It has to go along with pain, and it has to be spread unequally over the incomes.\" The other sentence says that the regression describes health only."),
 ("F63 F69", "The real-world example names Wagstaff's version and links the section on the versions in the primer on the concentration index."),
 ("F64", "The section on the code explains %like%. The function in the script for own data is called parts_of()."),
 ("F66", "The last task begins with the contribution of being born abroad from its ingredients, which decompose() then checks. The task belongs to G1."),
 ("F67", "The text uses the numbers for inactivity (42 per cent, 37 to 47). The example for the minus sign is another one: adults under 30 with less pain and lower incomes."),
 ("F68", "Both drawings now have the same direction. A rectangle hangs down from zero if its own index is negative, and the introduction says so."),
 ("F71", "The text says that the largest share belongs to a condition that is close to income. The later section names the WHO handbook, because the report itself was not read."),
 ("F72", "The text and Q6 say that the summary counts only the first row, and that the discussion mentions the oldest group. C4 names the discussion as a place."),
 ("F74", "The point says \"all children born in Sweden in 1991\", and that the row on the origin of the parents says nothing about children who came later."),
 ("F75", "The explainer and Q11 say that education may also change incomes."),
 ("F76", "The preparation says that incomes were rounded to whole euros and weights to one decimal."),
 ("F77", "The answer names two things that go along with the flat pattern in the file: age (47 against 45 years) and being born abroad (45 against 56 per cent with an illness). The guess on the question of the survey is gone. The notes for the tutor give the parts of the own index: 0.013 for age and 0.009 for being born abroad."),
 ("F78", "A new step compares women and men with new samples from both groups: the contribution of education differs by about 0, with limits of -0.017 and 0.019. The step for own data explains how to do the same with two groups."),
 ("F81", "The first comment of the sheet and the step for own data say that a low value means worse off, and both stop if the outcome has values below 0."),
 ("F82", "A new statement (C24) says that this regression does not need the fixed ranking and describes changes of the index itself, with the pages of the working paper. The explainer and the sheet link to it."),
])
