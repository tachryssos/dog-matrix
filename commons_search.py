import json,os,re,time,urllib.parse,urllib.request,urllib.error
from aliases import ALIAS,NICK
OUT="data/commons_search.json";O=json.load(open(OUT)) if os.path.exists(OUT) else {"done":[],"files":{}}
S=json.load(open("data/shortlist.json"));t0=time.time()
for b in S:
    if b in O["done"]: continue
    if time.time()-t0>65: print("time cap");break
    p=dict(action="query",format="json",formatversion=2,generator="search",gsrnamespace=6,gsrlimit=50,gsrsearch=f'"{ALIAS[b][0]}" (mix OR cross OR crossbreed OR hybrid OR mischling OR mixed OR croisé OR mestizo OR incrocio OR kruising OR blandras) (dog OR puppy) filetype:bitmap',prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=640,iiextmetadatafilter="LicenseShortName|LicenseUrl|Artist|ImageDescription")
    try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=20))
    except urllib.error.HTTPError as e:
        w=int(e.headers.get("Retry-After") or 5);print(b,e.code,w)
        if w>25: break
        time.sleep(w+1);continue
    except OSError as e: print(b,e);continue
    if "error" in d: print(b,d["error"]["code"]);time.sleep(4);continue
    for x in d.get("query",{}).get("pages",[]):
        n=x["imageinfo"][0];m=n["extmetadata"] if isinstance(n["extmetadata"],dict) else {};m={k:re.sub("<[^>]+>"," ",str(v["value"])).strip() for k,v in m.items()}
        O["files"][x["title"][5:]]=dict(file=x["title"][5:],desc=m.get("ImageDescription",""),license=m.get("LicenseShortName"),license_url=m.get("LicenseUrl"),artist=m.get("Artist"),source=n["descriptionurl"],thumb=n.get("thumburl"),w=n["width"],h=n["height"])
    O["done"].append(b);time.sleep(1)
json.dump(O,open(OUT,"w"),ensure_ascii=False)
from match_openverse import breeds,MIX,NRE,NICK,have
got=have|{p["pair"] for p in json.load(open("data/picks.json"))};n=0
for f,x in O["files"].items():
    t=f+" "+x["desc"][:400];b=breeds(t);nk={NICK[k] for k,p in NRE.items() if p.search(t)}
    pair=next(iter(nk)) if len(nk)==1 else tuple(b) if len(b)==2 and MIX.search(t) else None
    if pair and set(pair)<=set(S) and " x ".join(sorted(pair)) not in got: n+=1;print(" x ".join(sorted(pair)),"|",f[:55],"|"," ".join(x["desc"].split())[:110])
print("breeds",len(O["done"]),"files",len(O["files"]),"new",n)
