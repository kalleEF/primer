"""Writes the answers of the author to the findings: resolve(folder, [("F1 F18", "text"), ...]). Reports findings without an answer."""
import json
def resolve(folder, answers):
    path = folder + "/reviews.json"; r = json.load(open(path)); by = {f["id"]: f for f in r["findings"]}
    for ids, text in answers:
        for i in ids.split(): by[i]["resolution"] = text
    json.dump(r, open(path, "w"), ensure_ascii=False, indent=2); open(path, "a").write("\n")
    left = [i for i, f in by.items() if not f.get("resolution") and not f.get("settled")]
    print(folder.split("/")[-1], "answered", len(by) - len(left), "of", len(by), "| open:", " ".join(left))
