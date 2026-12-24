"""Results found by a two-breed search whose title/tags don't show the mix: the evidence is in the description."""
import json,itertools
from aliases import ALIAS,NICK
from collections import Counter
def load():
    S=json.load(open("data/shortlist.json"));Q={}
    for a,b in itertools.combinations(S,2): Q[f"{ALIAS[a][0]} {ALIAS[b][0]}"]=" x ".join(sorted((a,b)))
    g=json.load(open("web/data/grid.json"));N=[b["name"] for b in g["breeds"]]
    have={" x ".join(sorted((N[r],N[q]))) for r,q,_ in g["cells"]}|{p["pair"] for p in json.load(open("data/picks.json"))}|{r["pair"] for r in json.load(open("data/mix_candidates.json"))}
    seen=set(json.load(open("data/reviewed_ids.json")));out=[]
    for i,x in json.load(open("data/openverse_raw2.json")).items():
        P={Q[q] for q in x["q"] if q in Q}
        if len(P)==1 and i not in seen:
            p=P.pop()
            if p not in have: out.append((p,i,x))
    return out
if __name__=="__main__":
    o=load();c=Counter(p for p,_,_ in o);print("photos",len(o),"empty pairs with any",len(c),"sources",Counter(x["source"] for _,_,x in o));print(c.most_common(12));print("capped at 8 per pair:",sum(min(8,v) for v in c.values()))
