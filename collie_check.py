"""'collie X mix' is also contained in 'border collie X mix'. Lists phrase matches that are really Border Collies."""
import json,os,time,urllib.parse
from ov import req,token
F="data/openverse_border.json";D=json.load(open(F)) if os.path.exists(F) else {}
h={"Authorization":"Bearer "+token()}
Q={q for x in json.load(open("data/openverse_phrases.json")).values() for p,q in x["ev"] if "Collie" in p.split(" x ") and q.startswith('"collie')}
for q in Q-set(D):
    d=req("images/?"+urllib.parse.urlencode(dict(q=q.replace('"collie','"border collie'),license_type="modification",page_size=50,mature="false")),h=h);D[q]=[r["id"] for r in d["results"]];time.sleep(1.2)
json.dump(D,open(F,"w"))
B={i for v in D.values() for i in v};print("collie phrases",len(Q),"really border collie",len(B))
