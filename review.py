"""Fetch thumbnails for candidates and lay them out as numbered sheets. usage: review.py in.json prefix"""
import json,os,sys,time,urllib.request,urllib.error
from PIL import Image,ImageDraw
import io
def path(r,prefix):
    return f"data/reviewthumbs/{r['ov']['id'] if 'ov' in r else prefix+str(r['id'])}.jpg"
def sheets(R,prefix,cap=50):
    t0=time.time();bad=[]
    from concurrent.futures import ThreadPoolExecutor
    late=[];AUTH={}
    if any("openverse" in r["thumb"] for r in R):
        from ov import token
        AUTH={"Authorization":"Bearer "+token()}
    def get(r):
        f=path(r,prefix)
        if os.path.exists(f): return
        if time.time()-t0>cap: late.append(r["id"]);return
        try:
            q=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"breed-photo-catalogue/0.1",**(AUTH if u.startswith("https://api.openverse.org/") else {})}),timeout=12).read()
            try: b=q(r["thumb"])
            except urllib.error.HTTPError as e:
                if e.code!=424 or "ov" not in r or "wikimedia.org" in r["ov"]["url"]: raise # Wikimedia is throttling us; leave it alone
                b=q(r["ov"]["url"]) # Openverse couldn't make a thumbnail; ask the original host
            im=Image.open(io.BytesIO(b)).convert("RGB");im.thumbnail((640,640));im.save(f,quality=88);time.sleep(.3)
        except urllib.error.HTTPError as e:
            bad.append((r["id"],e.code))
            if e.code==429: time.sleep(min(20,int(e.headers.get("Retry-After") or 5))+1)
        except Exception as e: bad.append((r["id"],str(e)[:40]))
    # Wikimedia asks for one connection at a time; Openverse thumbnails allow 150 a minute
    with ThreadPoolExecutor(3 if "openverse" in R[0]["thumb"] else 1) as x: list(x.map(get,R))
    if late: print("time cap,",len(late),"left; rerun");return False
    S=165
    for k in range(0,len(R),63):
        im=Image.new("RGB",(9*S,7*(S+26)),"white");d=ImageDraw.Draw(im)
        for i,r in enumerate(R[k:k+63]):
            x,y=i%9*S,i//9*(S+26);f=path(r,prefix)
            if os.path.exists(f): t=Image.open(f);t.thumbnail((S-4,S-4));im.paste(t,(x,y))
            a,b=r["pair"].split(" x ");d.text((x+2,y+S-3),f"#{r['id']} {a[:20]}",fill="black");d.text((x+2,y+S+9),"x "+b[:22],fill="black")
        im.save(f"data/sheets/{prefix}{k//63+1}.jpg",quality=88)
    print(len(R),"candidates",(len(R)-1)//63+1,"sheets; failed",bad[:8]);return True
