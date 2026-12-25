"""Everything found for still-empty squares, shelter photos included. usage: review_all.py prefix"""
import json,os,sys
from review import sheets
pre=sys.argv[1];S=set(json.load(open("data/shortlist.json")));seen=set(json.load(open("data/reviewed_ids.json")))
have={p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))}
C=[dict(c,ev="") for c in json.load(open("data/openverse_candidates.json"))]
for i,x in json.load(open("data/openverse_phrases.json")).items():
    P={e[0] for e in x["ev"]}
    if len(P)==1: C.append(dict(x,id=i,pair=P.pop(),score=4.5,ev=x["ev"][0][1]))
B={i for v in json.load(open('data/openverse_border.json')).values() for i in v} # really Border Collies
C=[c for c in C if not(c['id'] in B and 'Collie' in c['pair'].split(' x '))]
n={};K=[];ids=set();who=set()
for c in sorted(C,key=lambda c:(c["pair"],-c["score"],-(c["width"] or 0))):
    k=(c["pair"],c["creator"],(c["title"] or "")[:12])
    if c["pair"] in have or not set(c["pair"].split(" x "))<=S or c["id"] in seen|ids or k in who or n.get(c["pair"],0)>=4: continue
    ids.add(c["id"]);who.add(k);n[c["pair"]]=n.get(c["pair"],0)+1;K.append(dict(id=len(K),pair=c["pair"],thumb=c["thumbnail"],ov=c))
json.dump(K,open(f"data/review_{pre}.json","w"),indent=1,ensure_ascii=False);print("pairs",len(n))
for r in K: print(r["id"],r["pair"],"|",r["ov"]["score"],r["ov"]["ev"],"|",(r["ov"]["title"] or "")[:55],"|",r["ov"]["creator"])
if K: sheets(K,pre,55)
