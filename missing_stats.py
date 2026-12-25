"""Relaxed look at everything already collected: what names two breeds for an empty square but was rejected as too loose?"""
import json,re,html
from match_yfcc import rows,N,urllib
have={p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))};S={b["name"] for b in json.load(open("web/data/grid.json"))["breeds"]};seen=set(json.load(open("data/reviewed_ids.json")))
alt="|".join(re.escape(a).replace(r"\ ","[ -]?") for a in sorted(N,key=len,reverse=True));B=re.compile(rf"(?<![a-z])({alt})s?(?![a-z])",re.I);M=re.compile(r"\b(mix(ed)?|cross(ed|breed)?|half|part|hybrid|mutt)\b",re.I)
nm=lambda a:N.get(re.sub(r"[ -]+"," ",a.lower())) or N.get(re.sub(r"[ -]+","",a.lower()))
u=lambda s:html.unescape(re.sub(r"<[^>]+>"," ",urllib.parse.unquote_plus(s or "")));C={};O=[]
for r in rows():
    if "NoDerivs" in r["licensename"] or r["marker"]=="1" or "flickr-"+r["photoid"] in seen: continue
    t=u(r["title"])+" . "+u(r["description"])[:3000]
    if not M.search(t): continue
    for s in re.split(r"(?<=[.!?\n])\s",t): # one sentence, exactly two breeds plus a mix word
        if not M.search(s): continue
        b={nm(m) for m in B.findall(s)}-{None}
        if len(b)==2 and not any("*" in x or "?" in x for x in b) and b<=S:
            p=" x ".join(sorted(b))
            if p in have or C.get(p,0)>=3: break
            C[p]=C.get(p,0)+1;O.append(dict(pair=p,ev=" ".join(s.split())[:230],title=u(r["title"]),id="flickr-"+r["photoid"],creator=u(r["unickname"]),license_url=r["licenseurl"],page=r["pageurl"],img=r["downloadurl"]));break
json.dump(O,open("data/yfcc_loose.json","w"),indent=1,ensure_ascii=False);print("pairs",len(C),"photos",len(O))
for o in sorted(O,key=lambda o:o["pair"]): print(o["pair"],"|",o["ev"])
