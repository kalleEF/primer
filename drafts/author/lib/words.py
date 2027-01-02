"""Words of each section of an explainer: words.py PACKAGE"""
import re, sys
t = open(sys.argv[1] + "/explainer.md", encoding="utf-8").read()
t = re.sub(r":::formal.*?\n:::", "", t, flags=re.S)
for part in re.split(r"(?m)^(?=## )", t):
    if part.strip():
        words = re.sub(r"!\[.*?\]\(.*?\)", " ", part, flags=re.S); words = re.sub(r"\]\{[^}]*\}|\]\([^)]*\)|\{#[^}]*\}", " ", words)
        print(len(re.findall(r"[^\s|:\-*+#\[\]()]+", words)), part.splitlines()[0])
