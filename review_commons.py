import json
from review import sheets
from match_openverse import have
SKIP="playing with poodle|attacks a bull|Dog kissing|Hunde 2013|Big and little|Uthandi|Canis lupus|book of dogs|Greyhound x Bulldog|Dog playing|Pit bull mix|APBT|Mixed-breed dog tricolour".split("|")
R=[c for c in json.load(open("data/commons_extra.json")) if c["pair"] not in have and not any(s in c["file"] for s in SKIP)]
n={};K=[]
for c in R:
    n[c["pair"]]=n.get(c["pair"],0)+1
    if n[c["pair"]]<=3: K.append(c)
for i,c in enumerate(K): c["id"]=i
json.dump(K,open("data/review_c.json","w"),indent=1,ensure_ascii=False);sheets(K,"c")
