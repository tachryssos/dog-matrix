"""Record reviewed photos: data/picks.json holds pair, local image, crop focus and credit. First pick for a pair is the main one."""
import json,os
P="data/picks.json"
def load(): return json.load(open(P)) if os.path.exists(P) else []
def save(new,reviewed=()):
    a=load();k={p["key"] for p in a};a+=[n for n in new if n["key"] not in k];json.dump(a,open(P,"w"),indent=1,ensure_ascii=False)
    r="data/reviewed_ids.json";s=set(json.load(open(r))) if os.path.exists(r) else set();json.dump(sorted(s|set(reviewed)),open(r,"w"))
    print("picks",len(a),"pairs",len({p["pair"] for p in a}))
def ov(rec,foc):
    o=rec["ov"];lic={"cc0":"CC0","pdm":"Public domain"}.get(o["license"],f"CC {o['license'].upper()} {o['license_version'] or ''}".strip())
    return dict(key=o["id"],pair=rec["pair"],file=f"data/reviewthumbs/{o['id']}.jpg",focus=foc,artist=o["creator"],license=lic,license_url=o["license_url"],source=o["foreign_landing_url"])
def cm(rec,foc,file): return dict(key="commons:"+rec["file"],pair=rec["pair"],file=file,focus=foc,artist=rec["artist"],license=rec["license"],license_url=rec["license_url"],source=rec["source"])
