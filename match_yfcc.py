"""Find mixes in the filtered Flickr archive lines. Both breeds must be written together as one mix, or as a known nickname."""
import csv,glob,html,json,re,sys,urllib.parse
from aliases import ALIAS,NICK
csv.field_size_limit(10**9)
COL="photoid uid unickname datetaken dateuploaded capturedevice title description usertags machinetags longitude latitude accuracy pageurl downloadurl licensename licenseurl serverid farmid secret secretoriginal ext marker".split()
S=set(json.load(open("data/shortlist.json")));B=[]
for b,A in ALIAS.items():
    for a in A: B.append((a,b))
B+=[("bordercollie","Border Collie"),("shepherd","German Shepherd Dog?"),("springer spanial","English Springer Spaniel"),("pomerian","Pomeranian"),("pom","Pomeranian"),("staff","Staffordshire Bull Terrier"),("shitzu","Shih Tzu"),("shih tsu","Shih Tzu"),("shitz tzu","Shih Tzu"),("chihuaha","Chihuahua"),("rotweiler","Rottweiler"),("dachsund","Dachshund"),("aussie","Australian Shepherd"),("cardigan corgi","Cardigan Welsh Corgi")]
B+=[(x,"*other") for x in("bulldog","english bulldog","american bulldog","terrier","hound","spaniel","coonhound","basset","basset hound","bull terrier","border terrier","rat terrier","fox terrier","wolf","coyote","dingo","kelpie","catahoula","setter","irish setter","retriever","sheepdog","old english sheepdog","giant schnauzer","standard schnauzer","belgian shepherd","white shepherd","cairn","westie","dalmatian","weimaraner","vizsla","samoyed","shepherd")]
N=dict(sorted(B,key=lambda t:len(t[0])));N["border collie"]="Border Collie"
alt="|".join(re.escape(a).replace(r"\ ","[ -]?") for a in sorted(N,key=len,reverse=True))
W=rf"(?:(?:miniature|mini|toy|standard|black|yellow|chocolate|white|american|english|purebred|pure bred|full|brindle)[ -])*(?P<%s>{alt})s?"
sep=r"\s*(?:/|\\|\+|&(?:amp;)?|,?\s*and(?: an?)?|-|x|×|,|cross(?:ed)?(?: with)?(?: an?)?|mix(?:ed)?(?: with)?(?: an?)?|\s)\s*";mixw=r"[ ,-]*(?:dog |puppy |pup )?(?:mix(?:ed|es|ture)?|cross(?:es|breed|bred)?|hybrid|x\b)"
b0=r"(?<![a-z])";e0=r"(?![a-z])"
P=[rf"{b0}{W%'a'}{sep}{W%'b'}{e0}{mixw}",rf"{b0}{W%'a'}\s*(?:x|×|cross(?:ed)?(?: with)?(?: an?)?|mixed with(?: an?)?|mix with(?: an?)?)\s+{W%'b'}{e0}",
   rf"(?:mix|cross|mixture|combination|hybrid)(?:ed breed)? (?:of|between|with)(?: an?| the)? {W%'a'}\s*(?:and|&|/|x|with|,)\s*(?:an? )?{W%'b'}{e0}",
   rf"(?:half|part|1/2|50%)[ -]+{W%'a'}\W+(?:and |& )?(?:half|part|1/2|50%)[ -]+{W%'b'}{e0}"]
P=[re.compile(p,re.I) for p in P];NK=re.compile(r"(?<![a-z])("+"|".join(sorted((n for n in NICK if len(n)>5),key=len,reverse=True))+r")s?(?![a-z])",re.I)
DOG=re.compile(r"\b(dogs?|pupp(y|ies)|pups?|canine|doggy|doggie|pooch|mutts?|leash|breed|vet|adopt)\b",re.I)
norm=lambda a:N.get(re.sub(r"[ -]+"," ",a.lower())) or N.get(re.sub(r"[ -]+","",a.lower()))
HAS=re.compile(r'mix|cross|half|part[ -]|hybrid|combination|\bx\b|×',re.I)
def scan(t):
    out=set();third=False
    if not HAS.search(t): return out
    t=t[:4000]
    for p in P:
        for m in p.finditer(t):
            a,b=norm(m.group("a")),norm(m.group("b"));pre=t[max(0,m.start()-26):m.start()].lower();post=t[m.end():m.end()+22].lower()
            if not a or not b or a==b: continue
            if re.search(r"("+alt+r")s?\s*(/|,|and|&|x|-| )\s*$",pre) or re.match(r"\s*(/|x |and |with |&)\s*(an? )?("+alt+r")(?![a-z])",post): third=True;continue # three breeds
            if "*" in a+b or "?" in a+b: continue
            out.add((tuple(sorted((a,b))),t[max(0,m.start()-50):m.end()+50]))
    return out
def rows():
    seen=set()
    for f in sorted(glob.glob("data/yfcc_part_*.csv")):
        for r in csv.reader((l.replace("\0","") for l in open(f,errors="ignore"))):
            if len(r)<len(COL) or r[0] in seen: continue
            seen.add(r[0]);yield dict(zip(COL,r))
if __name__=="__main__":
    have={p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))};n=0;K=[]
    for r in rows():
        n+=1;u=lambda s:html.unescape(re.sub(r"<[^>]+>"," ",urllib.parse.unquote_plus(s or "")))
        ti,de,tg=u(r["title"]),u(r["description"]),u(r["usertags"]);t=ti+" . "+de;o=scan(t);ev=""
        if len({p for p,_ in o})==1: pair,ev=next(iter(o))
        else:
            if o: continue
            q={tuple(sorted(NICK[m.lower()])) for m in NK.findall(t+" , "+tg) if m.lower() in NICK}
            if len(q)!=1 or not DOG.search(t+" , "+tg.replace(","," , ")): continue
            pair=q.pop();ev="nick: "+NK.search(t+" , "+tg).group(0)+" | "+ti[:60]
        if "NoDerivs" in r["licensename"] or "nd" in r["licenseurl"].split("/")[-3:-2][0:1].__str__() or r["marker"]=="1": continue
        K.append(dict(pair=" x ".join(pair),ev=" ".join(ev.split()),title=ti,id="flickr-"+r["photoid"],creator=u(r["unickname"]),licname=r["licensename"],license_url=r["licenseurl"],page=r["pageurl"],img=r["downloadurl"]))
    json.dump(K,open("data/yfcc_matches.json","w"),indent=1,ensure_ascii=False)
    new={k["pair"] for k in K if k["pair"] not in have};ins={p for p in new if set(p.split(" x "))<=S}
    print("dog lines",n,"| mixes",len(K),"| pairs",len({k['pair'] for k in K}),"| new pairs",len(new),"| new within shortlist",len(ins))
    if "-v" in sys.argv:
        for k in sorted(K,key=lambda k:k["pair"]):
            if k["pair"] in ins: print(k["pair"],"|",k["ev"][:150],"|",k["licname"][:45])
