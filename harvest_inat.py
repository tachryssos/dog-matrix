"""Openly licensed iNaturalist dog observations whose text names a mix. No account needed; 1 request a second."""
import json,time,re,urllib.parse,urllib.request
A={};t0=time.time()
for w in["mix","mixed","cross","crossbreed","hybrid","half","doodle","poo","mestizo","cruza","cruce","mischling","croisé","mutt"]:
    for pg in range(1,6):
        if time.time()-t0>70: break
        p=dict(taxon_name="Canis familiaris",photo_license="cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa",q=w,per_page=200,page=pg)
        try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://api.inaturalist.org/v1/observations?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=30))
        except Exception as e: print(w,pg,e);break
        for r in d["results"]:
            ph=[x for x in r["photos"] if x.get("license_code") and "nd" not in x["license_code"]]
            if ph: A[r["id"]]=dict(desc=r.get("description") or "",tags=r.get("tags") or [],who=r["user"].get("name") or r["user"]["login"],uri=r["uri"],photos=[dict(id=x["id"],lic=x["license_code"],url=x["url"].replace("square","large")) for x in ph])
        time.sleep(1)
        if pg*200>=d["total_results"]: break
json.dump(A,open("data/inat_raw.json","w"),ensure_ascii=False);print("observations",len(A))
