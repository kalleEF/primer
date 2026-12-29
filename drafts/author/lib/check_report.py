"""check_report.py SHORT ROLE: says whether the report of a reviewer in the newest round is complete. Changes nothing."""
import json, sys
from pathlib import Path
sys.path.insert(0, "/home/claude/primer/skill/primer-package/scripts")
from primer_format import content_checksum, read_files, read_json
from review_report import problems
from collect_reviews import read_report
NAMES = {"abs": "absolute-and-relative-inequality", "std": "age-standardisation", "kit": "kitagawa-decomposition", "oax": "oaxaca-blinder-decomposition", "dci": "decomposing-the-concentration-index"}
V = Path("/home/claude/work/v16")
short, role = sys.argv[1:3]
extra = V / "lib" / "names.json"
if extra.exists(): NAMES.update(json.loads(extra.read_text()))
folder = max((V / "p" / short / "review").glob("round-*"), key=lambda p: int(p.name.split("-")[1]))
round_ = json.loads((folder / "round.json").read_text())
files, _ = read_files(V / "draft" / NAMES[short])
data = {n: read_json(files[n].decode("utf-8")) for n in files if n.endswith(".json")}
reviews = data.get("reviews.json", {"findings": []})
known = [f for f in reviews["findings"] if f["reviewer"] == role and not f["settled"]]
report, reason = read_report(folder / role / "report.json")
wrong = [reason] if reason else list(problems(report, role, round_["content"], known, data, round_["changes_only"].get(role)))
print(f"{short} {role} {folder.name}: " + ("complete" if not wrong else f"{len(wrong)} problems"))
for text in wrong: print("  " + text)
