"""Writes structure.md for the reviewers from areas.py and goals.py."""
from areas import causal, regression
from goals import G
out = ["# Areas \"Causal inference\" and \"Regression modelling\": proposed structure", "",
"Marks: ✓ = released and in use. D = draft finished, not yet reviewed. O = overview primer. Everything else is a planned concept primer. \"Ability\" completes the sentence \"After this, I can ...\". `<-` names the primers that have to be completed first (a foundation whose idea is used all the way through). In brackets: primers that help and lock nothing.", ""]
all_ids = [p["id"] for a in (causal, regression) for s in a["sections"] for p in s["primers"]]
assert set(all_ids) == set(G), (set(all_ids) ^ set(G))
number = {}
for letter, a in (("C", causal), ("R", regression)):
    for i, s in enumerate(a["sections"], 1):
        k = 0
        for p in s["primers"]:
            if p.get("overview"): number[p["id"]] = f"{letter}{i} O"
            else: number[p["id"]] = f"{letter}{i}{'abcdefgh'[k]}"; k += 1
def name(i): return number.get(i, i + " (other area)")
for letter, a in (("C", causal), ("R", regression)):
    out += [f"# {a['title']}", "", a["description"], ""]
    for i, s in enumerate(a["sections"], 1):
        out += [f"## Section {letter}{i}: {s['title']}", f"Question: {s['question']}", "", "| No. | Primer | Ability | Goals (short) | <- |", "|:--|:--|:--|:--|:--|"]
        for p in s["primers"]:
            ability, goals = G[p["id"]]; mark = ""
            if ability == "RELEASED": mark, ability = " ✓", "see released.md"
            if ability == "DRAFT FINISHED": mark, ability = " D", "describe differences between places with an honest estimate for small ones"
            f = ", ".join(name(b) for b in p["builds_on"]) or "none"
            if p.get("after"): f += " (" + ", ".join(name(b) for b in p["after"]) + ")"
            out.append(f"| {number[p['id']]}{mark} | {p['title']} | {ability} | {goals} | {f} |")
        out.append("")
out += [open("structure_tail.md", encoding="utf-8").read().rstrip(), ""]
open("structure.md", "w", encoding="utf-8").write("\n".join(out)); print("structure.md", len("\n".join(out).split()), "words,", len(all_ids), "primers")
