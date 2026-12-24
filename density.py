import json,itertools
bad={"Dalmatian x Weimaraner","Sheltie x Whippet"} # filenames show these aren't a photo of the mix
nonakc={"Pit Bull","Catahoula","American Bulldog"}
P={tuple(k.split(" x ")) for k in json.load(open("data/commons_pairs.json")) if k not in bad}
P={p for p in P if not set(p)&nonakc}
B={x for p in P for x in p};E={frozenset(p) for p in P};S=set(B)
print("AKC-style pairs",len(P),"breeds",len(B))
f=lambda S:sum(e<=S for e in E)
while len(S)>5:
    n=len(S)
    if n in(10,12,15,20,25,30,40):print(n,"breeds:",f(S),"of",n*(n-1)//2,f"{f(S)/(n*(n-1)/2):.0%}",sorted(S) if n<=20 else "")
    S.remove(min(sorted(S),key=lambda b:sum(b in e and e<=S for e in E)))
