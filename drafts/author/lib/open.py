"""Prints the findings of a package that are open (not settled): open.py FOLDER"""
import json, sys
r = json.load(open(sys.argv[1] + "/reviews.json"))
for f in r["findings"]:
    if f.get("settled"): continue
    print(f'\n=== {f["id"]} [{f["severity"]}] {f["reviewer"]} | {f.get("criterion")} | {f.get("part")} {f.get("place", "")}')
    for k in ("finding", "problem", "text", "reason", "suggestion", "remark", "resolution"):
        if f.get(k): print(f"  {k}: {f[k]}")
