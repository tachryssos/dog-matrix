"""Stream the public 15M-record Flickr archive listing (10 GB) and keep only lines naming a dog breed. Nothing else is stored."""
import sys,time,urllib.request,threading,json
U="https://huggingface.co/datasets/mehdidc/yfcc15m/resolve/main/yfcc15m.csv"
STEMS=[s.encode() for s in "akita,malamute,eskimo+dog,american+eskimo,eskie,heeler,cattle+dog,cattledog,australian+shepherd,australianshepherd,aussie+shep,beagle,bernese,bichon,border+collie,bordercollie,boston+terrier,bostonterrier,boxer,cavalier,chihuahua,shar+pei,sharpei,shar-pei,chow+,cocker,collie,dachshund,doxie,weiner,doberman,springer,french+bulldog,frenchbulldog,frenchie,german+shep,germanshep,gsd,alsatian,golden+retriever,goldenretriever,great+dane,greatdane,greyhound,labrador,lab+mix,labmix,lhasa,maltese,mastiff,schnauzer,newfoundland+,newfie,papillon,pekingese,pekinese,corgi,pit+bull,pitbull,pointer,pomeranian,poodle,pug+,pugs,ridgeback,rottweiler,rottie,jack+russell,jackrussell,shih,sheltie,shiba,husky,staffordshire,staffy,staffie,whippet,yorkie,yorkshire+terrier,oodle,puggle,chiweenie,pinscher,min+pin".split(",")]
SZ=int(urllib.request.urlopen(urllib.request.Request(U,method="HEAD",headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=30).headers["Content-Length"])
N=6;P=SZ//N+1;done=[0]*N;kept=[0]*N;T0=time.time();CAP=float(sys.argv[1]) if len(sys.argv)>1 else 1e9
def work(i):
    a,b=i*P,min(SZ,(i+1)*P+300000);pos=a;out=open(f"data/yfcc_part_{i}.csv","wb");tail=b"";tries=0 # overlap so no line is lost at a seam
    while pos<b and time.time()-T0<CAP and tries<30:
        try:
            r=urllib.request.urlopen(urllib.request.Request(U,headers={"User-Agent":"breed-photo-catalogue/0.1","Range":f"bytes={pos}-{b-1}"}),timeout=60)
            while time.time()-T0<CAP:
                c=r.read(4<<20)
                if not c: break
                pos+=len(c);done[i]=pos-a;d=tail+c;k=d.rfind(b"\n")+1;tail=d[k:];d=d[:k];l=d.lower();hit=set()
                for s in STEMS:
                    p=l.find(s)
                    while p>=0:
                        e=l.find(b"\n",p);hit.add((l.rfind(b"\n",0,p)+1,e));p=l.find(s,e)
                for x,y in sorted(hit): out.write(d[x:y+1])
                kept[i]+=len(hit)
        except Exception as e: tries+=1;print("retry",i,str(e)[:80],flush=True);time.sleep(3)
    out.close()
W=[threading.Thread(target=work,args=(i,)) for i in range(N)];[w.start() for w in W]
while any(w.is_alive() for w in W):
    time.sleep(10);g=sum(done);print(f"{g/1e9:.2f} of {SZ/1e9:.2f} GB, {g/1e6/(time.time()-T0):.0f} MB/s, kept {sum(kept)}",flush=True)
print("stream done",sum(done)>=SZ)
