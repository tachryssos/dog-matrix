"""Second photos for mixes whose two mirrored squares currently repeat one photo. usage: review_seconds.py prefix"""
import json,sys
from review import sheets
pre=sys.argv[1];g=json.load(open("web/data/grid.json"));N=[b["name"] for b in g["breeds"]];C={}
for r,q,p in g["cells"]: C.setdefault(" x ".join(sorted((N[r],N[q]))),set()).add(p)
P=json.load(open("data/picks.json"));cnt={}
for p in P: cnt[p["pair"]]=cnt.get(p["pair"],0)+1
one={k for k,v in C.items() if len(v)==1 and cnt.get(k,0)<2};seen=set(json.load(open("data/reviewed_ids.json")));n={};K=[];used={p["source"] for p in P}|{p["source"] for p in g["photos"]}
for c in sorted(json.load(open("data/openverse_candidates.json")),key=lambda c:(c["pair"],-c["score"],-(c["width"] or 0))):
    if c["pair"] not in one or c["shelter"] or c["id"] in seen or c["score"]<3 or n.get(c["pair"],0)>=3 or c["foreign_landing_url"] in used: continue
    n[c["pair"]]=n.get(c["pair"],0)+1;K.append(dict(id=len(K),pair=c["pair"],thumb=c["thumbnail"],ov=c))
json.dump(K,open(f"data/review_{pre}.json","w"),indent=1,ensure_ascii=False);print("pairs",len(n))
if K: sheets(K,pre,75)
