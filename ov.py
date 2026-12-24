import json,os,urllib.parse,urllib.request
def req(u,data=None,h={}):
    return json.load(urllib.request.urlopen(urllib.request.Request("https://api.openverse.org/v1/"+u,data=data,headers={"User-Agent":"dog-mix-grid/0.1",**h}),timeout=20))
def token():
    e=dict(l.strip().split("=",1) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),".env")) if "=" in l)
    return req("auth_tokens/token/",urllib.parse.urlencode(dict(grant_type="client_credentials",client_id=e["OPENVERSE_CLIENT_ID"],client_secret=e["OPENVERSE_CLIENT_SECRET"])).encode())["access_token"]
if __name__=="__main__":
    print(req("rate_limit/",h={"Authorization":"Bearer "+token()}))
