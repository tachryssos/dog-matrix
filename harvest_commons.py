# Catalogue Commons files in the dog-crossbreed category tree (metadata only, no downloads)
import json,time,urllib.parse,urllib.request,urllib.error
T0=time.time();files={}
def get(p):
    while True:
        r=urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"})
        try:
            d=json.load(urllib.request.urlopen(r,timeout=30))
            if "error" not in d: return d
            w=10;print("busy:",d["error"]["code"],flush=True)
        except urllib.error.HTTPError as e:
            w=int(e.headers.get("Retry-After") or 30);print("HTTP",e.code,"wait",w,flush=True)
        if time.time()-T0+w>80: raise TimeoutError
        time.sleep(w)
done=False
try:
    base=dict(action="query",format="json",maxlag=5,generator="search",gsrsearch='deepcat:"Dog crossbreeds" filetype:bitmap',gsrnamespace=6,gsrlimit=500,prop="categories",cllimit=500,clshow="!hidden")
    c={}
    while True:
        d=get({**base,**c})
        if d.get("warnings"): print("warn",json.dumps(d["warnings"])[:300])
        for p in d.get("query",{}).get("pages",{}).values():
            files.setdefault(p["title"],set()).update(x["title"][9:] for x in p.get("categories",[]))
        if "continue" not in d: done=True;break
        c=d["continue"];time.sleep(1.5)
except TimeoutError: print("time cap reached")
json.dump({k:sorted(v) for k,v in files.items()},open("data/commons_files.json","w"),indent=1,ensure_ascii=False)
print("complete" if done else "PARTIAL","files",len(files),"secs",round(time.time()-T0))
from collections import Counter
print(Counter(c for v in files.values() for c in v if any(w in c.lower() for w in("hybrid","crossbreed","mix"))).most_common(90))
