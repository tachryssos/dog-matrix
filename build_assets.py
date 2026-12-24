# Builds web/public images + web/data/grid.json from reviewed photos.
# Focus = (x, y, zoom): crop position 0..1 along each axis, zoom >1 crops tighter.
import json,os,math
from PIL import Image,ImageDraw
from thumbs import slug
X=dict
BF={k:(v if isinstance(v,tuple) else (v,.4,1)) for k,v in {"Cocker Spaniel":.85,"American Water Spaniel":.2,"Barbet":.3,"Curly-Coated Retriever":.1,"English Springer Spaniel":.3,"Labrador Retriever":.1,"Irish Red and White Setter":.15,"Irish Wolfhound":.1,"Sussex Spaniel":1,"Basset Hound":.2,"Bloodhound":1,"Dachshund":1,"American English Coonhound":0,"English Cocker Spaniel":.3,"Flat-Coated Retriever":.15,"Otterhound":.2,"Wirehaired Pointing Griffon":(.5,.1,1),"Harrier":(.5,.1,1),"Golden Retriever":.9,"Beagle":.25,"Lagotto Romagnolo":.15,"Chesapeake Bay Retriever":.3,"Bracco Italiano":.3,"Bluetick Coonhound":.2,"Petit Basset Griffon Vendéen":1,"Doberman Pinscher":1,"Cane Corso":(.7,.1,1),"Mastiff":.05,"Neapolitan Mastiff":1,"Newfoundland":(.5,.1,1),"Rottweiler":0,"Siberian Husky":1,"Standard Schnauzer":.05,"St. Bernard":1,"Giant Schnauzer":.05,"Bull Terrier":.05,"Border Terrier":.3,"Dandie Dinmont Terrier":1,"Black Russian Terrier":.3,"Portuguese Water Dog":1,"Boerboel":.2,"Whippet":.1,"Chinook":.2,"Treeing Walker Coonhound":.3,"Great Dane":.3,"Cairn Terrier":(.1,.8,1.4),"German Pinscher":(.6,.3,1.2),"Komondor":.3,"Sloughi":(.5,.1,1),"Airedale Terrier":.3,"American Hairless Terrier":(.5,.1,1),"Norwich Terrier":(.15,.5,1.4),"Shih Tzu":1,"Lhasa Apso":0,"Havanese":.85,"Soft Coated Wheaten Terrier":1,"Cavalier King Charles Spaniel":.05,"Welsh Terrier":.3,"Sealyham Terrier":.05,"Boston Terrier":.2,"Chow Chow":.2,"Manchester Terrier":.2,"Affenpinscher":1,"Silky Terrier":.8,"English Toy Spaniel":(.5,.1,1),"Staffordshire Bull Terrier":(.5,.1,1),"Wire Fox Terrier":.2,"Skye Terrier":.2,"Parson Russell Terrier":.2,"Löwchen":.35,"Glen of Imaal Terrier":(.43,.85,1.4),"Smooth Fox Terrier":.9,"Kerry Blue Terrier":.8,"Beauceron":0,"Berger Picard":0,"Border Collie":1,"Bouvier des Flandres":.1,"Briard":1,"Cardigan Welsh Corgi":1,"Collie":.05,"Belgian Malinois":(.5,.2,1),"Belgian Sheepdog":.9,"Belgian Tervuren":(1,.1,1.1),"Akita":0,"Finnish Lapphund":.1,"German Shepherd Dog":.2,"Old English Sheepdog":.05,"Polish Lowland Sheepdog":.2,"Puli":.9,"Pumi":.15,"Mudi":.05,"Pyrenean Shepherd":.9,"Belgian Laekenois":(.2,.1,1),"Bergamasco Sheepdog":.3,"Bearded Collie":.2,"Xoloitzcuintli":.3,"Shiba Inu":.2}.items()}
c=.5
MIX={0:(c,.5,1.3),1:(.8,c,1),2:(c,.3,1),3:(c,.15,1),8:(c,c,1),9:(.4,c,1),10:(.4,c,1),11:(.6,.2,1),15:(c,.3,1),18:(c,.3,1),20:(c,.2,1),22:(.4,c,1),23:(.7,c,1),26:(c,.3,1),28:(c,c,1.2),31:(c,.2,1),32:(c,c,1),33:(.4,.3,1),34:(c,c,1),35:(.6,.6,1.4),36:(c,.15,1),39:(0,c,1),42:(c,.2,1),46:(.2,.3,1),50:(.6,.4,1),53:(.4,.3,1),54:(.6,c,1),55:(c,c,1),56:(.8,c,1),58:(.4,c,1),60:(.3,c,1),62:(c,.4,1),63:(.1,c,1),64:(.5,c,1),65:(c,c,1),68:(c,.15,1),70:(.75,c,1),73:(.8,c,1),76:(.4,c,1),77:(.5,c,1),80:(.45,.1,1.8),81:(.7,c,1),82:(.1,c,1.1),85:(.8,.2,1),87:(c,.4,1.2),88:(.2,c,1),89:(c,.3,1),91:(.4,c,1),93:(.3,c,1),95:(.4,c,1),98:(.4,c,1),100:(c,.6,1),103:(c,c,1),105:(.4,c,1),107:(c,c,1),108:(.6,c,1),111:(c,.1,1),112:(c,.1,1),113:(c,.3,1),116:(c,c,1.2),117:(c,.4,1),118:(c,.4,1),119:(c,c,1),123:(.3,c,1),124:(1,c,1),125:(.2,c,1),126:(c,.2,1),130:(.6,c,1.1),133:(.4,c,1),135:(c,.4,1),137:(.5,c,1),140:(.4,.2,1),141:(.65,.4,1.4),143:(.3,c,1),147:(.2,.1,1),148:(.9,c,1),149:(.5,c,1),151:(.1,.7,1.5),152:(c,.1,1),153:(.4,.1,1),154:(c,c,1),156:(.3,c,1),159:(c,.4,1),160:(.1,.4,1),161:(c,.3,1),164:(.3,c,1),165:(.4,c,1),167:(c,c,1),170:(.5,c,1),173:(.5,c,1),174:(c,.3,1),178:(c,c,1),179:(c,c,1),181:(.3,c,1),183:(.45,.5,1.6),185:(.65,.55,2),187:(.3,.1,1),188:(.4,c,1),190:(.2,c,1),191:(.5,c,1),195:(.4,c,1),196:(.4,c,1),197:(.8,c,1),200:(c,.5,1.2),201:(c,.4,1),202:(c,.1,1),204:(c,.3,1),207:(.5,c,1.4),208:(.6,c,1),211:(.5,.2,1),213:(.6,.3,1),216:(.5,c,1),217:(.7,c,1),218:(c,c,1),220:(.9,c,1),221:(.2,c,1),224:(c,.3,1),225:(.4,c,1),229:(c,c,1),231:(.4,c,1),234:(.6,c,1),237:(c,.2,1),240:(c,.2,1),243:(.4,.3,1),245:(.3,c,1),249:(.5,c,1),250:(c,c,1)}
# Which side of the photo each dog's head is on (unlisted = left)
RIGHT=set("Affenpinscher|Brittany|Clumber Spaniel|Cocker Spaniel|Golden Retriever|Gordon Setter|Nederlandse Kooikerhondje|Sussex Spaniel|Weimaraner|Basenji|Black and Tan Coonhound|Bloodhound|Borzoi|Dachshund|Petit Basset Griffon Vendéen|Plott Hound|Portuguese Podengo Pequeno|Saluki|Scottish Deerhound|Bernese Mountain Dog|Cane Corso|Danish-Swedish Farmdog|Doberman Pinscher|Great Pyrenees|Greater Swiss Mountain Dog|Neapolitan Mastiff|Portuguese Water Dog|Samoyed|Siberian Husky|St. Bernard|Bedlington Terrier|Dandie Dinmont Terrier|Glen of Imaal Terrier|Kerry Blue Terrier|Lakeland Terrier|Miniature Bull Terrier|Smooth Fox Terrier|Soft Coated Wheaten Terrier|Brussels Griffon|English Toy Spaniel|Havanese|Italian Greyhound|Japanese Chin|Miniature Pinscher|Papillon|Pug|Shih Tzu|Silky Terrier|Toy Fox Terrier|American Eskimo Dog|Bichon Frise|Chinese Shar-Pei|Dalmatian|Finnish Spitz|Norwegian Lundehund|Tibetan Terrier|Australian Cattle Dog|Belgian Sheepdog|Belgian Tervuren|Border Collie|Briard|Cardigan Welsh Corgi|Entlebucher Mountain Dog|Icelandic Sheepdog|Puli|Pyrenean Shepherd|Spanish Water Dog|Swedish Vallhund".split("|"))
MIDDLE=set("Boykin Spaniel|English Cocker Spaniel|Wirehaired Pointing Griffon|Afghan Hound|Azawakh|English Foxhound|Grand Basset Griffon Vendéen|Harrier|Dogo Argentino|German Pinscher|Kuvasz|Newfoundland|Cairn Terrier|Irish Terrier|Norwich Terrier|Russell Terrier|Scottish Terrier|Staffordshire Bull Terrier|Biewer Terrier|Pekingese|Belgian Malinois|Miniature American Shepherd".split("|"))
def front(tile,name):
    """Head-side half of a square tile, turned so the head is on the left."""
    s=tile.width;h=s//2
    if name in MIDDLE: return tile.crop((s//4,0,s//4+h,s))
    if name in RIGHT: tile=tile.transpose(Image.FLIP_LEFT_RIGHT)
    return tile.crop((0,0,h,s))
def crop(f,foc,s):
    im=Image.open(f).convert("RGB");w,h=im.size;k=min(w,h)/foc[2];x=(w-k)*foc[0];y=(h-k)*foc[1]
    return im.resize((s,s),Image.LANCZOS,(x,y,x+k,y+k))
if __name__=="__main__":
    B=sorted(json.load(open("data/breeds.json")),key=lambda b:b["name"].replace("ö","o"));idx={b["name"]:i for i,b in enumerate(B)};N=len(B)
    R={r["id"]:r for r in json.load(open("data/mix_candidates.json"))};M=[R[i] for i in MIX if i in R]
    assert len({m["pair"] for m in M})==len(M),"duplicate pair"
    P="web/public";os.makedirs(P+"/photos",exist_ok=True);os.makedirs("web/data",exist_ok=True)
    T=128;COL=16;cr=lambda r:dict(artist=" ".join((r.get("artist") or "Unknown").split())[:160],license=r["license"],licenseUrl=r.get("license_url"),source=r["source"])
    def atlas(items,name):
        A=Image.new("RGB",(COL*T,math.ceil(len(items)/COL)*T))
        for i,(f,foc,out) in enumerate(items):
            A.paste(crop(f,foc,T),(i%COL*T,i//COL*T));im=Image.open(f).convert("RGB");im.save(f"{P}/photos/{out}.webp",quality=82)
        A.save(f"{P}/{name}.webp",quality=80)
    bi=[(f"data/thumbs/{slug(b['name'])}.jpg",BF.get(b["name"],(c,.4,1)),slug(b["name"])) for b in B]
    mi=[(f"data/mixthumbs/{m['id']}.jpg",MIX[m["id"]],"mix-"+"-x-".join(slug(x) for x in m["pair"].split(" x "))) for m in M]
    atlas(bi,"breeds");atlas(mi,"mixes")
    assert not (RIGHT|MIDDLE)-set(idx),(RIGHT|MIDDLE)-set(idx)
    H=Image.new("RGB",(COL*T//2,math.ceil(N/COL)*T))
    for i,(f,o,_) in enumerate(bi): H.paste(front(crop(f,o,T),B[i]["name"]),(i%COL*T//2,i//COL*T))
    H.save(P+"/halves.webp",quality=80)
    S=16;G=Image.new("RGB",(N*S,N*S));bt=[crop(f,o,S*4) for f,o,_ in bi];full=[t.resize((S,S),Image.LANCZOS) for t in bt]
    hl=[front(t,b["name"]).resize((S//2,S),Image.LANCZOS) for t,b in zip(bt,B)];hr=[t.transpose(Image.FLIP_LEFT_RIGHT) for t in hl]
    for r in range(N):
        for q in range(N):
            if r==q:G.paste(full[r],(q*S,r*S))
            else:G.paste(hl[r],(q*S,r*S));G.paste(hr[q],(q*S+S//2,r*S))
    mix=[]
    for m,(f,o,out) in zip(M,mi):
        a,b=sorted(idx[x] for x in m["pair"].split(" x "));t=crop(f,o,S);G.paste(t,(a*S,b*S));G.paste(t,(b*S,a*S));mix.append(dict(a=a,b=b,img=out,**cr(m)))
    G.save(P+"/overview.webp",quality=45)
    W,Q=14,8;has={(m["a"],m["b"]) for m in mix}|{(m["b"],m["a"]) for m in mix}
    start=max(((sum((y,x) in has for y in range(r,r+Q) for x in range(q,q+W)),-r,-q) for r in range(N-Q) for q in range(N-W)))
    start=dict(row=-start[1]+Q/2,col=-start[2]+W/2)
    json.dump(dict(start=start,breeds=[dict(name=b["name"],slug=slug(b["name"]),group=b["group"],side="right" if b["name"] in RIGHT else "center" if b["name"] in MIDDLE else "left",**cr(b)) for b in B],mixes=mix),open("web/data/grid.json","w"),ensure_ascii=False)
    print(N,"breeds",len(mix),"mixes; no photo chosen:",sorted({r["pair"] for r in R.values()}-{m["pair"] for m in M}))
    print({f:os.path.getsize(P+"/"+f)//1024 for f in("breeds.webp","halves.webp","mixes.webp","overview.webp")},"KB; photos",sum(os.path.getsize(f"{P}/photos/{x}") for x in os.listdir(P+"/photos"))//1024,"KB")
    for n in("breeds","mixes"): Image.open(f"{P}/{n}.webp").save(f"data/sheets/atlas-{n}.jpg",quality=80)
