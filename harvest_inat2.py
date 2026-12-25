"""iNaturalist again, by breed name and nickname instead of by mix word. 1 request a second. Resumable."""
import json,os,time,urllib.parse,urllib.request
from aliases import ALIAS,NICK
S=set(json.load(open("data/shortlist.json")));DN="data/inat_done.json"
A=json.load(open("data/inat_raw.json"));done=set(json.load(open(DN))) if os.path.exists(DN) else set();n0=len(A);t0=time.time()
Q=[a for b in S for a in ALIAS.get(b,[])]+["rottie","dobie","staffy","staffie","pittie","pitbull","heeler","aussie","gsd","alsatian","yorkie","chi","frenchie","jrt","schnauzer","sheltie","pom"]+[n for n,p in NICK.items() if len(n)>4 and set(p)<=S]
Q=[q for q in dict.fromkeys(Q) if q not in done];print("to do",len(Q),flush=True)
for q in Q:
    if time.time()-t0>2700: break
    try:
        for pg in (1,2,3):
            p=dict(taxon_name="Canis familiaris",photo_license="cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa",q=q,per_page=200,page=pg)
            d=json.load(urllib.request.urlopen(urllib.request.Request("https://api.inaturalist.org/v1/observations?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=15))
            for r in d["results"]:
                ph=[x for x in r["photos"] if x.get("license_code") and "nd" not in x["license_code"]]
                if ph: A[str(r["id"])]=dict(desc=r.get("description") or "",tags=r.get("tags") or [],who=r["user"].get("name") or r["user"]["login"],uri=r["uri"],photos=[dict(id=x["id"],lic=x["license_code"],url=x["url"].replace("square","large")) for x in ph])
            time.sleep(1)
            if pg*200>=d["total_results"]: break
        done.add(q)
    except Exception as e: print(q,e);time.sleep(5)
json.dump(A,open("data/inat_raw.json","w"),ensure_ascii=False);json.dump(sorted(done),open(DN,"w"))
print("observations",n0,"->",len(A),"| searches left",len(Q)-sum(q in done for q in Q))
