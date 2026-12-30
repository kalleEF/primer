"""Prints a quiz in full: showquiz.py PACKAGE [ids...]"""
import json, sys
q = json.load(open(sys.argv[1] + "/quiz.json"))
ids = set(sys.argv[2:])
for x in q["questions"]:
    if ids and x["id"] not in ids: continue
    head = {k: v for k, v in x.items() if k not in ("prompt", "options", "hints", "explanation", "slips", "criteria", "model_answer", "rubric")}
    print("\n" + x["id"], {k: v for k, v in head.items() if k != "id"})
    print("  P:", x["prompt"])
    for o in x.get("options", []): print("   ", o)
    for s in x.get("slips", []): print("    slip", s)
    for c in x.get("rubric", x.get("criteria", [])): print("    crit", c)
    if x.get("model_answer"): print("  M:", x["model_answer"])
    for h in x.get("hints", []): print("  H:", h)
    print("  E:", x.get("explanation"))
