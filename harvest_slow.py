"""One polite queue (about 50 requests a minute): A) '<owner spelling> mix/cross', B) other mix photos by people who already gave us one,
C) each spelling with each breed it still needs, then exact phrases where something matched (this reaches descriptions). Resumable."""
import json,os,re,sys,time,urllib.error,urllib.parse,urllib.request
from harvest_spellings import DONE,E,N,vs
from ov import token
OUT="data/openverse_raw3.json";LOG="data/openverse_queries3.json"
raw=json.load(open(OUT)) if os.path.exists(OUT) else {};log=json.load(open(LOG)) if os.path.exists(LOG) else {}
log={k:v for k,v in log.items() if "%7C" not in k and "|" not in k}
def login():
    for k in range(5):
        try: return "Bearer "+token()
        except OSError as x: print("login throttled, waiting 5 min",x,flush=True);time.sleep(300)
    sys.exit("could not log in")
H={"User-Agent":"dog-mix-grid/0.1","Authorization":login()};last=[0.0];blocks=[0]
def save():
    for p,d in((OUT,raw),(LOG,log)): json.dump(d,open(p+".tmp","w"),ensure_ascii=False);os.replace(p+".tmp",p)
def ask(par,pair=None,keep=True,only=None):
    k=urllib.parse.urlencode(par)
    if k in log: return log[k]
    for t in range(6):
        time.sleep(max(0,last[0]+1.2-time.time()));last[0]=time.time()
        try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://api.openverse.org/v1/images/?"+k+"&"+urllib.parse.urlencode(dict(license_type="modification",page_size=50,mature="false")),headers=H),timeout=40))
        except urllib.error.HTTPError as e:
            b=e.read()
            if e.code==429 and b"1015" in b:
                blocks[0]+=1;save()
                if blocks[0]>2: print("blocked three times, stopping",flush=True);sys.exit()
                print("blocked, resting 30 min",flush=True);time.sleep(1800);continue
            if e.code==429:
                m=re.search(rb"available in (\d+)",b);w=int(m.group(1)) if m else 60
                if w>90: save();print("limit, waiting",w,"s",flush=True)
                time.sleep(w+2);continue
            if e.code==401 and b"pagination" not in b and t<3: # login expired: renew it, gently
                time.sleep(60*t)
                try: H["Authorization"]="Bearer "+token()
                except OSError as x: print("login renewal failed",x,flush=True);time.sleep(120)
                continue
            if e.code<500: log[k]=0;print("REFUSED",k[:100],e.code,b[:120],flush=True);return None
            time.sleep(5);continue
        except OSError: time.sleep(5);continue
        log[k]=d["result_count"]
        for r in d["results"] if keep else []:
            if only and (r.get("creator") or "").casefold()!=only.casefold(): continue
            x=raw.setdefault(r["id"],{f:r.get(f) for f in("id","title","creator","license","license_version","license_url","foreign_landing_url","url","thumbnail","width","height","source")}|{"tags":[t["name"] for t in r.get("tags") or []],"ev":[]})
            if pair: x["ev"].append([pair,par["q"]])
        if len(log)%20==0: save()
        return d["result_count"]
def pages(par,**k):
    for pg in range(1,5):
        n=ask(dict(par,page=pg),**k)
        if not n or n<=pg*50: return n
new={b:[v for v in vs(b) if v not in DONE] for b in N}
if __name__=="__main__":
    a,z=ask(dict(creator="bullcitydogs",title="border collie"),keep=False),ask(dict(creator="bullcitydogs",title="zzqxv"),keep=False);print("check: contributor filter",a,z,flush=True);assert a and z==0
    cnt={}
    for b in N:
        for v in new[b]: cnt[v]=max(pages(dict(q=f'"{v} {w}"')) or 0 for w in("mix","cross"));cnt[v]=max(cnt[v],ask(dict(q=f"{v} mix"),keep=False) or 0)
    save();print("A done",len(log),"searches",len(raw),"photos; spellings with nothing:",sum(not c for c in cnt.values()),"of",len(cnt),flush=True)
    who=list(dict.fromkeys(p["artist"] for p in json.load(open("data/picks.json")) if "flickr" in (p["source"] or "") and p["artist"]))
    for w in who:
        for f in("title","tags"):
            for m in("mix","cross"): pages({"creator":w,f:m},only=w)
    save();print("B done",len(log),"searches",len(raw),"photos",flush=True)
    for i,p in enumerate(E):
        P=" x ".join(sorted(p))
        for x,y in((p[0],p[1]),(p[1],p[0])):
            for v in new[x]:
                if not cnt.get(v): continue
                for o in [o for o in vs(y) if o in DONE][:2] or vs(y)[:1]:
                    if ask(dict(q=f"{v} {o} mix"),keep=True):
                        for f in(f'"{v} {o} mix"',f'"{o} {v} mix"',f'"{v} x {o}"',f'"{o} x {v}"',f'"{v} and {o} mix"',f'"{o} and {v} mix"'): ask(dict(q=f),P)
        if i%60==0: print("C",i,"of",len(E),"squares;",len(log),"searches",flush=True)
    save();print("C done",len(log),"searches",len(raw),"photos; squares with a phrase match",len({p for r in raw.values() for p,_ in r["ev"]}),flush=True)
