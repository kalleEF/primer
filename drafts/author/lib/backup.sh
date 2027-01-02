#!/bin/bash
# Saves the drafts (not reviewed, never published) on the branch "drafts": packages and the files that build them
set -e
W=/home/claude/work/drafts-tree; V=/home/claude/work/v16
if [ ! -d $W ]; then cd /home/claude/primer; git worktree add -q -b drafts $W web-app 2>/dev/null || git worktree add -q $W drafts; fi
cd $W; mkdir -p drafts/packages drafts/author
rsync -a --delete --exclude '__pycache__' $V/draft/ drafts/packages/
for a in $V/p/*/; do n=$(basename $a); mkdir -p drafts/author/$n; rsync -a --include '*.py' --include '*.R' --include 'toy.html' --exclude '*' $a drafts/author/$n/; done
rsync -a --include '*.py' --include '*.sh' --exclude '*' $V/lib/ drafts/author/lib/
mkdir -p drafts/structure; cp $V/structure2/areas.py $V/structure2/goals.py $V/structure2/make_structure.py $V/structure2/structure_tail.md $V/structure2/structure.md drafts/structure/
cat > drafts/README.md <<'R'
# Drafts

Primers that are being written. Nobody has reviewed them yet, and they are not part of the application. After the review, they move to `packages/`.
R
git add drafts; git diff --cached --quiet || git commit -qm "${1:-Save the drafts}"; git push -q origin drafts 2>&1 | tail -1; git log --oneline | head -1
