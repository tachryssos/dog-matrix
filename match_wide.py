"""Wider net, as the owner asked: mixes with a third breed, and 'probably' mixes. Breeds must be listed together as one dog's mix. Every hit is viewed before use."""
import csv,glob,html,json,os,re,urllib.parse
from multiprocessing import Pool
from match_yfcc import N,rows
NM=[b["name"] for b in json.load(open("web/data/grid.json"))["breeds"]];S=set(NM)
D=dict(N);D.update({"cattle dog":"Australian Cattle Dog","heeler":"Australian Cattle Dog","schnauzer":"Miniature Schnauzer","pit":"Pit Bull","pittie":"Pit Bull","staffy":"Staffordshire Bull Terrier","sharpei":"Chinese Shar-Pei","shar pei":"Chinese Shar-Pei","golden":"Golden Retriever","shep":"German Shepherd Dog?","spitz":"*spitz","mutt":None,"german shepard":"German Shepherd Dog","german sheperd":"German Shepherd Dog","german sheppard":"German Shepherd Dog","german shephard":"German Shepherd Dog","alsatian":"German Shepherd Dog","gsd":"German Shepherd Dog","huskie":"Siberian Husky","daschund":"Dachshund","dachsund":"Dachshund","dachshound":"Dachshund","dauchshund":"Dachshund","doxie":"Dachshund","weiner dog":"Dachshund","wiener dog":"Dachshund","chihuaua":"Chihuahua","chiuaua":"Chihuahua","chiwawa":"Chihuahua","chihuahuah":"Chihuahua","rotty":"Rottweiler","rottie":"Rottweiler","rottweiller":"Rottweiler","rotweiller":"Rottweiler","rottwieler":"Rottweiler","dane":"Great Dane","bernese":"Bernese Mountain Dog","berner":"Bernese Mountain Dog","bernese mountain":"Bernese Mountain Dog","boston":"Boston Terrier","jack russel":"Russell Terrier","jack russell":"Russell Terrier","jrt":"Russell Terrier","jack":None,"dobie":"Doberman Pinscher","dobe":"Doberman Pinscher","doberman":"Doberman Pinscher","dobermann":"Doberman Pinscher","malamute":"Alaskan Malamute","ridgeback":"Rhodesian Ridgeback","springer":"English Springer Spaniel","cocker":"Cocker Spaniel","cavalier":"Cavalier King Charles Spaniel","chow":"Chow Chow","newfie":"Newfoundland","newf":"Newfoundland","corgie":"Pembroke Welsh Corgi","corgi":"Pembroke Welsh Corgi","peke":"Pekingese","pekinese":"Pekingese","bichon":"Bichon Frise","lhasa":"Lhasa Apso","poo":None,"maltese":"Maltese","staffie":"Staffordshire Bull Terrier","amstaff":"Pit Bull","am staff":"Pit Bull","pitty":"Pit Bull","pitbull terrier":"Pit Bull","whippet":"Whippet","greyhound":"Greyhound","mastiff":"Mastiff","bull mastiff":"Mastiff","bullmastiff":"Mastiff","aussie":"Australian Shepherd","sheltie":"Shetland Sheepdog","frenchie":"French Bulldog"})
OTH="terrier hound spaniel retriever shepherd setter coonhound basset catahoula bulldog wolf coyote kelpie dalmatian weimaraner vizsla samoyed westie cairn papillon havanese sheepdog plott foxhound bloodhound malinois shiba dingo komondor pyrenees".split()
for o in OTH: D.setdefault(o,"*"+o)
D={k:v for k,v in D.items() if v}
alt="|".join(re.escape(a).replace(r"\ ","[ -]?") for a in sorted(D,key=len,reverse=True));B=re.compile(rf"(?<![a-z])({alt})(?:s|es)?(?![a-z])",re.I)
nm=lambda a:D.get(re.sub(r"[ -]+"," ",a.lower())) or D.get(re.sub(r"[ -]+","",a.lower()))
GAP=re.compile(r"^(?:[\s/\\,&+()\-–×?]|\b(?:and|x|with|a|an|the|mix|mixed|cross|crossed|part|half|some|maybe|possibly|probably|perhaps|bit|of|little|quarter|1/2|1/4|miniature|mini|toy|standard|black|yellow|chocolate|american|english|purebred|full|dog)\b)*$",re.I)
MW=re.compile(r"\b(mix(ed|es|ture)?|cross(ed|es|breed)?|half|part|hybrid|combination|combo)\b",re.I)
GU=re.compile(r"\b(maybe|probabl[ey]|possibl[ey]|might|may be|we think|i think|guess(es|ing)?|look(s|ed)? like|perhaps|appears?|seems?|likely|suspect|supposed(ly)?|think)\b|\?",re.I)
def wide(t):
    for s in re.split(r"(?<=[.!?\n])\s",t[:4000]):
        if not MW.search(s): continue
        M=[(m.start(),m.end(),nm(m.group(1))) for m in B.finditer(s)];M=[m for m in M if m[2]];i=0
        while i<len(M):
            j=i
            while j+1<len(M) and M[j+1][0]-M[j][1]<40 and GAP.match(s[M[j][1]:M[j+1][0]]): j+=1
            b=list(dict.fromkeys(m[2].rstrip("?") for m in M[i:j+1]))
            if 2<=len(b)<=4 and MW.search(s[max(0,M[i][0]-28):M[j][1]+16]):
                k=[x for x in b if x in S]
                if len(k)>=2: return b,bool(GU.search(s)),s[max(0,M[i][0]-90):M[j][1]+70]
            i=j+1
    return None
