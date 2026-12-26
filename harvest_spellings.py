"""Part 1: owners' spellings and nicknames for every empty square, grouped as (a|b) (c|d) (mix|cross|...). Also finds words that are only in descriptions.
Part 2: more 'mix' photos by the Flickr people who already gave us one. Resumable. Add --plan to print the searches without sending any."""
import itertools,json,os,re,sys,threading,time,urllib.error,urllib.parse,urllib.request
from concurrent.futures import ThreadPoolExecutor
V={"Pit Bull":"pit bull|pitbull|pit|pittie|pitty|pibble|amstaff|staffy","Labrador Retriever":"lab|labrador|labador|labradore","German Shepherd Dog":"german shepherd|gsd|german shepard|german sheperd|german shephard|alsatian","Golden Retriever":"golden retriever|golden|golden retreiver","Siberian Husky":"husky|huskie|siberian","Alaskan Malamute":"malamute|malmute|malamut","Cocker Spaniel":"cocker|cocker spaniel|cocker spaniard","Cavalier King Charles Spaniel":"cavalier|king charles|cavvie","Russell Terrier":"jack russell|jack russel|jrt|jack","Miniature Schnauzer":"schnauzer|schnauser|mini schnauzer|schnauzer terrier","Pembroke Welsh Corgi":"corgi|corgie|corgy","Yorkshire Terrier":"yorkie|yorkshire|yorky","Chinese Shar-Pei":"shar pei|sharpei|sharpie","Doberman Pinscher":"doberman|dobie|dobe|dobermann","Rottweiler":"rottweiler|rottie|rotty|rott|rotweiler|rottweiller","Australian Shepherd":"aussie|australian shepherd|australian shepard","Australian Cattle Dog":"heeler|cattle dog|cattledog|healer|acd","Bernese Mountain Dog":"bernese|berner|burnese","Bichon Frise":"bichon|bichon frise|bichon frisee","Chow Chow":"chow|chow chow","Shetland Sheepdog":"sheltie|shelty|shetland","Collie":"rough collie|smooth collie","Border Collie":"border collie|bordercollie|border colley","Dachshund":"dachshund|doxie|daschund|dachsund|weiner|wiener","Lhasa Apso":"lhasa|lhasa apso|lasa apso","Shih Tzu":"shih tzu|shitzu|shihtzu|shi tzu","Rhodesian Ridgeback":"ridgeback|rhodesian","Mastiff":"mastiff|bullmastiff","French Bulldog":"french bulldog|frenchie|frenchy","Boston Terrier":"boston terrier|boston","English Springer Spaniel":"springer|springer spaniel","Pekingese":"pekingese|peke|pekinese|pekenese","Pomeranian":"pomeranian|pom|pomeranean","Chihuahua":"chihuahua|chi|chiuaua|chihuaua|chiwawa","Great Dane":"great dane|dane","Newfoundland":"newfoundland|newfie|newf","Miniature Pinscher":"min pin|minpin|miniature pinscher","Boxer":"boxer","Poodle":"poodle|poodel","Beagle":"beagle|beagel","Greyhound":"greyhound|grayhound","Pointer":"pointer|gsp","Maltese":"maltese|maltise"}
DONE={"pit bull","pitbull","lab","labrador","german shepherd","gsd","golden retriever","golden","husky","malamute","cocker","cocker spaniel","cavalier","jack russell","schnauzer","corgi","yorkie","shar pei","sharpei","doberman","rottweiler","rottie","australian shepherd","cattle dog","heeler","bernese","bichon","chow","sheltie","rough collie","smooth collie","border collie","dachshund","doxie","lhasa","lhasa apso","shih tzu","ridgeback","mastiff","french bulldog","frenchie","boston terrier","boston","springer","springer spaniel","pekingese","pomeranian","chihuahua","great dane","newfoundland","min pin","miniature pinscher","boxer","poodle","beagle","greyhound","pointer","maltese"}
g=json.load(open("web/data/grid.json"));N=[b["name"] for b in g["breeds"]];have={frozenset((N[r],N[c])) for r,c,_ in g["cells"]}
E=[p for p in itertools.combinations(N,2) if frozenset(p) not in have]
vs=lambda b:V.get(b,b.lower()).split("|")
qt=lambda w:f'"{w}"' if " " in w else w
grp=lambda L:"("+"|".join(map(qt,L))+")" if len(L)>1 else qt(L[0])
def broad(p):
    a,b=vs(p[0]),vs(p[1])
    while len(q:=f"{grp(a)} {grp(b)} (mix|mixed|cross|crossed|half|part)")>195: (a if len(a)>=len(b) else b).pop()
    return q
def phrases(p):
    F=[]
    for x in vs(p[0]):
        for y in vs(p[1]):
            if x in DONE and y in DONE: continue # the earlier searches cover these
            for m,n in((x,y),(y,x)): F+=[f'"{m} {n} mix"',f'"{m} {n} cross"',f'"{m} x {n}"',f'"half {m} half {n}"',f'"{m} and {n} mix"',f'"{m} mix {n}"']
    out=[];c=""
    for f in F:
        if c and len(c)+1+len(f)>195: out.append(c);c=f
        else: c=c+"|"+f if c else f
    return (out+[c] if c else out)[:8] # most common spellings come first; keeps the whole run inside a day's allowance
