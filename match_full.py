"""Match mixes in the records kept from the full Flickr archive scan."""
import glob,html,json,re,urllib.parse
from multiprocessing import Pool
from match_yfcc import scan,NK,NICK,DOG
import sys
from match_yfcc import N
LOOSE="--loose" in sys.argv
_alt="|".join(re.escape(a).replace(r"\ ","[ -]?") for a in sorted(N,key=len,reverse=True));_B=re.compile(rf"(?<![a-z])({_alt})s?(?![a-z])",re.I);_M=re.compile(r"\b(mix(ed)?|cross(ed|breed)?|half|part|hybrid|mutt)\b",re.I)
_n=lambda a:N.get(re.sub(r"[ -]+"," ",a.lower())) or N.get(re.sub(r"[ -]+","",a.lower()))
def loose(t):
    """one sentence with a mix word and exactly two breeds; every hit is read by eye before use"""
    for s in re.split(r"(?<=[.!?\n])\s",t[:4000]):
        if _M.search(s):
            b={_n(m) for m in _B.findall(s)}-{None}
            if len(b)==2 and not any("*" in x or "?" in x for x in b): return tuple(sorted(b)),s[:230]
PG=b"http://www.flickr.com/photos/"
R1=re.compile(r"http://www\.flickr\.com/photos/([^/]+)/(\d+)/(http://farm\d+\.staticflickr\.com/\d+/\d+_[0-9a-f]+\.(?:jpg|png|gif))(.*?License)(http://creativecommons\.org/[a-z/\-0-9.]+?/(?:\d\.\d|1\.0)/)",re.S)
LONG=re.compile("("+"|".join(sorted((n for n in NICK if len(n)>=8 and " " not in n),key=len,reverse=True))+r")s?(?![a-z])",re.I)
def text(b): return html.unescape(re.sub(r"<[^>]+>"," ",urllib.parse.unquote_plus(b.decode("utf8","ignore"))))
def one(f):
    out={};n=0
    for r in open(f,"rb").read().split(b"\n@@REC@@\n"):
        n+=1;start=0
        # a kept piece can hold parts of neighbouring records: read each one with only its own text
        for x in re.finditer(re.escape(PG),r):
            u=x.start()
            if r[max(0,u-1):u] in(b'"',b"="): continue
            m=R1.match(r[u:u+430].decode("latin1"))
            if not m: continue
            seg=r[start:u];start=u+len(m.group(0).encode("latin1"))
            if "nd" in m.group(5).split("/")[4].split("-"): continue
            who="";k=None
            for k in re.finditer(rb"@N\d\d(.{0,120}?)\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d\d{9,10}",seg,re.S): pass
            if k: who=text(k.group(1)).strip();seg=seg[k.end():]
            t=text(seg);t=re.sub(r"([a-z.!?)])([A-Z])",r"\1 . \2",t)
            o=scan(t);P={p for p,_ in o}
            if len(P)==1: pair,ev=next(iter(o))
            elif P: continue
            elif LOOSE:
                h=loose(t)
                if not h: continue
                pair,ev=h
            else:
                N=[y for y in NK.findall(t)+LONG.findall(t) if y.lower() in NICK and y.lower()!="chipin"]
                q={tuple(sorted(NICK[y.lower()])) for y in N}
                if len(q)!=1 or not re.search(r"dog|pupp|canine|mutt|leash|breed",t,re.I): continue
                pair=q.pop();ev="nick: "+N[0]+" | "+t[:90]
            out[m.group(2)]=dict(pair=" x ".join(pair),ev=" ".join(ev.split()),id="flickr-"+m.group(2),creator=who or m.group(1),license_url=m.group(5),page=f"http://www.flickr.com/photos/{m.group(1)}/{m.group(2)}/",img=m.group(3))
    return n,list(out.values())
if __name__=="__main__":
    F=glob.glob("data/yfcc_full/*.bin")
    with Pool(5) as p: X=p.map(one,F,chunksize=4)
    K={k["id"]:k for _,o in X for k in o};json.dump(list(K.values()),open("data/yfcc_full_loose.json" if LOOSE else "data/yfcc_full_matches.json","w"),indent=1,ensure_ascii=False)
    print("chunks",len(F),"records",sum(n for n,_ in X),"mixes",len(K),"pairs",len({k["pair"] for k in K.values()}))
