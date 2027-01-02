"""lesson_check.py PACKAGE: prints the places that the lessons 21 to 32 ask for. Nothing is changed."""
import json, re, sys
P = sys.argv[1].rstrip("/") + "/"
rmd = open(P + "practice/practice.Rmd", encoding="utf-8").read(); tasks = json.load(open(P + "practice/tasks.json"))["tasks"]; pack = json.load(open(P + "package.json"))
print("PREREQUISITES:", [p["term"] for p in pack["prerequisites"]])
g = rmd.find("{#grammar}"); f = rmd.find("```{r"); print("GRAMMAR before the first chunk:", 0 < g < f)
gram = rmd[g:rmd.find("\n## ", g + 5)] if g > 0 else ""
code = "\n".join(re.sub(r"#.*", "", c) for c in re.findall(r"```\{r[^\n]*\n(.*?)```", rmd, re.S)[:-1])
known = set("c mean sum library options fread round list data.table seq_len nrow unique max min length names paste paste0 levels factor cbind rbind plot points lines abline legend text set.seed sqrt exp log abs range table rep NULL function return print is.na sd var order sort head quantile replicate weighted.mean lm coef barplot axis par matplot colMeans rowSums anyNA stopifnot if".split())
used = sorted({m for m in re.findall(r"([A-Za-z_.][A-Za-z0-9_.]*)\(", code)} - known)
print("FUNCTIONS without a word in the section on the code:", [u for u in used if u + "(" not in gram and "`" + u not in gram])
print("OPERATORS:", [o for o in ("%/%", "%in%", "%like%", ":=", ".SD", ".N", "keyby", "i\\.") if re.search(re.escape(o) if o != "i\\." else r"\bi\.", code) and not re.search(re.escape(o) if o != "i\\." else r"\bi\.", gram)])
for t in tasks:
    for s in re.findall(r"[^.]*interval[^.]*\.[^.]{0,80}", t["explanation"]): print("  INTERVAL in", t["chunk"], "|", s.strip()[:260])
    print("  checks of", t["chunk"], ":", [c["label"] for c in t["checks"]])
sheet = open(P + "sheet.md", encoding="utf-8").read(); r = re.search(r"```r\n(.*?)```", sheet, re.S).group(1); print("SHEET", r.count("\n"), "lines; stopifnot:", "stopifnot" in r, "| longest", max(map(len, r.split("\n"))))
toy = open(P + "toy/index.html", encoding="utf-8").read(); m = re.search(r"const inWords = .*?;\n", toy, re.S); print("TOY inWords uses changes():", "changes(state" in m.group(0), "| hide:", len(re.findall(r"\bhide:", toy[toy.find("const EXPERIMENTS"):toy.find("const CHALLENGES")])))
for q in json.load(open(P + "quiz.json"))["questions"]:
    if re.search(r"\brow\b|ranking|explainer|practice", q["prompt"]): print("  QUIZ", q["id"], q["prompt"][:200])
d = json.load(open(P + "practice/data.json"))["files"]; print("DATA:", [[v["name"] for v in x["variables"]] for x in d])
