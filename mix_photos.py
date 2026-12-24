# Up to 3 candidates per Wikimedia pair, with licence details and thumbnails for review
import json,re,os,time,urllib.request,urllib.error,urllib.parse,sys
FULL={"Labrador":"Labrador Retriever","German Shepherd":"German Shepherd Dog","Golden":"Golden Retriever","Husky":"Siberian Husky","Great Dane":"Great Dane","Malamute":"Alaskan Malamute","Eskimo":"American Eskimo Dog","AmStaff":"American Staffordshire Terrier","Staffie":"Staffordshire Bull Terrier","Dogo":"Dogo Argentino","Cattle Dog":"Australian Cattle Dog","Basset":"Basset Hound","Malinois":"Belgian Malinois","Bernese":"Bernese Mountain Dog","Bichon":"Bichon Frise","Cairn":"Cairn Terrier","Cavalier":"Cavalier King Charles Spaniel","Chow":"Chow Chow","Cocker":"Cocker Spaniel","Flat-Coated":"Flat-Coated Retriever","Wheaten":"Soft Coated Wheaten Terrier","Jack Russell":"Russell Terrier","Lhasa":"Lhasa Apso","Min Pin":"Miniature Pinscher","Schnauzer":"Miniature Schnauzer","Shar-Pei":"Chinese Shar-Pei","Sheltie":"Shetland Sheepdog","Corgi":"Pembroke Welsh Corgi","Yorkshire":"Yorkshire Terrier","Doberman":"Doberman Pinscher","West Highland":"West Highland White Terrier"}
names={b["name"] for b in json.load(open("data/breeds.json"))}
raw=json.load(open("data/commons_pairs.json"));C={};skip=set()
for k,fs in raw.items():
    p=[FULL.get(x,x) for x in k.split(" x ")]
    if not set(p)<=names: skip|=set(p)-names;continue
    w=[x.lower() for x in k.split(" x ")]
    fs=sorted(fs,key=lambda f:(-sum(x in f.lower() for x in w),"pupp" in f.lower() or "welp" in f.lower()))
    C[" x ".join(sorted(p))]=[f[5:] for f in fs[:3]]
OUT="data/mix_candidates.json"
if not os.path.exists(OUT):
    T=sorted({f for v in C.values() for f in v});I={}
    for i in range(0,len(T),50):
        p=dict(action="query",format="json",formatversion=2,titles="|".join("File:"+t for t in T[i:i+50]),prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=330,iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist")
        d=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php",data=urllib.parse.urlencode(p).encode(),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=30))
        for x in d["query"]["pages"]:
            if "imageinfo" in x:
                n=x["imageinfo"][0];m={k:re.sub("<[^>]+>","",str(v["value"])).strip() for k,v in n["extmetadata"].items()}
                I[x["title"][5:]]=dict(file=x["title"][5:],license=m.get("LicenseShortName"),license_url=m.get("LicenseUrl"),artist=m.get("Artist"),source=n["descriptionurl"],thumb=n["thumburl"],w=n["width"],h=n["height"])
        time.sleep(1)
    n=0;R=[]
    for k,v in sorted(C.items()):
        for f in v:
            if f in I: R.append(dict(id=n,pair=k,**I[f]));n+=1
    json.dump(R,open(OUT,"w"),indent=1,ensure_ascii=False)
R=json.load(open(OUT));print("pairs",len({r["pair"] for r in R}),"candidates",len(R),"skipped breeds",skip,flush=True);T0=time.time()
for r in R:
    f=f"data/mixthumbs/{r['id']}.jpg"
    if os.path.exists(f): continue
    if time.time()-T0>50: print("time cap, rerun");break
    try:
        body=urllib.request.urlopen(urllib.request.Request(r["thumb"],headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=10).read()
        open(f,"wb").write(body);time.sleep(.35)
    except urllib.error.HTTPError as e:
        w=int(e.headers.get("Retry-After") or 5);print(r["id"],e.code,w,flush=True)
        if e.code==429:
            if w>20: break
            time.sleep(w+1)
    except OSError as e: print(r["id"],"skipped:",e,flush=True)
print("have",len(os.listdir("data/mixthumbs")),"of",len(R),round(time.time()-T0),"s")
