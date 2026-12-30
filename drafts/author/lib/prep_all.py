"""prep_all.py SHORT ...: prepares the review folders with all texts and notes of a package (map.json, plus notes on data and software)."""
import json, os, subprocess, sys
V = "/home/claude/work/v16"; names = json.load(open(V + "/lib/names.json")); S = V + "/notes/software/"
MORE = {"mso": ["social_diagnosis.txt", "diagnoza_package.txt"], "edu": ["social_diagnosis.txt", "diagnoza_package.txt"], "inc": ["social_diagnosis.txt", "diagnoza_package.txt"], "occ": ["social_diagnosis.txt", "diagnoza_package.txt", "digclass_package.txt"], "osp": ["social_diagnosis.txt", "diagnoza_package.txt", "digclass_package.txt"], "ses": ["social_diagnosis.txt", "diagnoza_package.txt", "iscogen_module.txt"], "sss": [], "mlm": ["ense_package.txt"], "mai": ["ense_package.txt", "nlme_lme.txt", "maihda_package.txt"]}
MORE.update(json.load(open(V + "/lib/more_texts.json")) if os.path.exists(V + "/lib/more_texts.json") else {})
for s in sys.argv[1:]:
    m = json.load(open(f"{V}/p/{s}/map.json")); base = f"{V}/p/{s}/"
    files = sorted({f if f.startswith("/") else base + f for f in m.values()}) + [S + f for f in MORE.get(s, [])]
    if s == "mso": files.append(V + "/notes/ilostat_isco.txt")
    if s == "sss" and os.path.exists(V + "/p/soc/texts/adler2000.txt"): files.append(V + "/p/soc/texts/adler2000.txt")
    r = subprocess.run(["bash", V + "/lib/prep.sh", s, names[s], *files], capture_output=True, text=True); print(s, r.stdout.strip()[-400:], r.stderr.strip()[-300:])
