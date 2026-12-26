"""Match only the newest Openverse search (raw3) to empty squares: title/tag wording, exact-phrase hits, then separate breed tags. Writes data/wide_raw3.json; every hit is viewed before use."""
import itertools,json,re
from match_wide import wide,S,NM,B,nm,GU
g=json.load(open("web/data/grid.json"));have={" x ".join(sorted((NM[r],NM[c]))) for r,c,_ in g["cells"]}|{p["pair"] for p in json.load(open("data/picks.json"))}
seen=set(json.load(open("data/reviewed_ids.json")));K=[]
for i,r in json.load(open("data/openverse_raw3.json")).items():
    if i in seen or "nd" in (r["license"] or ""): continue
    T=r["tags"];t0=r["title"] or "";why=None
    for t in [t0]+T:
        h=wide(t)
        if h: b,gu,ev=h[0],h[1],t;why="text";break
    if not why and r["ev"]:
        P={e[0] for e in r["ev"]}
        if len(P)==1: b=P.pop().split(" x ");gu=False;ev=r["ev"][0][1]+" | "+t0;why="phrase"
    if not why:
        a=" , ".join([t0]+T)
        if re.search(r"\b(mix|mixed|cross|crossbreed|mixedbreed|hybrid)\b",a,re.I):
            b=list(dict.fromkeys(nm(m.group(1)).rstrip("?") for m in B.finditer(a) if nm(m.group(1))));b=[x for x in b if not(x[0]=="*" and any(x[1:] in y.lower() for y in b if y!=x))]
            if 2<=len(b)<=3: gu=bool(GU.search(t0));ev=t0+" # "+", ".join(T);why="tags"
    if not why: continue
    e=[" x ".join(p) for p in itertools.combinations(sorted(x for x in b if x in S),2)];e=[p for p in e if p not in have]
    if e: K.append(dict(breeds=b,guess=gu,why=why,ev=" ".join(ev.split()),title=t0,id=i,creator=r["creator"],license=r["license"],license_version=r["license_version"],license_url=r["license_url"],page=r["foreign_landing_url"],img=None,ov=1,empty=e,tags=T))
json.dump(K,open("data/wide_raw3.json","w"),indent=1,ensure_ascii=False)
if __name__=="__main__":
    print(len(K),"photos; squares",len({p for k in K for p in k["empty"]}));n={}
    for k in sorted(K,key=lambda k:(k["why"],k["empty"])):
        q=(k["creator"],k["why"],tuple(k["breeds"]));n[q]=n.get(q,0)+1
        if n[q]<=2: print(k["why"],"?" if k["guess"] else "","+".join(k["breeds"]),"|",k["creator"],"|",k["title"][:60],"|",k["ev"][:170],"|",k["id"][:8])
