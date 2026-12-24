import json,os
from PIL import Image,ImageDraw,ImageOps
from thumbs import slug
B=json.load(open("data/breeds.json"));os.makedirs("data/sheets",exist_ok=True);S=170;n=0
for k in range(0,len(B),54):
    im=Image.new("RGB",(9*S,6*(S+16)),"white");d=ImageDraw.Draw(im)
    for i,b in enumerate(B[k:k+54]):
        x,y=i%9*S,i//9*(S+16);f=f"data/thumbs/{slug(b['name'])}.jpg"
        if os.path.exists(f): im.paste(ImageOps.fit(Image.open(f).convert("RGB"),(S-4,S-4)),(x,y));n+=1
        d.text((x+2,y+S-3),b["name"][:28],fill="black")
    im.save(f"data/sheets/{k//54+1}.jpg",quality=85)
print("tiles",n,"of",len(B))
