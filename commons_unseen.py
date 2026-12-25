"""Unseen photos in Wikimedia's crossbreed categories, with descriptions. Slow, and waits as long as the server asks."""
import json,re,time,urllib.parse,urllib.request,urllib.error
F=set(json.load(open("data/commons_files.json")));OUT="data/commons_unseen.json";T0=time.time()
def get(**p):
    p.update(format="json",formatversion=2)
    while time.time()-T0<7200:
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=25));time.sleep(4);return r
        except urllib.error.HTTPError as e: w=int(e.headers.get("Retry-After") or 120)+5;print("wait",w,flush=True);time.sleep(w)
        except OSError: time.sleep(20)
    raise SystemExit("gave up")
seen={};new={};Q=[("Category:Dog crossbreeds",0),("Category:Mongrels",0),("Category:Mixed-breed dogs",0)]
while Q:
    c,d=Q.pop(0)
    if c in seen: continue
    seen[c]=1
    for x in get(action="query",list="categorymembers",cmtitle=c,cmlimit=500,cmtype="subcat|file").get("query",{}).get("categorymembers",[]):
        if x["ns"]==14 and d<3: Q.append((x["title"],d+1))
        elif x["ns"]==6 and x["title"][5:] not in F and re.search(r"\.(jpe?g|png|webp)$",x["title"],re.I): new.setdefault(x["title"],[]).append(c[9:])
print("categories",len(seen),"unseen photos",len(new),flush=True);A=[];L=list(new)
for i in range(0,len(L),50):
    for x in get(action="query",titles="|".join(L[i:i+50]),prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=640,iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|ImageDescription").get("query",{}).get("pages",[]):
        if "imageinfo" not in x: continue
        n=x["imageinfo"][0];m=n["extmetadata"] if isinstance(n["extmetadata"],dict) else {};m={k:re.sub("<[^>]+>"," ",str(v["value"])).strip() for k,v in m.items()}
        A.append(dict(file=x["title"][5:],cats=new.get(x["title"]),desc=m.get("ImageDescription",""),license=m.get("LicenseShortName"),license_url=m.get("LicenseUrl"),artist=m.get("Artist"),source=n["descriptionurl"],thumb=n.get("thumburl"),w=n["width"],h=n["height"]))
json.dump(A,open(OUT,"w"),indent=1,ensure_ascii=False);print("saved",len(A))
