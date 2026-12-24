import json,os
from PIL import Image,ImageDraw
R=json.load(open("data/mix_candidates.json"));S=165
for k in range(0,len(R),63):
    im=Image.new("RGB",(9*S,7*(S+26)),"white");d=ImageDraw.Draw(im)
    for i,r in enumerate(R[k:k+63]):
        x,y=i%9*S,i//9*(S+26);f=f"data/mixthumbs/{r['id']}.jpg"
        if os.path.exists(f):
            t=Image.open(f).convert("RGB");t.thumbnail((S-4,S-4));im.paste(t,(x,y))
        a,b=r["pair"].split(" x ");d.text((x+2,y+S-3),f"#{r['id']} {a[:20]}",fill="black");d.text((x+2,y+S+9),"x "+b[:22],fill="black")
    im.save(f"data/sheets/mix{k//63+1}.jpg",quality=85)