u=lambda s:html.unescape(re.sub(r"<[^>]+>"," ",urllib.parse.unquote_plus(s or "")))
def yf(f):
    o=[]
    from match_yfcc import COL
    csv.field_size_limit(10**9)
    for r in csv.reader((l.replace("\0","") for l in open(f,errors="ignore"))):
        if len(r)<len(COL): continue
        r=dict(zip(COL,r))
        if "NoDerivs" in r["licensename"] or r["marker"]=="1" or not re.search("mix|cross|half|part|combo|hybrid",r["title"]+r["description"],re.I): continue
        h=wide(u(r["title"])+" . "+u(r["description"]))
        if h: o.append(dict(breeds=h[0],guess=h[1],ev=" ".join(h[2].split()),title=u(r["title"]),id="flickr-"+r["photoid"],creator=u(r["unickname"]),license_url=r["licenseurl"],page=r["pageurl"],img=r["downloadurl"]))
    return o
def full(f):
    from match_full import R1,PG
    o=[]
    for r in open(f,"rb").read().split(b"\n@@REC@@\n"):
        st=0
        for x in re.finditer(re.escape(PG),r):
            i=x.start()
            if r[max(0,i-1):i] in(b'"',b"="): continue
            m=R1.match(r[i:i+430].decode("latin1"))
            if not m: continue
            g=r[st:i];st=i+len(m.group(0).encode("latin1"))
            if "nd" in m.group(5).split("/")[4].split("-"): continue
            who=""
            for k in re.finditer(rb"@N\d\d(.{0,120}?)\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d\d{9,10}",g,re.S): who=u(k.group(1).decode("utf8","ignore")).strip();e=k.end()
            if who: g=g[e:]
            t=re.sub(r"([a-z.!?)])([A-Z])",r"\1 . \2",u(g.decode("utf8","ignore")))
            h=wide(t)
            if h: o.append(dict(breeds=h[0],guess=h[1],ev=" ".join(h[2].split()),title="",id="flickr-"+m.group(2),creator=who or m.group(1),license_url=m.group(5),page=f"http://www.flickr.com/photos/{m.group(1)}/{m.group(2)}/",img=m.group(3)))
    return o
if __name__=="__main__":
    g=json.load(open("web/data/grid.json"));have={frozenset((NM[r],NM[c])) for r,c,_ in g["cells"]}
    with Pool(6) as p: K=[k for o in p.map(yf,sorted(glob.glob("data/yfcc_part_*.csv"))) for k in o]
    with Pool(6) as p: K+=[k for o in p.map(full,glob.glob('data/yfcc_full/*.bin'),chunksize=8) for k in o]
    for i,x in json.load(open("data/inat_all.json"))["obs"].items():
        h=wide(x["desc"]+" . "+" , ".join(x["tags"])+" . "+x["comments"])
        if h:
            for ph in x["photos"][:3]: K.append(dict(breeds=h[0],guess=h[1],ev=" ".join(h[2].split()),title="",id=f"inat-{ph['id']}",creator=x["who"],license_url="https://creativecommons.org/publicdomain/zero/1.0/" if ph["lic"]=="cc0" else f"https://creativecommons.org/licenses/{ph['lic'][3:]}/4.0/",page=x["uri"],img=ph["url"]))
    for f in ("data/openverse_raw.json","data/openverse_raw2.json","data/openverse_raw3.json","data/openverse_phrases.json"):
        if not os.path.exists(f): print('not there yet:',f);continue
        d=json.load(open(f))
        for i,r in d.items():
            if not isinstance(r,dict) or "nd" in (r.get("license") or ""): continue
            T=[t if isinstance(t,str) else t.get("name","") for t in r.get("tags") or []]
            for t in [r.get("title") or ""]+T:
                h=wide(t)
                if h: K.append(dict(breeds=h[0],guess=h[1],ev=t[:150],title=r.get("title") or "",id=r.get("id") or i,creator=r.get("creator"),license_url=r.get("license_url"),page=r.get("foreign_landing_url"),img=None,ov=1));break
    for a in json.load(open("data/commons_unseen.json")):
        if "ND" in (a["license"] or ""): continue
        h=wide(re.sub(r"[_-]+"," ",a["file"].rsplit(".",1)[0])+" . "+a["desc"])
        if h: K.append(dict(breeds=h[0],guess=h[1],ev=" ".join(h[2].split()),title=a["file"],id="commons:"+a["file"],creator=a["artist"],license_url=a["license_url"],license=a["license"],page=a["source"],img=a["thumb"]))
    import itertools,collections
    U={};ids=set()
    for k in K:
        if k["id"] in ids: continue
        ids.add(k["id"]);E=[tuple(sorted(p)) for p in itertools.combinations([b for b in k["breeds"] if b in S],2) if frozenset(p) not in have]
        if E: k["empty"]=[" x ".join(e) for e in E];U[k["id"]]=k
    json.dump(list(U.values()),open("data/wide.json","w"),indent=1,ensure_ascii=False)
    P={e for k in U.values() for e in k["empty"]};print("photos",len(U),"empty squares they could fill",len(P))
    seen=collections.Counter()
    for k in sorted(U.values(),key=lambda k:k["empty"]):
        q=(k["creator"],k["ev"][:60])
        seen[q]+=1
        if seen[q]==1: print("?" if k["guess"] else " ","+".join(k["breeds"]),"|",k["creator"],"|",k["ev"][:175])
