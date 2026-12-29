#!/bin/bash
# prep.sh SHORT PACKAGE TEXTFILES...  prepares the review folders of one package (work folder p/SHORT/review)
a=$1; f=$2; shift 2; V=/home/claude/work/v16; P=/home/claude/primer; R=$V/p/$a/rt; rm -rf $R; mkdir -p $R $V/all
for d in $P/packages/*/; do ln -sfn ${d%/} $V/all/$(basename $d); done; rm -f $V/all/*; for d in $P/packages/*/; do ln -sfn ${d%/} $V/all/$(basename $d); done; for d in $V/draft/*/; do case " $SKIP " in *" $(basename $d) "*) continue;; esac; [ -f $d/package.json ] && ln -sfn ${d%/} $V/all/$(basename $d); done
rm -f $V/all/tree.json $V/all/terms.json; cp $P/packages/terms.json $V/all/; python3 - <<Q
import json,os
t=json.load(open("$P/packages/tree.json")); t["next"]=[x for x in t["next"] if not os.path.exists("$V/all/"+x+"/package.json")]; json.dump(t,open("$V/all/tree.json","w"),ensure_ascii=False,indent=2)
Q
for t in "$@"; do cp $t $R/; done
{ echo "What the files are:"; for t in $R/*.txt; do [ $(basename $t) = README.txt ] && continue; case "$(head -1 $t)" in NOTES*) echo "$(basename $t): notes of the author on a source that was read through a tool. The address stands in the file.";; *) echo "$(basename $t): text of the open article: $(head -1 $t | sed 's/^TITLE: //' | cut -c1-160)";; esac; done; } > $R/README.txt
python3 $P/skill/primer-package/scripts/review_brief.py $V/draft/$f $V/p/$a/review --texts $R --results /tmp/out/$f --wishes $V/wishes.md --packages $V/all 2>&1 | tail -3
