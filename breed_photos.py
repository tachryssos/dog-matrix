import json,re,time,urllib.parse,urllib.request
from collections import Counter
from breeds import BREEDS
def api(host,**p):
    p.update(format="json",formatversion=2,action="query",maxlag=5)
    for i in range(3):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://{host}/w/api.php",data=urllib.parse.urlencode(p).encode(),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=20))
            if "error" not in d: time.sleep(1);return d["query"]
            w=5
        except urllib.error.HTTPError as e: w=int(e.headers.get("Retry-After") or 10);print("HTTP",e.code,"wait",w,flush=True)
        if w>40: break
        time.sleep(w)
    raise SystemExit("rate limited; rerun later")
chunks=lambda l:[l[i:i+50] for i in range(0,len(l),50)]
page={}
for c in chunks([b["wiki"] for b in BREEDS]):
    q=api("en.wikipedia.org",titles="|".join(c),redirects=1,prop="pageimages",piprop="name",pilicense="free",pilimit=50)
    m={x["from"]:x["to"] for k in("normalized","redirects") for x in q.get(k,[])}
    P={x["title"]:x for x in q["pages"]}
    for t in c:
        u=t
        while u in m:u=m[u]
        page[t]=(u,P.get(u,{}))
for b in BREEDS:
    u,p=page[b["wiki"]];b["article"]=u;b["missing"]=p.get("missing",False);b["file"]=p.get("pageimage","").replace("_"," ")
OVERRIDE=json.load(open("data/photo_overrides.json"))
for b in BREEDS: b["file"]=OVERRIDE.get(b["name"],b["file"])
info={}
for c in chunks(sorted({"File:"+b["file"] for b in BREEDS if b["file"]})):
    for p in api("commons.wikimedia.org",titles="|".join(c),prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=330,iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|Credit")["pages"]:
        if "imageinfo" in p: info[p["title"][5:]]=p["imageinfo"][0]
for b in BREEDS:
    i=info.get(b["file"])
    if i:
        m={k:re.sub("<[^>]+>","",str(v["value"])).strip() for k,v in i.get("extmetadata",{}).items()}
        b.update(license=m.get("LicenseShortName"),license_url=m.get("LicenseUrl"),artist=m.get("Artist"),source=i["descriptionurl"],thumb=i.get("thumburl"),url=i["url"],w=i["width"],h=i["height"])
CREDIT=json.load(open("data/credit_overrides.json"))
for b in BREEDS: b["artist"]=CREDIT.get(b["name"],b.get("artist"))
json.dump(BREEDS,open("data/breeds.json","w"),indent=1,ensure_ascii=False)
print("breeds",len(BREEDS),"with photo+license",sum(bool(b.get("license")) for b in BREEDS))
print("no page:",[b["name"] for b in BREEDS if b["missing"]]);print("no photo:",[b["name"] for b in BREEDS if not b.get("license") and not b["missing"]])
print("licenses",Counter(b.get("license") for b in BREEDS));print("small:",[(b["name"],b["w"],b["h"]) for b in BREEDS if b.get("w") and min(b["w"],b["h"])<400])
print("shared:",[(f,[b["name"] for b in BREEDS if b["file"]==f]) for f,n in Counter(b["file"] for b in BREEDS if b["file"]).items() if n>1])
