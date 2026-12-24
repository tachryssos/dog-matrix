# Sample coverage: do openly licensed, commercial-use photos mention both breeds plus mix/cross?
import json,time,random,itertools,urllib.parse,urllib.request,urllib.error
common="labrador poodle beagle chihuahua husky boxer dachshund pug rottweiler corgi".split()
rare="whippet akita basenji saluki otterhound komondor borzoi briard kuvasz harrier".split()
random.seed(2);T0=time.time();out=[]
S={"common":random.sample(list(itertools.combinations(common,2)),8),"common-rare":random.sample(list(itertools.product(common,rare)),6),"rare":random.sample(list(itertools.combinations(rare,2)),4)}
for g,ps in S.items():
    hit=n=0
    for a,b in ps:
        if time.time()-T0>70: print("time cap");break
        u="https://api.openverse.org/v1/images/?"+urllib.parse.urlencode(dict(q=f"{a} {b} mix",license_type="commercial",page_size=20))
        try:d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=15))
        except urllib.error.HTTPError as e: print("HTTP",e.code,a,b,e.headers.get("Retry-After"));time.sleep(4);continue
        except Exception as e: print("ERR",a,b,e);continue
        m=[]
        for r in d["results"]:
            t=((r.get("title") or "")+" "+" ".join(x["name"] for x in r.get("tags") or [])).lower()
            if a in t and b in t and any(w in t for w in("mix","cross","hybrid")): m.append(r)
        n+=1;hit+=bool(m);out.append(dict(pair=[a,b],total=d["result_count"],matches=m))
        print(g,a,b,"results",d["result_count"],"likely",len(m),[r["title"] for r in m[:3]],flush=True);time.sleep(3.2)
    print("==",g,hit,"of",n,flush=True)
json.dump(out,open("data/openverse_sample.json","w"),indent=1)
