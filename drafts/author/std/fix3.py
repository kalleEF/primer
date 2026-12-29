import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
from resolve import resolve
D = "/home/claude/work/v16/draft/age-standardisation"; P = "/home/claude/work/v16/p/std/"
edit(D + "/explainer.md", [
 ("\n\nHere, $n = \\sum n_i$ is the number of all people. Both are weighted averages of the same rates and differ in the weights alone. The ratio of the section \"When rates at each age are missing\" uses rates $r_i$ from outside: $\\text{SMR} = \\sum d_i / \\sum n_i r_i$.\n", "\n\nHere, $n = \\sum n_i$ is the number of all people. Both are weighted averages of the same rates and differ in the weights alone.\n"),
 ("You compare the deaths of people without a home in Hamburg, Munich and Berlin. Most of them are between 30 and 60 years old. Which standard do you take", "An invented example: you compare the deaths of people without a home in three cities. Most of them are between 30 and 60 years old. Which standard do you take"),
 ("allows a comparison with other German reports, but it gives", "allows a comparison with other reports, but it gives"),
 (''':::example The two towns with 10,000 residents each
In the university town, 18 of 9,000 younger and 50 of 1,000 older residents die, at the seaside 7 of 7,000 and 135 of 3,000. With the standard of 80 and 20 per cent:

- University town: SE = $\\sqrt{0.8^2 \\times 18/9000^2 + 0.2^2 \\times 50/1000^2}$ = 0.00146, or 1.46 deaths per 1,000. Seaside: 0.83.
- Difference: 11.6 − 9.8 = 1.8. The squared standard errors add up, $\\sqrt{1.46^2 + 0.83^2}$ = 1.68, so the 95 per cent interval is 1.8 ± 1.96 × 1.68, from −1.5 to 5.1.
- Ratio: 1.18. On the logarithmic scale, the squared *relative* errors add up: $\\sqrt{(1.46/11.6)^2 + (0.83/9.8)^2}$ = 0.152. The limits are 1.18 divided by and multiplied with exp(1.96 × 0.152) = 1.35, from 0.88 to 1.60.
''', ''':::example The two towns with 20,000 residents each
In the university town, 36 of 18,000 younger and 100 of 2,000 older residents die, at the seaside 14 of 14,000 and 270 of 6,000. With the standard of 80 and 20 per cent:

- University town: SE = $\\sqrt{0.8^2 \\times 36/18000^2 + 0.2^2 \\times 100/2000^2}$ = 0.00103, or 1.03 deaths per 1,000. Seaside: 0.59.
- Difference: 11.6 − 9.8 = 1.8. The squared standard errors add up, $\\sqrt{1.03^2 + 0.59^2}$ = 1.19, so the 95 per cent interval is 1.8 ± 1.96 × 1.19, from −0.5 to 4.1.
- Ratio: 1.18. On the logarithmic scale, the squared *relative* errors add up: $\\sqrt{(1.03/11.6)^2 + (0.59/9.8)^2}$ = 0.107. The limits are 1.18 divided by and multiplied with exp(1.96 × 0.107) = 1.23, from 0.96 to 1.46.
'''),
 ("Divided by 11.6, they give 0.72 to 2.13.\n:::\n", '''Divided by 11.6, they give 0.72 to 2.13.
:::

:::formal The SMR as a formula
With the villagers $n_i$ at each age, their deaths $d_i$, and the rates $r_i$ of the country:

$$\\text{SMR} = \\frac{\\sum d_i}{\\sum n_i\\,r_i}$$

The sum above the line is the total number of deaths, so the deaths at each age need not be known.
:::
'''),
 ("[Ikhan Kim and colleagues (2020) report both sides: some authors hold that comparisons of SMRs are robust enough, others ask for the direct way.]{C22}", "[Ikhan Kim and colleagues (2020) report both sides. Some authors see no serious problem in practice, one of them as long as the ages do not differ much. Others ask for the direct way.]{C22}"),
])
edit(D + "/case.md", [
 ("The crude rate is low because few of them are old.", "The crude rate is low because few of them are 75 or older."),
 ('''With the Australian ages, the interval of the difference was 374 to 497 at first and 303 to 382 later. So the fall by 93 deaths has an interval from about 20 to 166, calculated with the steps of the explainer. The absolute gap has shrunk, and the relative one has nearly stayed. If both standards lead to the same conclusion, a report can say so in one sentence, and this makes it stronger.
''', '''The absolute gap has shrunk, and the relative one has nearly stayed. If both standards lead to the same conclusion, a report can say so in one sentence, and this makes it stronger.

:::check
Could the fall by 93 deaths, from 436 to 343, be chance? The article gives the intervals 374 to 497 for 2001 and 303 to 382 for 2016. A 95 per cent interval is 3.92 standard errors wide.
+++
The standard errors are (497 − 374) ÷ 3.92 = 31.4 and (382 − 303) ÷ 3.92 = 20.2. Their squares add up: √(31.4² + 20.2²) = 37.3. The interval of the fall is 93 ± 1.96 × 37.3, from about 20 to 166 deaths. It does not contain 0, so chance alone hardly explains the fall. This way works for every published interval of a difference or a rate.
:::
'''),
])
edit(D + "/practice/practice.Rmd", [
 ("# axis, equal steps are equal factors. axis() writes round values.\nmatplot(", "# axis, equal steps are equal factors. par() makes room on the left, axis() writes round values.\npar(mar = c(4.5, 6, 1, 1))\nmatplot("),
 ("  col = \"black\", log = \"y\", yaxt = \"n\", xlab = \"Age group (first year)\",\n  ylab = \"Deaths per 100,000\")\n", "  col = \"black\", log = \"y\", yaxt = \"n\", xlab = \"Age group (first year)\", ylab = \"\")\ntitle(ylab = \"Deaths per 100,000\", line = 4.5)\n"),
 ("c(observed = observed, expected = expected, SMR = observed / expected)\n```\n\nWith the rates of 1969", "data.table(observed, expected, SMR = observed / expected)\n```\n\nWith the rates of 1969"),
])
edit(D + "/sheet.md", [
 ("rates[, `:=`(ratio_lower = ratio / f, ratio_upper = ratio * f)][]\n", "rates[-1, `:=`(ratio_lower = ratio / f, ratio_upper = ratio * f)][]\n"),
 ("# Ratio to the first group\n", "# Ratio to the first group, which has no interval itself\n"),
])
edit(D + "/tutor.md", [
 ("In the university town, only 1,000 residents are 65 or older, but in the standard this group counts for 20 per cent. Its 50 deaths carry almost the whole uncertainty of the rate.", "In the university town, only 2,000 of 20,000 residents are 65 or older, but in the standard this group counts for 20 per cent. Its 100 deaths carry almost the whole uncertainty of the rate."),
 ("Experiments: 1. The same ages: crude 6.8 and 14.2 (ratio 0.48), standardised 11.6 and 9.8 (1.18).", "Experiments: 1. Where does the ratio land? Two other towns with 3 and 40 against 2 and 36 deaths per 1,000: crude 8.6 and 13.9 (ratio 0.62), standardised 14.1 and 12.2 (1.16). This lies close to the 1.11 of the older residents and far from the 1.50 of the younger ones, because most deaths happen from 65 on."),
])
edit(D + "/package.json", [('''    {
      "term": "R with data.table (for the practice)",''', '''    {
      "term": "Logarithm and exponential function",
      "explanation": "The logarithm turns factors into steps: doubling and halving are equally far from no change, once upwards and once downwards. The exponential function exp() leads back. Intervals of ratios are calculated this way."
    },
    {
      "term": "R with data.table (for the practice)",''')])
