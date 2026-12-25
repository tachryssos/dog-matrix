import json,re,html,urllib.parse,collections,sys
from match_yfcc import rows
import match_yfcc as Y
g=json.load(open("web/data/grid.json"));NM=[b["name"] for b in g["breeds"]];S=set(NM);have={frozenset((NM[r],NM[c])) for r,c,_ in g["cells"]};seen=set(json.load(open("data/reviewed_ids.json")))
# close relatives folded into a breed already shown
R={"english cocker":"Cocker Spaniel","english cocker spaniel":"Cocker Spaniel","cardigan":"Pembroke Welsh Corgi","cardigan corgi":"Pembroke Welsh Corgi","standard schnauzer":"Miniature Schnauzer","giant schnauzer":"Miniature Schnauzer","german shorthaired pointer":"Pointer","gsp":"Pointer","german wirehaired pointer":"Pointer","bullmastiff":"Mastiff","bull mastiff":"Mastiff","neapolitan mastiff":"Mastiff","dogue de bordeaux":"Mastiff","amstaff":"Pit Bull","american staffordshire terrier":"Pit Bull","american bully":"Pit Bull","italian greyhound":"Greyhound","iggy":"Greyhound","parson russell":"Russell Terrier","belgian malinois":"German Shepherd Dog","malinois":"German Shepherd Dog","american eskimo":"Pomeranian","klee kai":"Siberian Husky","springer":"English Springer Spaniel","welsh springer":"English Springer Spaniel","kelpie":"Australian Cattle Dog","mcnab":"Border Collie","english shepherd":"Collie","cairn":"Yorkshire Terrier","havanese":"Bichon Frise","coton":"Bichon Frise"}
base={k:v for k,v in Y.N.items()};D=dict(base);D.update(R)
alt="|".join(re.escape(a).replace(r"\ ","[ -]?") for a in sorted(D,key=len,reverse=True));B=re.compile(rf"(?<![a-z])({alt})(?:s|es)?(?![a-z])",re.I)
F={"alano":"Mastiff","schäferhund":"German Shepherd Dog","pastor aleman":"German Shepherd Dog","pastor alemán":"German Shepherd Dog","berger allemand":"German Shepherd Dog","pastore tedesco":"German Shepherd Dog","dackel":"Dachshund","teckel":"Dachshund","bassotto":"Dachshund","pudel":"Poodle","caniche":"Poodle","barboncino":"Poodle","mops":"Pug","carlino":"Pug","cocker":"Cocker Spaniel","caniches":"Poodle","dogge":"Great Dane","windhund":"Greyhound","galgo":"Greyhound","lévrier":"Greyhound","labrador":"Labrador Retriever","bobtail":None}
EN=re.compile(r"\b(mix(ed)?|cross(ed|breed)?|half|hybrid)\b|\b[a-z]+ x [a-z]+",re.I);FO=re.compile(r"mischling|misch(e|ung)|cruce|cruza|mestiz|crois[ée]|incrocio|meticci|kruising|blandras|cruzad|raza mezcla|mezcla",re.I)
fa="|".join(re.escape(a) for a in sorted(F,key=len,reverse=True));BF=re.compile(rf"(?<!\w)({alt}|{fa})s?(?!\w)",re.I)
key=lambda a,T:T.get(re.sub(r"[ -]+"," ",a.lower())) or T.get(re.sub(r"[ -]+","",a.lower()))
A=collections.defaultdict(list);C=collections.defaultdict(list);u=lambda s:html.unescape(re.sub(r"<[^>]+>"," ",urllib.parse.unquote_plus(s or "")));T2=dict(D);T2.update(F)
for r in rows():
    if "NoDerivs" in r["licensename"] or r["marker"]=="1": continue
    t=u(r["title"])+" . "+u(r["description"])[:2500]
    e,f=EN.search(t),FO.search(t)
    if not(e or f): continue
    for s in re.split(r"(?<=[.!?\n])\s",t):
        for rx,bx,tb,out in((EN,B,D,A),(FO,BF,T2,C)):
            m=rx.search(s)
            if not m: continue
            b={key(x,tb) for x in bx.findall(s)}-{None};b={x for x in b if "*" not in x and "?" not in x}
            if len(b)==2 and b<=S and frozenset(b) not in have: out[" x ".join(sorted(b))].append((r["photoid"],s[:170].replace("\n"," ")))
for n,o in(("RELATIVES",A),("FOREIGN",C)):
    print(n,"pairs",len(o))
    for p,v in sorted(o.items()): print("  ",p,len(v),"|",v[0][1])
