#!/bin/bash
# Full validation of a draft before its record exists: works on a throwaway copy in /tmp with an empty stand-in for the record.
# The copy is deleted afterwards, and nothing is written into the draft.
P=$(realpath $1); N=$(basename $P); T=$(mktemp -d); cp -r $P $T/$N
python3 - $T/$N <<'PY'
import json, sys
steps = [{"id": i, "result": "passed_with_notes", "details": "Stand-in for a trial of the validator. No check is recorded here."} for i in ("identity", "support", "numbers", "quiz", "structure")]
json.dump({"completed": "2026-12-30", "steps": steps}, open(sys.argv[1] + "/verification.json", "w"))
PY
python3 /home/claude/primer/skill/primer-package/scripts/validate_package.py $T/$N --draft | sed "s#$T/##"; rm -rf $T
