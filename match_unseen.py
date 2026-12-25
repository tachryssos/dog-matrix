"""Label unseen Wikimedia photos: filed under two parent breeds, a named-cross category, or text naming both."""
import json,re,sys
from match_yfcc import N,scan,NK,NICK
from match_full import loose
have={p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))};S={b["name"] for b in json.load(open("web/data/grid.json"))["breeds"]};seen=set(json.load(open("data/reviewed_ids.json")))
X={"american pit bull terrier":"Pit Bull","american staffordshire terrier":"Pit Bull","jack russell terrier":"Russell Terrier","husky":"Siberian Husky","siberian husky":"Siberian Husky","welsh corgi":"Pembroke Welsh Corgi","chow chows":"Chow Chow","shar-pei":"Chinese Shar-Pei","schnauzer":"Miniature Schnauzer","dobermann":"Doberman Pinscher","german shepherd dog":"German Shepherd Dog","pointer":"Pointer","shih tzu":"Shih Tzu","maltese":"Maltese"}
def par(c):
    m=re.match(r"(.+?) (hybrids|crossbreeds)$",c)
    if not m: return None
    k=m.group(1).lower();return X.get(k) or N.get(k) or N.get(k+" dog") or "*"+k
CN={"cockalier":("Cavalier King Charles Spaniel","Cocker Spaniel"),"dorgi":("Dachshund","Pembroke Welsh Corgi"),"jug (dog)":("Pug","Russell Terrier"),"shepweiler":("German Shepherd Dog","Rottweiler"),"cockatese":("Cocker Spaniel","Maltese"),"doxipoo":("Dachshund","Poodle"),"huskamute":("Alaskan Malamute","Siberian Husky"),"mal-shi":("Maltese","Shih Tzu"),"chiweenie":("Chihuahua","Dachshund"),"lhasa poo":("Lhasa Apso","Poodle"),"peke-a-tese":("Maltese","Pekingese"),"texas heeler":("Australian Cattle Dog","Australian Shepherd"),"beaglier":("Beagle","Cavalier King Charles Spaniel"),"pugalier":("Cavalier King Charles Spaniel","Pug"),"cavachon":("Bichon Frise","Cavalier King Charles Spaniel"),"pitador (labrabull)":("Labrador Retriever","Pit Bull"),"spanador":("Cocker Spaniel","Labrador Retriever")}
O=[];semi=[]
for a in json.load(open("data/commons_unseen.json")):
    if "commons-"+a["file"] in seen or "ND" in (a["license"] or ""): continue
    t=re.sub(r"[_-]+"," ",a["file"].rsplit(".",1)[0])+" . "+a["desc"];P={par(c) for c in a["cats"]}-{None};nk={tuple(sorted(NICK[c.lower()])) for c in a["cats"] if c.lower() in NICK}|{tuple(sorted(CN[c.lower()])) for c in a["cats"] if c.lower() in CN}
    s={p for p,_ in scan(t)};why=None
    if len(P)==2 and not any(x[0]=="*" for x in P): pair,why=tuple(sorted(P)),"2 cats"
    elif len(nk)==1: pair,why=next(iter(nk)),"named"
    elif len(s)==1: pair,why=next(iter(s)),"text"
    elif loose(t): pair,why=loose(t)[0],"loose"
    if why:
        p=" x ".join(pair)
        if p not in have and set(pair)<=S: O.append(dict(pair=p,why=why,**a))
    elif len(P)==1 and next(iter(P)) in S: semi.append((next(iter(P)),a))
if __name__=="__main__":
    json.dump(O,open("data/review_unseen.json","w"),indent=1,ensure_ascii=False);print("photos",len(O),"pairs",len({o["pair"] for o in O}),"one-parent only",len(semi))
    for o in sorted(O,key=lambda o:o["pair"]): print(o["pair"],"|",o["why"],"|",o["file"][:60],"|",o["license"],"|"," ".join(o["desc"].split())[:140])
    print("=====")
    for b,a in semi: print(b,"|",a["file"][:55],"|"," ".join(a["desc"].split())[:130])
