"""Prints findings of a package: findings.py SHORT [from] [to] [serious]"""
import json, sys
names = json.load(open("/home/claude/work/v16/lib/names.json"))
r = json.load(open(f"/home/claude/work/v16/draft/{names[sys.argv[1]]}/reviews.json"))["findings"]
a, b = (int(x) for x in (sys.argv[2:4] if len(sys.argv) > 3 else (0, len(r))))
for i, f in enumerate(r[a:b], a):
    if "serious" in sys.argv and f["severity"] != "serious": continue
    print(f"[{i}] {f['id']} {f['severity']} {f['reviewer']} {f['artifact']}: {f['finding']}\n")
