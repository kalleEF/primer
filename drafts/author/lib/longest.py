"""Choice questions: lengths of the options, and whether the right one is the longest. longest.py QUIZ.json ..."""
import json, sys
for f in sys.argv[1:]:
    q = json.load(open(f))["questions"]; n = 0; bad = []
    for x in q:
        if x["type"] != "choice": continue
        n += 1; right = [len(o["text"]) for o in x["options"] if o["correct"]]; wrong = [len(o["text"]) for o in x["options"] if not o["correct"]]
        if max(right) > max(wrong): bad.append(f'{x["id"]} {max(right)}>{max(wrong)}')
    print(f.split("/")[-2], f"{len(bad)} of {n} with the right option as the longest:", ", ".join(bad))
