"""Photos used on Wikipedia's crossbreed list and the articles it links to, in several languages."""
import json,re,time,urllib.parse,urllib.request,urllib.error
def api(l,**p):
    p.update(format="json",formatversion=2)
    for k in range(4):
        try: r=json.load(urllib.request.urlopen(urllib.request.Request(f"https://{l}/w/api.php?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=20));time.sleep(.4);return r
        except urllib.error.HTTPError as e: w=int(e.headers.get("Retry-After") or 5);print("wait",w,flush=True);time.sleep(min(w,30)+1)
        except OSError: time.sleep(2)
    return {}
E="en.wikipedia.org";w=api(E,action="parse",page="List of dog crossbreeds",prop="wikitext|links|images|externallinks",redirects=1).get("parse",{});t=w.get("wikitext","");open("data/wiki_list.txt","w").write(t)
rows=[re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]",r"\1",re.sub(r"<ref[\s\S]*?(?:</ref>|/>)","",x)) for x in t.split("\n|-")];print("chars",len(t),"rows",len(rows));print(rows[2][:300])
L=[x["title"] for x in w.get("links",[]) if x["ns"]==0 and x.get("exists")];F={i:"List of dog crossbreeds" for i in w.get("images",[])};print("linked articles",len(L),"images on list",len(F))
for i in range(0,len(L),25):
    c={}
    while True:
        d=api(E,action="query",titles="|".join(L[i:i+25]),prop="images",imlimit=500,redirects=1,**c)
        for p in d.get("query",{}).get("pages",[]):
            for m in p.get("images",[]): F.setdefault(m["title"][5:].replace(" ","_"),p["title"])
        if "continue" not in d: break
        c=d["continue"]
F={k:v for k,v in F.items() if re.search(r"\.(jpe?g|png|webp)$",k,re.I)};K=list(F);O=[];print("photos",len(K))
for i in range(0,len(K),50):
    for x in api(E,action="query",titles="|".join("File:"+k for k in K[i:i+50]),prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=640,iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|ImageDescription|NonFree").get("query",{}).get("pages",[]):
        if "imageinfo" not in x: continue
        n=x["imageinfo"][0];m=n["extmetadata"] if isinstance(n["extmetadata"],dict) else {};m={k:re.sub("<[^>]+>"," ",str(v["value"])).strip() for k,v in m.items()}
        f=x["title"][5:];O.append(dict(file=f,article=F.get(f.replace(" ","_"),""),desc=m.get("ImageDescription",""),license=m.get("LicenseShortName"),license_url=m.get("LicenseUrl"),artist=m.get("Artist"),nonfree=m.get("NonFree"),source=n["descriptionurl"],thumb=n.get("thumburl")))
json.dump(O,open("data/wiki_list.json","w"),ensure_ascii=False)
from match_yfcc import scan,NK,NICK
from match_full import loose
g=json.load(open("web/data/grid.json"));N=[b["name"] for b in g["breeds"]];S=set(N);have={" x ".join(sorted((N[r],N[c]))) for r,c,_ in g["cells"]}|{p["pair"] for p in json.load(open("data/picks.json"))}
seen=set(json.load(open("data/commons_files.json")))|{a["file"] for a in json.load(open("data/commons_unseen.json"))}
print("new to us",sum(o["file"] not in seen for o in O))
for o in O:
    if o["nonfree"]: continue
    u=re.sub(r"[_-]+"," ",o["file"].rsplit(".",1)[0])+" . "+o["desc"]+" . "+o["article"];s={p for p,_ in scan(u)};n={tuple(sorted(NICK[y.lower()])) for y in NK.findall(u) if y.lower() in NICK};h=loose(u)
    p=next(iter(s)) if len(s)==1 else next(iter(n)) if len(n)==1 else h[0] if h else None
    if p and set(p)<=S and " x ".join(p) not in have: print("GAP"," x ".join(p),"|",o["file"],"|",o["article"],"|",o["license"],"|",o["desc"][:120])
    elif not p and o["file"] not in seen and re.search(r"mix|cross|hybrid|half|poo\b|oodle",u,re.I): print("  ?",o["file"][:60],"|",o["article"],"|",o["desc"][:110].replace("\n"," "))