if __name__=="__main__":
    who=list(dict.fromkeys(p["artist"] for p in json.load(open("data/picks.json")) if "flickr" in (p["source"] or "") and p["artist"]))
    if "--plan" in sys.argv:
        Q=[broad(p) for p in E];F=[phrases(p) for p in E];print("empty",len(E),"longest",max(map(len,Q)),max(len(q) for f in F for q in f),"phrase searches if every pair hits",sum(map(len,F)),"people",len(who));print(Q[0]);print(Q[300]);print(F[300][:2]);sys.exit()
    from ov import token
    OUT="data/openverse_raw3.json";LOG="data/openverse_queries3.json"
    raw=json.load(open(OUT)) if os.path.exists(OUT) else {};log=json.load(open(LOG)) if os.path.exists(LOG) else {}
    CAP=float(sys.argv[1]);T0=time.time();L=threading.Lock();nxt=[0.0];H={"User-Agent":"dog-mix-grid/0.1"};tok=[0]
    def auth():
        if time.time()-tok[0]>30000: H["Authorization"]="Bearer "+token();tok[0]=time.time()
    def save():
        for p,d in((OUT,raw),(LOG,log)): json.dump(d,open(p+".tmp","w"),ensure_ascii=False);os.replace(p+".tmp",p)
    def ask(par,pair=None,keep=True,only=None):
        k=urllib.parse.urlencode(par)
        if k in log: return log[k]
        for _ in range(6):
            with L: t=max(time.time(),nxt[0]);nxt[0]=t+.66
            if t-T0>CAP: return None
            time.sleep(max(0,t-time.time()))
            try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://api.openverse.org/v1/images/?"+k+"&"+urllib.parse.urlencode(dict(license_type="modification",page_size=50,mature="false")),headers=H),timeout=40))
            except urllib.error.HTTPError as e:
                b=e.read()
                if e.code==429:
                    m=re.search(rb"available in (\d+)",b);w=int(m.group(1)) if m else 60
                    with L: nxt[0]=max(nxt[0],time.time()+w+1) # wait the stated time, however long
                    if w>120: print("limit: waiting",w,"s",flush=True)
                    continue
                if e.code<500: print("REFUSED",k[:120],e.code,b[:150],flush=True);return None
                time.sleep(3);continue
            except OSError: time.sleep(3);continue
            with L:
                log[k]=d["result_count"]
                for r in d["results"] if keep else []:
                    if only and (r.get("creator") or "").casefold()!=only.casefold(): continue
                    x=raw.setdefault(r["id"],{f:r.get(f) for f in("id","title","creator","license","license_version","license_url","foreign_landing_url","url","thumbnail","width","height","source")}|{"tags":[t["name"] for t in r.get("tags") or []],"ev":[]})
                    if pair: x["ev"].append([pair,par["q"]])
                if len(log)%25==0: save()
            return d["result_count"]
    auth()
    # does grouping work, and is creator+title respected? known answers first
    a=ask(dict(q='"beagle mix"'),keep=False);b=ask(dict(q='"beagle mix"|"zzqxv mix"'),keep=False);c=ask(dict(q='(beagle|zzqxv) (mix|zzqxw)'),keep=False);d=ask(dict(q="beagle mix"),keep=False)
    e=ask(dict(creator="bullcitydogs"),keep=False);f=ask(dict(creator="bullcitydogs",title="mix"),keep=False);h=ask(dict(creator="bullcitydogs",tags="mix"),keep=False)
    print("check: phrase",a,"or",b,"| words",d,"grouped",c,"| creator",e,"+title",f,"+tags",h,flush=True)
    ok=bool(a) and b is not None and abs(a-b)<=.05*a and c is not None and d and abs(c-d)<=.05*d
    if ok:
        def pair(p):
            n=ask(dict(q=broad(p)))
            if n:
                for q in phrases(p): ask(dict(q=q)," x ".join(sorted(p)))
        with ThreadPoolExecutor(5) as x: list(x.map(pair,E))
    else: print("GROUPING NOT CONFIRMED, spelling search skipped",flush=True)
    save();print("spellings done | searches",len(log),"| photos",len(raw),"| squares with a phrase match",len({p for r in raw.values() for p,_ in r["ev"]}),flush=True)
    if f is not None and e and f<e:
        def person(w):
            for fld in("title","tags"):
                for word in("mix","cross"):
                    for pg in range(1,5):
                        n=ask(dict(creator=w,page=pg,**{fld:word}),only=w)
                        if not n or n<=pg*50: break
        with ThreadPoolExecutor(5) as x: list(x.map(person,who))
    else: print("CREATOR FILTER NOT CONFIRMED, people search skipped",flush=True)
    save();print("people done | searches",len(log),"| photos",len(raw),"|","time cap" if time.time()-T0>CAP else "finished",flush=True)
