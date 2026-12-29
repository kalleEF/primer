import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from resolve import resolve
D = "/home/claude/work/v16/draft/oaxaca-blinder-decomposition"
resolve(D, [
 ("F30", "The text names Chyderiotis and colleagues (2020) in the sentence itself. My first answer said that the primer on causal questions is linked. This was wrong: a link needs an existing package, and that primer is not written yet. The text now gives its full title, \"Causal questions in social epidemiology\", and the link follows with the version that comes out together with that primer."),
 ("F43", "The answer now takes both points up. It says that the row is a product of a difference and a coefficient, that the article shows the education of the unemployed for women and men together, and what the minus sign means if women alone do not differ from this. That the text of the article says the opposite stands there as well, with the advice to trust the arithmetic of the table."),
 ("F46", "The three values were calculated again with second_route.R and stored with seven digits: 1.8233482, 0.1658980 and 0.1696037. The slip in the first task was recalculated too (1.320208). The tolerance of the first check is now 0.005."),
 ("F53", "The lines add up the columns of each variable, so there is one row with an interval per variable, in the order of the names in x. I tested them with education in three categories: 0.034 (-0.016 to 0.081)."),
 ("F54", "The sentence says what log odds are and shows the way back: exp(0.286) / (1 + exp(0.286)) = 0.57."),
 ("F55", "The text gives the title of the primer. The link follows as soon as that package exists, since the format refuses links to primers that are not there yet."),
 ("F56 F58", "The text says 45 minutes, and package.json says 46."),
 ("F57", "You are right about merge(). split_gap() now compares the terms of both sides and stops with the message \"A category is missing in one of the groups\". The note for the tutor describes this message."),
 ("F59", "The check asks for 2,200 euros, the average of both groups. The rows are then +4.0 and 0, so the last sentence is right."),
 ("F60", "Text and statement now say \"at most 172, and fewer after people with missing answers were left out\"."),
 ("F61", "The section on the data, data.json and the open points name both values as assumptions of the author. I repeated your calculation: with 275 euros for the lowest bracket, income gets 0.253 and the composition part 0.376."),
 ("F62", "The text keeps cannabis with its share and says that the place of money is uncertain, because its intervals contain 0. A new statement (C24) holds both intervals from Table 3."),
 ("F63", "The licence line names both conditions, the date of the public file and the date of the copy."),
])
