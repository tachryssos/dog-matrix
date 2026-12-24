import json,sys,time,urllib.parse,urllib.request
for t in sys.argv[1:]:
    p=dict(action="query",format="json",formatversion=2,generator="categorymembers",gcmtitle="Category:"+t,gcmtype="file",gcmlimit=60,prop="imageinfo",iiprop="size|extmetadata",iiextmetadatafilter="LicenseShortName")
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p),headers={"User-Agent":"breed-photo-catalogue/0.1"}),timeout=15))
        print(t,"|",d.get("error",{}).get("code",""),[(x["title"][5:],x["imageinfo"][0]["width"],x["imageinfo"][0]["height"],x["imageinfo"][0]["extmetadata"].get("LicenseShortName",{}).get("value")) for x in d.get("query",{}).get("pages",[]) if x["imageinfo"][0]["width"]>700][:14])
    except Exception as e: print(t,"ERR",e)
    time.sleep(1.5)
