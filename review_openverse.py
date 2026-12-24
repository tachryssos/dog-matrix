import json,sys
from review import sheets
from match_openverse import have
pre=sys.argv[1];seen=set(json.load(open("data/reviewed_ids.json"))) if __import__("os").path.exists("data/reviewed_ids.json") else set()
S=set(json.load(open("data/shortlist.json")));skip=have|{p["pair"] for p in json.load(open("data/picks.json"))}|set(sys.argv[2].split("|") if len(sys.argv)>2 else [])
C=[c for c in json.load(open("data/openverse_candidates.json")) if not c["shelter"] and c["pair"] not in skip and c["id"] not in seen and set(c["pair"].split(" x "))<=S]
C.sort(key=lambda c:(c["pair"],-c["score"],-(c["width"] or 0)));n={};K=[];who=set()
for c in C:
    k=(c["pair"],c["creator"],(c["title"] or "")[:12])
    if n.get(c["pair"],0)>=3 or k in who: continue
    who.add(k);n[c["pair"]]=n.get(c["pair"],0)+1;K.append(dict(id=len(K),pair=c["pair"],thumb=c["thumbnail"],ov=c))
json.dump(K,open(f"data/review_{pre}.json","w"),indent=1,ensure_ascii=False)
print('pairs in batch',len(n))
sheets(K,pre)
