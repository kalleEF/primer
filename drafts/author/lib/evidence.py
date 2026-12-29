"""For each statement: prints it with the best matching passage of each source, so that both can be compared by eye.
evidence.py PACKAGE MAP.json [ids...]   MAP: source id -> text file"""
import json,re,sys
from pathlib import Path
P=Path(sys.argv[1]); M=json.loads(Path(sys.argv[2]).read_text()); ids=set(sys.argv[3:])
c=json.load(open(P/"claims.json")); c=c if isinstance(c,list) else c["claims"]
STOP=set("the of a an and or in to for is are was were with by from on as at it its that this which than not be has have had their other each all more most who per cent there same only one two if can".split())
def words(t): return [w for w in re.findall(r"[a-z]+|\d[\d.,·−-]*\d|\d",t.lower()) if w not in STOP]
cache={}
def sentences(f):
    if f not in cache:
        t=Path(f).read_text(errors="ignore"); cache[f]=[s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\[(“])|\n+",t) if len(s.strip())>25]
    return cache[f]
for x in c:
    if ids and x["id"] not in ids: continue
    print(f"\n{x['id']} [{x['basis']}] {x['text']}")
    q=words(x["text"]); w={k:(3 if re.search(r"\d",k) else 1) for k in q}
    for y in x["support"]:
        f=M.get(y["source"])
        if not f: print("   ",y["source"],y["locator"],"-> no text"); continue
        S=sentences(f); best=sorted(range(len(S)),key=lambda i:-sum(w[k] for k in set(words(S[i])) if k in w)/(1+len(S[i])/900))[:1]
        print("   ",y["source"],y["locator"],"->"," || ".join(S[i][:300] for i in sorted(best)))
