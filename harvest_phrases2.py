"""Exact-phrase searches for empty squares. Openverse also searches photo descriptions, which it does not return.
Step 1: does any photo mention both breeds?  Step 2: does one say 'A B mix', 'A x B' or 'A cross B'? Resumable."""
import json,os,sys,time,itertools,threading,urllib.parse,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
from ov import token
from aliases import ALIAS
OUT="data/openverse_phrases.json";LOG="data/openverse_phrase_queries.json"
raw=json.load(open(OUT)) if os.path.exists(OUT) else {};log=json.load(open(LOG)) if os.path.exists(LOG) else {}
SKIP={"boxer dog","newfoundland dog","papillon dog","aussie","daschund","acd","weiner dog","wiener dog","ckcs","labs","rotti","dobermann","sharpei","shar-pei","shih-tzu","shihtzu","pit bull terrier","pibble","apbt","english pointer","english mastiff","bernese mountain dog","queensland heeler","aussie shepherd","eskimo dog","pembroke","welsh corgi","rough collie","smooth collie","siberian husky","miniature schnauzer","jack russel","shetland sheepdog","german shepard","alsatian","king charles spaniel","miniature pinscher","minpin","rhodesian","iggy","jrt","dobie","pekinese","daschund","red heeler","blue heeler","american eskimo","yorkshire terrier","staffordshire bull terrier"}
names=lambda b:([a for a in ALIAS[b] if a not in SKIP] or ALIAS[b])[:2]
# only names whose FIRST word is dropped in short form matter: the short form is still matched at the end of a phrase
FULL={"husky":"siberian husky","yorkie":"yorkshire terrier","schnauzer":"miniature schnauzer","heeler":"blue heeler","jack russell":"jack russell terrier","staffie":"staffordshire bull terrier","corgi":"pembroke welsh corgi","shepherd":"german shepherd","pit bull":"pit bull terrier","boston":"boston terrier","cavalier":"cavalier king charles spaniel","lab":"labrador retriever","labrador":"labrador retriever","chow":"chow chow","springer":"springer spaniel","cocker":"cocker spaniel","dane":"great dane","collie":"rough collie","pointer":"german shorthaired pointer","poodle":"miniature poodle","bichon":"bichon frise","sheltie":"shetland sheepdog","aussie":"australian shepherd","doberman":"doberman pinscher"}
S=json.load(open("data/shortlist.json"));g=json.load(open("web/data/grid.json"));N=[b["name"] for b in g["breeds"]]
have={" x ".join(sorted((N[r],N[q]))) for r,q,_ in g["cells"]}|{p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))}
# pairs an earlier search already showed to have no photo mentioning both names
for q,c in json.load(open("data/openverse_queries2.json")).items():
    if c==0: log.setdefault(q,0)
T0=time.time();CAP=float(sys.argv[1]) if len(sys.argv)>1 else 50
H={"Authorization":"Bearer "+token(),"User-Agent":"dog-mix-grid/0.1"};L=threading.Lock();nxt=[0.0];stop=[None]
def ask(q,pair,ev):
    if q in log: return log[q]
    for k in range(4):
        with L: # one shared pace for all threads: under 100 a minute
            t=max(time.time(),nxt[0]);nxt[0]=t+.64
        time.sleep(max(0,t-time.time()))
        if stop[0] or time.time()-T0>CAP: return None
        try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://api.openverse.org/v1/images/?"+urllib.parse.urlencode(dict(q=q,license_type="modification",page_size=50,mature="false")),headers=H),timeout=30))
        except urllib.error.HTTPError as e:
            if e.code==429:
                m=__import__("re").search(rb"available in (\d+)",e.read());w=int(e.headers.get("Retry-After") or (m and m.group(1)) or 60)
                if w>120: stop[0]=f"daily limit, {w}s left";return None
                with L: nxt[0]=time.time()+w+1
                continue
            if e.code<500: print(q,e.code,flush=True);return 0
            time.sleep(2);continue
        except OSError: time.sleep(2);continue
        with L:
            log[q]=d["result_count"]
            if ev:
                for r in d["results"]:
                    x=raw.setdefault(r["id"],{k:r.get(k) for k in("id","title","creator","license","license_version","license_url","foreign_landing_url","url","thumbnail","width","height","source")}|{"tags":[t["name"] for t in r.get("tags") or []],"ev":[]})
                    x["ev"].append([pair,q])
            if len(log)%25==0: save()
        return d["result_count"]
def save():
    for p,d in((OUT,raw),(LOG,log)): json.dump(d,open(p+".tmp","w"),ensure_ascii=False);os.replace(p+".tmp",p)
def pair(ab):
    a,b=ab;p=" x ".join(sorted(ab))
    for x in names(a):
        for y in names(b):
            if not ask(f"{x} {y}",p,False): continue
            mix,cross=ask(f"{x} {y} mix",p,False),ask(f"{x} {y} cross",p,False) # skip phrases that can't match
            if not mix and not cross and not ask(f"{x} {y} half",p,False) and not ask(f"{x} {y} part",p,False): continue
            half,part=log.get(f"{x} {y} half",0),log.get(f"{x} {y} part",0)
            for m,n in((x,y),(y,x)):
                F=[f'"half {m} half {n}"',f'"half {m} and half {n}"',f'"{m} half {n}"']*bool(half)+[f'"part {m} part {n}"',f'"part {m} and part {n}"']*bool(part)
                F+=[f'"mix of {m} and {n}"',f'"{m} mix with {n}"',f'"{m} mixed with {n}"',f'"{m} mixed with a {n}"',f'"mix between a {m} and a {n}"']*bool(mix)
                F+=[f'"cross between a {m} and a {n}"',f'"{m} crossed with a {n}"',f'"{m} cross with {n}"',f'"{m} and {n} cross"']*bool(cross)
                a2,b2=FULL.get(m),FULL.get(n)
                for A,B in((a2,n),(m,b2),(a2,b2)): # full names break up the short phrase, as in "pug x siberian husky"
                    if A and B: F+=[f'"{A} x {B}"']+[f'"{A} {B} mix"',f'"{A} and {B} mix"']*bool(mix)+[f'"{A} cross {B}"']*bool(cross)
                for f in F: ask(f,p,True)
todo=[c for c in itertools.combinations(S,2) if " x ".join(sorted(c)) not in have]
inside=set(N);todo.sort(key=lambda c:not set(c)<=inside) # breeds on the site first
if len(sys.argv)>2: todo=[c for c in todo if set(c)&set(sys.argv[2].split("|"))]
with ThreadPoolExecutor(6) as ex: list(ex.map(pair,todo))
save();E={}
for i,x in raw.items():
    for p,_ in x["ev"]: E.setdefault(p,set()).add(i)
print("empty pairs",len(todo),"| queries",len(log),"| photos",len(raw),"| pairs with a phrase match",len(E),"|",stop[0] or ("time cap" if time.time()-T0>CAP else "finished"))
