
## The round before

A reviewer in your role has judged an earlier version. In `report.json`, `earlier` contains the findings that are still open, each with the answer of the author. `changes.diff` shows every change since that version, and `earlier-ratings.json` contains the ratings of that round.

1. For each entry of `earlier`, set `settled` to `true` if the problem is solved or if the author's reason convinces you. Otherwise set it to `false` and say in `comment` what is still missing.
2. Judge the complete current version. Read the changed passages closely and look for problems that the changes have caused. Rate anew; an earlier rating is only a reference point.
