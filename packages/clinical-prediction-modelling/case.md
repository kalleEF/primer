## Which score for the heart? {#question}

General practices in England estimate the risk of a heart attack or a stroke within ten years. It decides whom they offer a statin. Around 2010, two formulas competed. The older one came from the Framingham study in the United States and was adapted by NICE, which writes the guidelines of the National Health Service. The newer one, QRISK2, was developed from British records. [In February 2010, NICE withdrew its recommendation for Framingham and left the choice to health professionals.]{C35}

Which one would you choose, and what would you want to know?

[In an external validation, Gary Collins and Douglas Altman applied both formulas to the records of two million patients from 364 British practices, 1994 to 2008: QRISK2 at ages 30 to 84, Framingham at 35 to 74. 93,564 patients had a first heart attack, stroke or similar event.]{C34}

## Order {#order}

People aged 35 to 74, from Tables 4 and 5:

| | QRISK2-2011 | Framingham, NICE version |
| :-- | --: | --: |
| C statistic, men (95% interval) | [0.771 (0.769 to 0.773)]{C36} | [0.750 (0.747 to 0.752)]{C36} |
| C statistic, women | [0.802 (0.800 to 0.804)]{C36} | [0.776 (0.773 to 0.779)]{C36} |
| Men with a risk of 20% or more, per 1,000 | [110]{C37} | [206]{C37} |
| Women with a risk of 20% or more, per 1,000 | [48]{C37} | [63]{C37} |

:::check
What does 0.771 say about two men, one of whom will have an event? How large is the advantage of QRISK2? And does C explain why Framingham selects almost twice as many men?

+++

In 77 of 100 such pairs, the man with the event has the higher risk. With Framingham, it is 75, so the advantage is small.

C cannot explain the last rows. It uses ranks only, and the number of men above 20 per cent depends on the size of the risks.
:::

## Size {#size}

[In men, Framingham predicted about 5 percentage points too much, nearly the same at every age. In women, its risks rose with age in another way than the observed ones. QRISK2 agreed well with the observed risks, except in the tenth of people with the highest ones.]{C38} The guideline had set the threshold at 20 per cent.

:::check
Sketch the calibration plot of Framingham for men on paper: the diagonal, and the point for a predicted risk of 20 per cent. On which side does it lie? Which update do you try first, and would it help for women as well?

+++

The point lies below the diagonal, at about 15 per cent. The formula predicts too much at every age, so the average is wrong, and a new intercept is the update to try first. It moves all log odds by one step, so it multiplies all odds by one factor (15/85 divided by 20/80, about 0.71): 20 per cent becomes 15, but 10 becomes 7 and 30 becomes 23. A second plot has to show whether this fits low and high risks, too. In women, the error depends on age. No single step repairs that, so the effect of age has to be estimated again. Figure 1 of the open article shows the real plots.
:::

:::check
Table 5 also gives other thresholds for men. [From 15 per cent on, QRISK2 selects 191 per 1,000, and 27 of them had an event during the study. From 20 per cent on, Framingham selects 206, and 27 of them had an event.]{C50} What does this say about the practices that used Framingham?

+++

They worked with a threshold of about 15 per cent without knowing it, because their risks were 5 points too high. The guideline had weighed benefit and harm at 20 per cent, and the formula undid this decision.

The 27 are the events seen during the study, which lasted less than six years for half of the patients. So do not put them into the formula for the net benefit.
:::

## Use {#use}

[In men, at a threshold of 20 per cent, the net benefit of QRISK2 was 5 per 1,000 higher than that of Framingham. This is as good as finding five more cases without one more unneeded treatment.]{C39} A case counts as found if this person is offered a statin. [In women, the net benefit of QRISK2 was 2 per 1,000 higher than with no formula at all. At this threshold, the authors conclude, Framingham had no clinical benefit in men or women.]{C39}

:::check
At 20 per cent, how many unneeded treatments count as much as one case that is found? Express the five cases in this way.

+++

The odds of the threshold are 0.2 / 0.8 = 1/4, so four unneeded treatments count as much as one case. Five cases are worth 20 unneeded treatments avoided.
:::

[The authors conclude that Framingham should be adapted to the British population before further use.]{C51}

## What the institute decided {#decision}

[In July 2014, NICE recommended QRISK2 and lowered the threshold for a statin from 20 to 10 per cent.]{C41} [It judged statins to be safe and effective at this risk as well, and cost-effective since their price had fallen.]{C42}

[For the choice of the score, the full guideline cites the test by Collins and Altman: the risks of QRISK2 fitted better, while those of Framingham were about 5 points too high. Collins had been co-opted to the group that wrote it.]{C57}

The lower threshold was disputed. [In June 2014, nine doctors and researchers, among them the president of the Royal College of Physicians, had asked NICE to wait. They feared that five million healthy people would become patients, and that side effects were not known well enough.]{C53}

:::check
Did the threshold fall because the formula had improved?

+++

A formula says who stands above a threshold. The threshold expresses how benefit and harm are weighed. At 20 per cent, one accepts four unneeded treatments for one person who would have an event, at 10 per cent nine. Whether this is reasonable depends on effect, harm and price of the drug. On this, NICE and its critics disagreed, and no validation of a formula can settle it.
:::

[In May 2023, NICE replaced QRISK2 by QRISK3 for people aged 25 to 84 and kept the 10 per cent. Below it, a statin remains possible if an informed person wants one, or if the score may be too low.]{C43}

:::check
The institute chose a newly developed formula and no updated Framingham. What speaks for each way?

+++

For a new formula: the records of very many British patients, and [predictors that Framingham lacks, such as the [deprivation of the area](primer:area-deprivation) and renal disease]{C52}. They matter if a score should not overlook people in poor areas. For an update: the order was almost as good. In men, a new average would probably have repaired much of the error, and a second plot would have had to show it. In women, the effect of age would have had to be estimated again.
:::

Go back to your first choice. Which of your questions did the article answer, and which not?

## What stays open {#open}

- **Missing values.** [The ratio of total to HDL cholesterol was unknown for 78 per cent of the patients and had to be imputed.]{C40}
- **Follow-up.** [Half of the patients were observed for less than 5.75 years, and 14 per cent for ten years or more.]{C40} The method allows for this, but the risks of later years rest on a minority.
- **Treatment.** [Patients who took statins at the start were left out.]{C40} Others will have started later. If this prevented events, every formula would seem to predict too much.
- **Other places.** [The European SCORE2 was recalibrated to four regions. In a country with low risk, a certain man of 50 who smokes has a ten-year risk of 5.9 per cent, in one with very high risk 14.0.]{C44}
