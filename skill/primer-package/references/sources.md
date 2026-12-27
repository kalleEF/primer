# Sources

## What a package needs

| Kind | Type in `sources.json` | Role | Where to look |
| :-- | :-- | :-- | :-- |
| Textbook or handbook | `textbook`, `handbook` | Definitions, standard notation | Open handbooks of the World Bank, WHO or OECD, NCBI Bookshelf, textbooks the learner owns |
| Methods paper | `methods` | Reasoning, assumptions, limits | The original paper and the most cited later discussion |
| Teaching resource | `teaching`, `software` | Proven explanations, worked examples | Tutorial papers, university notes, documentation of R packages or Stata commands |
| Application | `application`, `policy` | Use in practice | Peer-reviewed studies, reports, guidelines, decisions |
| Data | `data` | Data of the R practice | See `r-practice.md` |

Each of the first four kinds has to be present with at least one source that was read. 8 to 20 sources in total are usual. A source earns its place by a role that no other source fills.

## Important sources

Set `key` to `true` for every source without which the package would not be trustworthy:

- the original paper of a method that the package teaches,
- a source behind each definition,
- the writing of each side of a disputed point,
- a source behind each answer key.

The validator checks the last three. The original paper needs your judgement: it is important unless a later text by the same author with the same reasoning was read in full, for example a handbook chapter or a commentary. In that case, list the original as further reading and say in `used_for` which text replaces it. The method reviewer checks this decision.

An important source has to be read in its full text, at least in the relevant parts. The learner cannot notice what an abstract leaves out. As long as one is missing, the package stays closed, and the app names the missing text with the sentence in `used_for`. Write this sentence for the learner: what the text is needed for, in words that make sense without the package. A package in which a definition, a position, or a statement of the explainer, the practice or an answer key rests on an abstract stays closed as well.

Mark a source as important because of its role. Taking the mark away to open a package would defeat its purpose. If the package can do without the source, remove the content that needs it.

## Order of work

1. **Start with one handbook chapter and read it completely.** It gives the notation and names the original papers.
2. **Look up every reference.** `check_refs.py --find "title words author"` returns the registered details. Identifiers written from recall are often wrong: in the first project, 5 of 14 were. Copy the DOI from the registry.
3. **Look for disagreement.** Comments and replies are linked in PubMed under "Comment in". Read both sides, then add at least one statement for each position.
4. **Confirm.** `check_refs.py sources.json --write` compares title, authors, year and position with the registry, reports retractions and corrections, and stores the result. A source that no registry confirms becomes `open`, and the package cannot be reviewed until this is solved. If a registry did not answer, the script names it; repeat the check later. Resolve each difference. For a web page without a DOI, open the page of the publisher, compare the details by hand, and enter `Publisher page` as the registry.

## Reading

Record in `read` what you have opened: `full_text`, `part`, `abstract` or `not_read`.

- **Open versions.** `check_refs.py` lists places where a free copy of an unread source may be found, for example the repository of a university. Open each one before you ask the learner for a text: drafts and accepted manuscripts are often complete. PubMed Central delivers complete articles through its E-utilities (`efetch.fcgi?db=pmc&id=...`), which is more reliable than a rendered page.
- **Versions differ.** Year, volume and pages come from the same version: an article that appeared online in one year and in a volume of the next has the year of the volume. Page numbers of a working paper do not match the published article. Name sections or equation numbers, and state the version if it is not the published one.
- **Numbers need the original.** A tool that summarises web pages is fine for orientation. Read figures from tables in the raw page or file, for example through a browser tool that returns the table itself.
- **Quote the source that says it.** If a paper reports a finding of another paper, open the other one or name both.
- **A pooled result is an average.** Say how many studies it contains, which groups are compared, what was held equal, and whether the studies differ strongly. Without this, a learner takes its interval for the range of the next study.

Keep the texts you have read in `texts/` in the work folder, named after the identifier of the source. The support check, the search for copied passages and the method reviewer need them again.

## Closed sources

Ask for the texts once and together, after you have looked for open versions. Give for each one the full reference with its link and say what it is needed for. Continue with the open sources in the meantime. What happens without a text:

- **An important source:** finish everything else, run a first review, deliver the closed package, and say which texts are missing. The app lists them with a request that the learner can copy. As soon as they arrive, read them, check every statement that rests on them, and start the next round of the review.
- **Any other source, and its abstract states the point clearly:** use it with `basis: abstract` in the real-world example. The app shows this to the learner.
- **A source that only deserves a mention:** list it with `read: not_read` as further reading.

## Copyright

Packages are public, the texts behind them are not. Four rules follow:

- **Texts of sources stay in the work folder.** They never enter the package, the repository or anything else that is published, also not as an excerpt, a scan or an attachment of an issue. This holds above all for texts behind a paywall that the learner has sent for the checks.
- **Own words.** Keep away from the sentence structure of the source as well. Use at most one short phrase per source as a quotation, in quotation marks. `check_style.py FOLDER --texts WORKFOLDER/texts` lists every passage that shares eight or more words in a row with a source.
- **Single numbers** from published tables are fine, with their place. Link to the original for the rest.
- **Figures** of others stay out. Draw your own.

## Disagreement

Where experts disagree, the package shows the positions side by side and explains what the disagreement is about, often a value judgement or an assumption that data cannot settle. Such statements have the kind `position`, name who holds the view, and rest on that side's own writing. Report the best argument of each side, and look for later replies and commentaries before you call the exchange complete. The package takes no side. It tells the learner which question to ask in order to choose.
