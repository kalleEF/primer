"""Exact replacements in a file: edit(path, [(old, new), ...]). Stops if an old text does not occur exactly once."""
def edit(path, pairs, count=1):
    t = open(path, encoding="utf-8").read()
    bad = [(t.count(a), a[:110]) for a, b in pairs if t.count(a) != count]
    if bad:
        print("NOT FOUND ONCE in", path[-60:]); [print("  ", b) for b in bad]; raise SystemExit(1)
    for a, b in pairs: t = t.replace(a, b)
    open(path, "w", encoding="utf-8").write(t); print(path[-50:], len(pairs), "edits")
