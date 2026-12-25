"""Scan the full public 100M-record Flickr archive database (65 GB) as a stream; keep only records naming a breed and a mix word. Resumable."""
import json,os,re,threading,time,urllib.request,queue
from yfcc_stems import STEMS
U="https://multimedia-commons.s3-us-west-2.amazonaws.com/tools/etc/yfcc100m_dataset.sql";SZ=65644027904;C=32<<20
os.makedirs("data/yfcc_full",exist_ok=True);PG=b"http://www.flickr.com/photos/"
MIX=re.compile(rb"mix|cross|half|part[+-]|hybrid|oodle|poo|\+x\+|puggle|chiweenie|%2f")
todo=[i for i in range(SZ//C+1) if not os.path.exists(f"data/yfcc_full/{i}.bin")];Q=queue.Queue();[Q.put(i) for i in todo]
T0=time.time();got=[0];kept=[0];L=threading.Lock()
def scan(d):
    l=d.lower();out={}
    for s in STEMS:
        p=l.find(s)
        while p>=0:
            u=l.find(PG,p,p+7000)
            if u<0: p=l.find(s,p+1);continue
            if u not in out:
                a=max(l.rfind(b"/2.0/",max(0,u-7000),p),l.rfind(b"/publicdomain/",max(0,u-7000),p),u-7000,0);out[u]=(a,u+420) if MIX.search(l,a,u) else None
            p=l.find(s,u)
    return [d[a:b] for a,b in(v for v in out.values() if v)]
def work():
    while True:
        try: i=Q.get_nowait()
        except queue.Empty: return
        for k in range(40):
            try:
                a=i*C;r=urllib.request.urlopen(urllib.request.Request(U,headers={"User-Agent":"breed-photo-catalogue/0.1","Range":f"bytes={a}-{min(SZ,a+C+8000)-1}"}),timeout=60);d=r.read()
                if len(d)<min(SZ,a+C+8000)-a: raise OSError("short read")
                R=scan(d);open(f"data/yfcc_full/{i}.tmp","wb").write(b"\n@@REC@@\n".join(R));os.replace(f"data/yfcc_full/{i}.tmp",f"data/yfcc_full/{i}.bin")
                with L: got[0]+=1;kept[0]+=len(R)
                break
            except Exception as e: print("retry",i,str(e)[:70],flush=True);time.sleep(min(60,5*(k+1)))
W=[threading.Thread(target=work) for _ in range(20)];[w.start() for w in W]
while any(w.is_alive() for w in W):
    time.sleep(30);print(f"{len(todo)-got[0]} chunks left of {SZ//C+1}; {got[0]*C/1e6/(time.time()-T0):.0f} MB/s; kept {kept[0]}",flush=True)
print("full scan done",all(os.path.exists(f"data/yfcc_full/{i}.bin") for i in range(SZ//C+1)))
