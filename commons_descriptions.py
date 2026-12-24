import json,re,time,urllib.parse,urllib.request
F=json.load(open("data/commons_files.json"));used={f for k,v in json.load(open("data/commons_pairs.json")).items() if "Pit Bull" not in k for f in v}
T=[f for f,c in F.items() if f not in used];O={};t0=time.time()
for i in range(0,len(T),50):
    p=dict(action="query",format="json",formatversion=2,titles="|".join(T[i:i+50]),prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=330,iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|ImageDescription")
    for k in range(3):
        try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php",data=urllib.parse.urlencode(p).encode(),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=30));break
        except urllib.error.HTTPError as e: w=int(e.headers.get("Retry-After") or 5);print(e.code,w);time.sleep(min(w,30)+1)
    else: print("stopped at",i);break
    for x in d["query"]["pages"]:
        if "imageinfo" in x:
            n=x["imageinfo"][0];m=n["extmetadata"] if isinstance(n["extmetadata"],dict) else {};m={k:re.sub("<[^>]+>"," ",str(v["value"])).strip() for k,v in m.items()}
            O[x["title"][5:]]=dict(file=x["title"][5:],desc=m.get("ImageDescription",""),cats=F[x["title"]] if x["title"] in F else [],license=m.get("LicenseShortName"),license_url=m.get("LicenseUrl"),artist=m.get("Artist"),source=n["descriptionurl"],thumb=n.get("thumburl"),w=n["width"],h=n["height"])
    time.sleep(1)
json.dump(O,open("data/commons_unmatched.json","w"),indent=1,ensure_ascii=False)
from match_openverse import breeds,MIX,NRE,NICK,have
C=[]
for f,x in O.items():
    t=" ".join([f,x["desc"]]+x["cats"]);b=breeds(t);nk={NICK[n] for n,p in NRE.items() if p.search(t)}
    pair=next(iter(nk)) if len(nk)==1 else tuple(b) if len(b)==2 and MIX.search(t+" ".join(x["cats"]).replace("hybrids","hybrid")) else None
    if pair: C.append(dict(pair=" x ".join(sorted(pair)),**x))
json.dump(C,open("data/commons_extra.json","w"),indent=1,ensure_ascii=False)
new={c["pair"] for c in C}-have
print("described",len(O),"matched",len(C),"new pairs",len(new),"secs",round(time.time()-t0))
for c in C:
    if c["pair"] in new: print(c["pair"],"|",c["file"][:50],"|"," ".join(c["desc"].split())[:130])