t = open(P + "toy.html").read()
for a, b, n in [('before: { now: { ...HILLS, same: 0 }, labels: ["Own ages"] }', 'before: { now: { ...HILLS, same: 0 }, labels: ["Towns"] }', 1), ('after: { now: { ...HILLS, same: 1 }, labels: ["Same ages"] }', 'after: { now: { ...HILLS, same: 1 }, labels: ["Towns"] }', 1),
                ('labels: ["Young"] }', 'labels: ["Standard with 10%"] }', 1), ('labels: ["Older", "Young"] }', 'labels: ["Standard with 30%", "Standard with 10%"] }', 1),
                ('before: { now: { ...DOUBLE, same: 0 }, labels: ["Own ages"] }', 'before: { now: { ...DOUBLE, same: 0 }, labels: ["Towns"] }', 1), ('after: { now: { ...DOUBLE, same: 1 }, labels: ["Same ages"] }', 'after: { now: { ...DOUBLE, same: 1 }, labels: ["Towns"] }', 1)]:
    assert t.count(a) == n, a; t = t.replace(a, b)
open(P + "toy.html", "w").write(t)
edit(P + "build.py", [
 ('[("Country X has more residents of 65 and older.", True, "Yes. Cancer deaths are more frequent at higher ages, so a country with many older people has a higher average."),', '[("Country X has a larger share of older people.", True, "Yes. Cancer deaths are more frequent at higher ages, so a country in which more of 100 people are older has a higher average."),'),
 ('("Country X has a larger number of residents.", False,', '("Country X has a larger number of residents, so more of them die.", False,'),
 ("the weights must differ: country X has more people at the ages with high rates.", "the weights must differ: a larger share of the people of country X is at the ages with high rates."),
 ("Which difficulty will he meet, what does the indirect method need instead", "Which difficulty does this bring, what does the indirect method need instead"),
 ('"You change from a young to an old standard population. What happens for sure?"', '"You standardise the death rates of European countries from all causes together. Then you change from a younger to an older standard population. What happens for sure?"'),
 ('("All standardised death rates rise.", True, "Yes. Old ages have high death rates, and they now count more."),', '("All of these rates rise.", True, "Yes. From childhood on, death rates rise with age, and the higher ages now count more."),'),
 ('"Death rates rise with age, so more weight for old ages raises every average. The ratio', '"From childhood on, death rates from all causes rise with age, so more weight for higher ages raises every average. For a cause that is most frequent among babies, it would be the other way round. The ratio'),
 ("According to Kim and Lim, Gustafson and also Court and Cheng see no serious problem for practical purposes, while others ask for directly standardised figures.", "As Kim and colleagues report, Gustafson saw no serious problem for practical purposes, although he presumed that the age structures do not differ markedly. Court and Cheng call the results robust. Others ask for directly standardised figures."),
])
