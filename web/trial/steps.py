"""Writes all steps, solutions and checks of the practices into one file for the trial in the browser's R."""

import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "skill/primer-package/scripts"))
from practice_format import OWN_DATA, TASK, WORKED, read_sections, read_worksheet  # noqa: E402

result = []
for folder in sorted((root / "packages").iterdir()):
    practice = folder / "practice"
    if not practice.is_dir():
        continue
    sheet = read_worksheet((practice / "practice.Rmd").read_text(encoding="utf-8"))
    solutions = dict(read_sections((practice / "solutions.R").read_text(encoding="utf-8")))
    tasks = json.loads((practice / "tasks.json").read_text(encoding="utf-8"))
    kinds = {WORKED: "worked", TASK: "task", OWN_DATA: "own"}
    result.append(
        {
            "package": folder.name,
            "needs": tasks["packages"],
            "files": sorted(f"data/{path.name}" for path in (practice / "data").iterdir()),
            "steps": [
                {"label": step.label, "kind": kinds[step.kind], "code": solutions.get(step.label, step.code)}
                for step in sheet.steps
            ],
            "checks": {
                task["chunk"]: [
                    {key: check[key] for key in ("label", "value", "expected", "tolerance")}
                    for check in task["checks"]
                ]
                for task in tasks["tasks"]
            },
        }
    )
Path(sys.argv[1]).write_text(json.dumps(result), encoding="utf-8")
print({entry["package"]: len(entry["steps"]) for entry in result})
