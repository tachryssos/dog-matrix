"""Scan Google's Open Images list (9M openly licensed Flickr photos, titles only) for mixes. Keeps only matching rows."""
import csv,html,io,json,os,re,threading,urllib.request
from yfcc_stems import STEMS
from match_yfcc import scan,NK,NICK
U="https://storage.googleapis.com/openimages/2018_04/image_ids_and_rotation.csv";SZ=3348497077;P=6
MW=re.compile(rb"mix|cross|half|hybrid|oodle|poo| x |puggle|weenie|cavachon|chug|shih|morkie|borador|shepsky|gerber",re.I);keep=[]
def go(k):
    a=SZ*k//P;b=min(SZ,SZ*(k+1)//P+4000);buf=b""
    while a<b:
        try:
            r=urllib.request.urlopen(urllib.request.Request(U,headers={"User-Agent":"breed-photo-catalogue/0.1","Range":f"bytes={a}-{b-1}"}),timeout=40)
            while True:
                d=r.read(1<<21)
                if not d: break
                a+=len(d);L=(buf+d).split(b"\n");buf=L.pop()
                blob=b"\n".join(L);low=blob.lower()
                if any(s in low for s in STEMS):
                    for l in L:
                        if MW.search(l):
                            x=l.lower()
                            if any(s in x for s in STEMS): keep.append(l)
        except Exception as e: print(k,"retry",str(e)[:60],flush=True)
    keep.append(buf)
T=[threading.Thread(target=go,args=(k,)) for k in range(P)];[t.start() for t in T];[t.join() for t in T]
rows={r[0]:r for r in csv.reader(io.StringIO("\n".join(l.decode("utf8","ignore") for l in keep))) if len(r)==12};K=[]
for r in rows.values():
    t=html.unescape(r[7]);P2={p for p,_ in scan(t)}
    if not P2: P2={tuple(sorted(NICK[y.lower()])) for y in NK.findall(t) if y.lower() in NICK and y.lower()!="chipin"}
    if len(P2)!=1: continue
    K.append(dict(pair=" x ".join(P2.pop()),ev=t[:160],id="flickr-"+r[3].rstrip("/").split("/")[-1],creator=r[6],license_url=r[4],page=r[3],img=r[10] or r[2]))
json.dump(K,open("data/openimages_matches.json","w"),indent=1,ensure_ascii=False);print("rows kept",len(rows),"mixes",len(K),"pairs",len({k["pair"] for k in K}))
