"""Prints the open findings of a package: open_findings.py SHORT [from] [to]. Open = not settled by its reviewer."""
import json, sys
names = json.load(open("/home/claude/work/v16/lib/names.json"))
r = [f for f in json.load(open(f"/home/claude/work/v16/draft/{names[sys.argv[1]]}/reviews.json"))["findings"] if not f.get("settled")]
a, b = (int(x) for x in (sys.argv[2:4] if len(sys.argv) > 3 else (0, len(r))))
print(len(r), "open")
for f in r[a:b]:
    print(f"{f['id']} {f['severity'].upper() if f['severity'] == 'serious' else f['severity']} {f['reviewer']} {f['artifact']}/{f['criterion']}: {f['finding']}" + (f"\n    EARLIER ANSWER: {f['resolution']}\n    COMMENT: {f.get('comment')}" if f.get("resolution") else "") + "\n")
