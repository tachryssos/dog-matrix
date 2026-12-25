import json,re,sys,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
from ov import token
W=json.load(open("data/wide.json"));pat=re.compile(sys.argv[1],re.I);pre=sys.argv[2];n={};K=[]
for k in W:
    q=(k["creator"] or "")+" "+k["ev"]
    if not pat.search(q): continue
    c=(k["creator"],k["ev"][:40]);n[c]=n.get(c,0)+1
    if n[c]>4: continue
    k["n"]=len(K);K.append(k)
tk=None
def get(k):
    f="data/reviewthumbs/"+re.sub(r"[^\w-]","_",k["id"])+".jpg";k["file"]=f
    if os.path.exists(f): return
    h={"User-Agent":"breed-photo-catalogue/0.1"}
    if k.get("ov"): u=f"https://api.openverse.org/v1/images/{k['id']}/thumb/?full_size=true";h["Authorization"]="Bearer "+tk
    else: u=re.sub(r"http://farm\d+\.staticflickr\.com","https://live.staticflickr.com",k["img"])
    try: open(f,"wb").write(urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=25).read())
    except Exception as e: k["err"]=str(e)[:60]
if any(k.get("ov") for k in K): tk=token()
with ThreadPoolExecutor(5) as x: list(x.map(get,K))
json.dump(K,open(f"data/wide_{pre}.json","w"),ensure_ascii=False);C=6;S=Image.new("RGB",(C*266,300*((len(K)+C-1)//C)),"white");d=ImageDraw.Draw(S)
for k in K:
    x,y=k["n"]%C*266,k["n"]//C*300
    try: im=Image.open(k["file"]).convert("RGB");im.thumbnail((260,262));S.paste(im,(x,y))
    except Exception as e: d.text((x,y+90),str(k.get("err") or e)[:40],fill="red")
    d.text((x,y+265),f"{k['n']} "+"+".join(b[:13] for b in k["breeds"][:3]),fill="black")
    print(k["n"],"+".join(k["breeds"]),"| fills",k["empty"],"|",k["creator"],"|",k["license_url"],"|",k["ev"][:120])
S.save(f"data/sheets/w_{pre}.jpg")
