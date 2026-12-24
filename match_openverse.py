"""Turn harvested metadata into breed-pair candidates, strongest evidence first."""
import json,re,collections
from aliases import PAT,NICK
import os
raw=json.load(open("data/openverse_raw.json"))
if os.path.exists("data/openverse_raw2.json"): raw={**json.load(open("data/openverse_raw2.json")),**raw}
have={r["pair"] for r in json.load(open("data/mix_candidates.json"))}
SUB=[("English Cocker Spaniel","Cocker Spaniel"),("Border Collie","Collie"),("Bearded Collie","Collie"),("Standard Schnauzer","Miniature Schnauzer"),("Giant Schnauzer","Miniature Schnauzer"),("French Bulldog","Bulldog"),("Bullmastiff","Mastiff"),("Neapolitan Mastiff","Mastiff"),("Tibetan Mastiff","Mastiff"),("Cardigan Welsh Corgi","Pembroke Welsh Corgi"),("Italian Greyhound","Greyhound"),("German Shorthaired Pointer","Pointer"),("German Wirehaired Pointer","Pointer"),("Miniature Bull Terrier","Bull Terrier"),("Staffordshire Bull Terrier","Bull Terrier"),("Parson Russell Terrier","Russell Terrier"),("Toy Fox Terrier","Smooth Fox Terrier"),("Wire Fox Terrier","Smooth Fox Terrier"),("Cavalier King Charles Spaniel","English Toy Spaniel"),("Icelandic Sheepdog","Shetland Sheepdog")]
SHELTER=re.compile(r"adopt|shelter|rescue|foster|humane|spca|petfinder|animalcontrol|animal control|homeless|pound\b",re.I)
MIX=re.compile(r"\b(mix|mixed|mixes|cross|crossed|crossbreed|hybrid|mutt|half|part|x|mongrel|mischling)\b|×",re.I)
NRE={n:re.compile(r"\b"+re.escape(n).replace(r"\ ",r"[ -]?")+r"s?\b",re.I) for n in NICK}
PIT=re.compile(r"(american )?pit ?-?bull( terrier)?s?|pitbulls?|apbt|\bpitt?ies?\b|\bpit (?=mix)|\bpit/",re.I)
def breeds(t):
    t=PIT.sub(' pitbull ',t)
    b={n for n,p in PAT.items() if p.search(t)}
    for big,small in SUB:
        if big in b: b.discard(small)
    return b
DOG=re.compile(r"\b(dogs?|pupp(y|ies)|pups?|canine|doggy|doggie|pooch|perros?|chiens?|hund|hunde|mutts?|k9|pets?|\w*doodle|\w*poo)\b",re.I)
C=[]
for i,x in raw.items():
    title=x["title"] or "";tags=" , ".join(x["tags"]);full=title+" , "+tags;score=0;pair=None
    nt=[NICK[n] for n,p in NRE.items() if p.search(title)];ng=[NICK[n] for n,p in NRE.items() if p.search(tags)]
    bt=breeds(title);ba=breeds(full)
    if len(bt)==2 and MIX.search(title): pair,score=tuple(bt),5
    elif len(set(map(tuple,nt)))==1: pair,score=nt[0],4
    elif len(set(map(tuple,ng)))==1: pair,score=ng[0],3
    elif len(ba)==2 and MIX.search(full): pair,score=tuple(ba),2
    if pair and score<5 and not DOG.search(full): continue
    if pair: C.append(dict(id=i,pair=" x ".join(sorted(pair)),score=score,nc="nc" in x["license"],shelter=bool(SHELTER.search(full)),**{k:x[k] for k in("title","creator","license","license_version","license_url","foreign_landing_url","url","thumbnail","width","height","tags")}))
C.sort(key=lambda c:(c["pair"],c["shelter"],-c["score"],-(c["width"] or 0)))
json.dump(C,open("data/openverse_candidates.json","w"),indent=1,ensure_ascii=False)
P=collections.defaultdict(list)
for c in C:P[c["pair"]].append(c)
new={p for p in P if p not in have}
print("images",len(raw),"candidates",len(C),"pairs",len(P),"new pairs",len(new),"| new without shelter",sum(any(not c["shelter"] for c in P[p]) for p in new),"| new with title evidence",sum(any(c["score"]>=4 for c in P[p]) for p in new))
