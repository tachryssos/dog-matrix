"""usage: review_yfcc.py prefix [matches.json]"""
import json,re,sys
from review import sheets
pre=sys.argv[1];M=json.load(open(sys.argv[2] if len(sys.argv)>2 else "data/yfcc_matches.json"));seen=set(json.load(open("data/reviewed_ids.json")))
have={p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))};S=set(json.load(open("data/shortlist.json")))
n={};K=[];LIC=re.compile(r"/licenses/([a-z-]+)/([\d.]+)/|publicdomain/(zero|mark)")
for k in sorted(M,key=lambda k:(k["pair"],k["ev"].startswith("nick"))):
    m=LIC.search(k["license_url"])
    if k["pair"] in have or not set(k["pair"].split(" x "))<=S or k["id"] in seen or n.get(k["pair"],0)>=4 or not m or "nd" in (m.group(1) or "").split("-"): continue
    n[k["pair"]]=n.get(k["pair"],0)+1;img=k["img"].replace("http://farm","https://farm").replace("http://","https://")
    img=re.sub(r"https://farm\d+\.staticflickr\.com","https://live.staticflickr.com",img)
    K.append(dict(id=len(K),pair=k["pair"],thumb=img,ev=k["ev"],ov=dict(id=k["id"],creator=k["creator"],license=m.group(1) or {"zero":"cc0","mark":"pdm"}[m.group(3)],license_version=m.group(2) or "",license_url=k["license_url"].replace("http:","https:"),foreign_landing_url=k["page"].replace("http:","https:"),url=img)))
json.dump(K,open(f"data/review_{pre}.json","w"),indent=1,ensure_ascii=False);print("pairs",len(n))
for r in K: print(r["id"],r["pair"],"|",r["ev"][:170])
if K: sheets(K,pre,60)
