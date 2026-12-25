import json,glob,re
from match_full import loose
from match_yfcc import scan
have={p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))};S={b["name"] for b in json.load(open("web/data/grid.json"))["breeds"]};seen=set(json.load(open("data/reviewed_ids.json")))
D={}
def walk(o):
    if isinstance(o,dict):
        if "foreign_landing_url" in o or ("title" in o and "tags" in o): D[o.get("id") or o.get("foreign_landing_url")]=o
        else: [walk(v) for v in o.values()]
    elif isinstance(o,list): [walk(v) for v in o]
for f in ["data/openverse_raw.json","data/openverse_raw2.json","data/openverse_phrases.json"]:
    d=json.load(open(f))
    if isinstance(d,dict):
        for k,v in d.items():
            if isinstance(v,dict): v.setdefault("id",k)
    walk(d)
print("openverse photos",len(D));c={};K=[]
for i,r in D.items():
    if i in seen or "nd" in (r.get("license") or ""): continue
    T=[t if isinstance(t,str) else t.get("name","") for t in r.get("tags") or []]
    for t in [r.get("title") or ""]+T:
        h=loose(t);s={p for p,_ in scan(t)}
        p=next(iter(s)) if len(s)==1 else h[0] if h else None
        if p and " x ".join(p) not in have and set(p)<=S:
            q=" x ".join(p);c[q]=c.get(q,0)+1
            if c[q]<4: K.append(dict(id=len(K),pair=q,ov=r));print(q,"|",t[:90],"|",(r.get("title") or "")[:60],"|",r.get("creator"))
            break
json.dump(K,open("data/review_lov.json","w"),ensure_ascii=False);print("pairs",len(c))
