"""Inspect official OpenAPI operations and optionally execute four reviewed GETs.

General operations are descriptions only: body schemas, API auth scopes and
parameter serialization vary by endpoint. Live calls are fixed, one request,
bounded output, no redirects, no raw response or token logging.
"""
from __future__ import annotations
import argparse,json,os,pathlib,urllib.request,urllib.error

BASE=pathlib.Path(__file__).resolve().parent/"rest"
INVENTORY={
    "cloudflare":("https://api.cloudflare.com/client/v4/zones?per_page=5","CLOUDFLARE_API_TOKEN","result","/zones"),
    "digitalocean":("https://api.digitalocean.com/v2/regions?per_page=5","DIGITALOCEAN_ACCESS_TOKEN","regions","/v2/regions"),
    "akamai":("https://api.linode.com/v4/regions?page_size=25","LINODE_TOKEN","data","/{apiVersion}/regions"),
    "vultr":("https://api.vultr.com/v2/regions?per_page=5","VULTR_API_KEY","regions","/regions"),
}

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):return None

def records(provider):
    d=BASE/provider
    manifest=json.loads((d/"manifest.json").read_text())
    return [o for f in manifest for o in json.loads((d/f).read_text())]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("provider",choices=sorted(INVENTORY))
    p.add_argument("--list",action="store_true")
    p.add_argument("--method",choices=["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS","TRACE"])
    p.add_argument("--path",help="exact OpenAPI path template")
    p.add_argument("--live-inventory",action="store_true")
    p.add_argument("--confirm",help="exact provider:inventory confirmation")
    a=p.parse_args()
    data=records(a.provider)
    if a.live_inventory:
        if a.confirm!=a.provider+":inventory":p.error("exact --confirm required")
        if a.list or a.method or a.path:p.error("inventory cannot be combined with operation selection")
        url,env,field,path=INVENTORY[a.provider]
        if not any(x["method"]=="GET" and x["path"]==path for x in data):p.error("reviewed operation missing in pinned spec")
        token=os.environ.get(env)
        if not token:p.error(f"missing scoped credential environment variable {env}")
        # No inherited proxies or redirects receive the token.
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
        req=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/json"},method="GET")
        try:
            with opener.open(req,timeout=20) as r:
                raw=r.read(2_000_001)
                if len(raw)>2_000_000:p.error("response limit exceeded")
                result=json.loads(raw).get(field)
                if not isinstance(result,list):p.error("unexpected response shape")
                print(json.dumps({"provider":a.provider,"returned_count":len(result),"scope":"single response page only"}))
        except urllib.error.HTTPError as e:p.error(f"HTTP status {e.code}; no response body displayed")
        except (urllib.error.URLError,TimeoutError,ValueError) as e:p.error(type(e).__name__)
        return
    if a.method or a.path:
        result=[x for x in data if x["method"]==a.method and x["path"]==a.path]
        if len(result)!=1:p.error("choose exact --method and --path from --list")
        print(json.dumps(result[0],indent=2));return
    if a.list:
        for x in data:print(x["method"],x["path"],x["operation_id"])
        return
    print(json.dumps({"provider":a.provider,"operation_count":len(data),"source":json.loads((BASE/a.provider/"metadata.json").read_text())["repository"],"live_default":False},indent=2))

if __name__=="__main__":main()
