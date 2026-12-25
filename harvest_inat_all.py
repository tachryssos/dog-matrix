"""Every openly licensed iNaturalist dog observation, read in id order (about 530 pages, 1 request a second). Keeps those with text. Resumable."""
import json,os,time,urllib.parse,urllib.request
O="data/inat_all.json";A=json.load(open(O)) if os.path.exists(O) else {"last":0,"n":0,"obs":{}};bad=0
def save(): json.dump(A,open(O+".tmp","w"),ensure_ascii=False);os.replace(O+".tmp",O)
while bad<20:
    p=dict(taxon_name="Canis familiaris",photo_license="cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa",fields="(id:!t,description:!t,tags:!t,uri:!t,user:(login:!t,name:!t),photos:(id:!t,license_code:!t,url:!t),comments:(body:!t))",per_page=200,order_by="id",order="asc",id_above=A["last"]);t=time.time()
    try: d=json.load(urllib.request.urlopen(urllib.request.Request("https://api.inaturalist.org/v2/observations?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=60))
    except Exception as e: bad+=1;print(e,flush=True);time.sleep(15*min(bad,8));continue
    bad=0
    if not d["results"]: print("done",A["n"],"with text",len(A["obs"]));break
    for r in d["results"]:
        A["n"]+=1;ph=[x for x in r["photos"] if x.get("license_code") and "nd" not in x["license_code"]];c=" . ".join(x.get("body") or "" for x in r.get("comments") or [])
        if ph and ((r.get("description") or "").strip() or r.get("tags") or c): A["obs"][str(r["id"])]=dict(desc=r.get("description") or "",comments=c[:1500],tags=r.get("tags") or [],who=r["user"].get("name") or r["user"]["login"],uri=r["uri"],photos=[dict(id=x["id"],lic=x["license_code"],url=x["url"].replace("square","large")) for x in ph])
    A["last"]=d["results"][-1]["id"]
    if A["n"]//200%20==0: save();print(A["n"],len(A["obs"]),flush=True)
    time.sleep(max(0,1.05-(time.time()-t)))
save()
