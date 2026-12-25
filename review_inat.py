import json,re
from review import sheets
from match_openverse import breeds,MIX,NRE,NICK
D=json.load(open("data/inat_raw.json"));have={p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))}
S=set(json.load(open("data/shortlist.json")));K=[]
for i,x in D.items():
    t=x["desc"]+" , "+" , ".join(x["tags"]);b=breeds(t);nk={tuple(NICK[k]) for k,p in NRE.items() if p.search(t)}
    pair=next(iter(nk)) if len(nk)==1 else tuple(b) if len(b)==2 and MIX.search(t) else None
    if not pair or not set(pair)<=S or " x ".join(sorted(pair)) in have: continue
    for ph in x["photos"][:3]:
        l=ph["lic"].upper().replace("CC-","CC ") if ph["lic"]!="cc0" else "CC0"
        K.append(dict(id=len(K),pair=" x ".join(sorted(pair)),thumb=ph["url"],desc=x["desc"][:400],ov=dict(id=f"inat-{ph['id']}",creator=x["who"],license=ph["lic"].replace("cc-",""),license_version="4.0" if ph["lic"]!="cc0" else "",license_url="https://creativecommons.org/publicdomain/zero/1.0/" if ph["lic"]=="cc0" else f"https://creativecommons.org/licenses/{ph['lic'][3:]}/4.0/",foreign_landing_url=x["uri"],url=ph["url"])))
json.dump(K,open("data/review_i.json","w"),indent=1,ensure_ascii=False)
for r in K: print(r["id"],r["pair"],"|",r["desc"][:260].replace("\n"," "))
sheets(K,"i",90)
