import json,re,time,os,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
B=json.load(open("data/breeds.json"));T0=time.time();stop=[]
slug=lambda n:re.sub(r"[^a-z0-9]+","-",n.lower()).strip("-")
def g(b):
    f=f"data/thumbs/{slug(b['name'])}.jpg"
    if os.path.exists(f) or stop or not b.get("thumb"): return
    if time.time()-T0>75: return
    try:
        d=urllib.request.urlopen(urllib.request.Request(b["thumb"],headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=20).read();open(f,"wb").write(d);time.sleep(1)
    except urllib.error.HTTPError as e:
        print(b["name"],e.code,e.headers.get("Retry-After"),flush=True)
        if e.code==429: stop.append(1)
if __name__=="__main__":
    with ThreadPoolExecutor(1) as x:list(x.map(g,B))
    print("thumbs",len(os.listdir("data/thumbs")),"secs",round(time.time()-T0))
