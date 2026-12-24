import json,itertools
from build_assets import MIX
R={r["id"]:r["pair"] for r in json.load(open("data/mix_candidates.json"))}
E={R[i] for i in MIX}|{c["pair"] for c in json.load(open("data/review_c.json"))}|{c["pair"] for c in json.load(open("data/openverse_candidates.json")) if not c["shelter"] and c["score"]>=2}
E={frozenset(p.split(" x ")) for p in E};S={x for e in E for x in e}
def peel(E,S,ns):
    S=set(S);o={}
    while S:
        if len(S) in ns:o[len(S)]=(sorted(S),sum(e<=S for e in E))
        S.remove(min(sorted(S),key=lambda b:sum(b in e and e<=S for e in E)))
    return o
if __name__=="__main__":
    print("pairs",len(E))
    for n,(s,k) in peel(E,S,(60,50,45,40,30,20)).items(): print(n,k,"of",n*(n-1)//2,f"{k/(n*(n-1)/2):.0%}",s if n in(50,40) else "")
