"""Targeted Openverse searches (metadata only): '<breed> mix', '<breed> cross' and crossbreed nicknames. Resumable."""
import json,os,sys,time,urllib.parse,urllib.request,urllib.error
from breeds import BREEDS
from ov import token
from aliases import ALIAS,NICK
DEEP="--deep" in sys.argv
if DEEP: sys.argv.remove("--deep")
RAW,LOG=("data/openverse_raw2.json","data/openverse_queries2.json") if DEEP else ("data/openverse_raw.json","data/openverse_queries.json")
raw=json.load(open(RAW)) if os.path.exists(RAW) else {};log=json.load(open(LOG)) if os.path.exists(LOG) else {}
Q=[f"{a[0]} {w}" for w in("mix","cross") for a in ALIAS.values()]+sorted(NICK)
if DEEP: # every pairing of the short-listed breeds, any licence that allows cropping (non-commercial ones are filtered later)
    import itertools
    S=json.load(open("data/shortlist.json"));A=[ALIAS[b][0] for b in S]
    Q=[f"{a} {w}" for a in A for w in("mix","cross")]+[n for n,(x,y) in sorted(NICK.items()) if x in S and y in S]+[f"{a} {b}" for a,b in itertools.combinations(A,2)]
limit=float(sys.argv[1]) if len(sys.argv)>1 else 55;only=int(sys.argv[2]) if len(sys.argv)>2 else None
T0=time.time();H={"Authorization":"Bearer "+token(),"User-Agent":"dog-mix-grid/0.1"};n=0
def save():
    for p,d in((RAW,raw),(LOG,log)):
        json.dump(d,open(p+".tmp","w"),ensure_ascii=False);os.replace(p+".tmp",p)
def page(q,i):
    global n
    u="https://api.openverse.org/v1/images/?"+urllib.parse.urlencode(dict(q=q,license_type="modification" if DEEP else "commercial,modification",page_size=50,page=i,mature="false"))
    for k in range(4):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30));n+=1;time.sleep(.35);return d
        except urllib.error.HTTPError as e:
            if e.code==429:
                w=int(e.headers.get("Retry-After") or 60);print("limit, wait",w,flush=True)
                if w>120: save();raise SystemExit("daily limit reached; rerun later")
                time.sleep(w+1);continue
            print(q,i,e.code,e.read()[:200],flush=True)
            if e.code<500: return None
            time.sleep(3)
        except OSError as e: print(q,i,e,flush=True);time.sleep(3)
    return None
done=0
for q in Q:
    if q in log: continue
    if time.time()-T0>limit or(only and done>=only): break
    i=1;tot=0
    while i<=4:
        d=page(q,i)
        if d is None: break
        tot=d["result_count"]
        for r in d["results"]:
            x=raw.setdefault(r["id"],{k:r.get(k) for k in("title","creator","license","license_version","license_url","foreign_landing_url","url","thumbnail","width","height","source")}|{"tags":[t["name"] for t in r.get("tags") or []],"q":[]})
            if q not in x["q"]: x["q"].append(q)
        if i>=d["page_count"]: break
        i+=1
    if d is not None: log[q]=tot
    done+=1
    if done%15==0: save()
save();print("queries done",len(log),"of",len(Q),"| requests",n,"| images",len(raw),"| secs",round(time.time()-T0))
