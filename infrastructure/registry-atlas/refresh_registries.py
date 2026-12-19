"""Fetch public registry metadata into a NEW scratch directory; never apply or import code."""
from __future__ import annotations
import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import urllib.parse
import urllib.request

TF="https://registry.terraform.io/v2/providers"
TOFU="https://api.github.com/repos/opentofu/registry/git/trees/main?recursive=1"
PULUMI="https://api.pulumi.com/api/registry/packages"
FAC="https://www.peeringdb.com/api/fac?status=ok&fields=id,org_id,org_name,country,status"
API="https://api.apis.guru/v2/list.json"
AWS="https://ip-ranges.amazonaws.com/ip-ranges.json"
GCP="https://www.gstatic.com/ipranges/cloud.json"

def fetch(url: str, cap=50_000_000) -> bytes:
    req=urllib.request.Request(url,headers={"User-Agent":"Quantura-Registry-Atlas/1.0","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=45) as r:
        raw=r.read(cap+1)
    if len(raw)>cap:raise ValueError("response exceeds cap")
    return raw

def get(url: str, dest: pathlib.Path) -> dict:
    raw=fetch(url)
    dest.write_bytes(raw)
    return json.loads(raw)

def terraform(dest: pathlib.Path) -> dict:
    dest.mkdir()
    def page(n):
        url=TF+"?"+urllib.parse.urlencode({"page[number]":n,"page[size]":100})
        d=get(url,dest/f"{n}.json")
        if d["meta"]["pagination"]["current-page"]!=n:raise ValueError("page repeated")
        return d
    first=page(1); total=first["meta"]["pagination"]
    pages=total["total-pages"]
    if not 1<=pages<=1000:raise ValueError("unexpected page count")
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows=[x for d in [first,*pool.map(page,range(2,pages+1))] for x in d["data"]]
    ids={x["id"] for x in rows}
    return {"advertised":total["total-count"],"pages":pages,"rows":len(rows),"unique_ids":len(ids),
            "duplicate_rows":len(rows)-len(ids),"complete_unique_snapshot":len(ids)==total["total-count"]==len(rows)}

def pulumi(dest: pathlib.Path) -> dict:
    dest.mkdir(); token=None; seen=set(); keys=set(); rows=0
    for page in range(1000):
        params={"pageSize":100}
        if token:params["continuationToken"]=token
        d=get(PULUMI+"?"+urllib.parse.urlencode(params),dest/f"{page}.json")
        for x in d["packages"]:
            keys.add((x["source"],x["publisher"],x["name"]));rows+=1
        token=d.get("continuationToken")
        if not token:return {"pages":page+1,"rows":rows,"unique_packages":len(keys),"terminal_token_absent":True}
        if token in seen:raise ValueError("repeated continuation token")
        seen.add(token)
    raise ValueError("page budget exhausted")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    summary={}
    for name,func in [("terraform",terraform),("pulumi",pulumi)]:
        try:summary[name]=func(a.out/name)
        except Exception as e:summary[name]={"error":type(e).__name__,"message":str(e),"complete":False}
    for name,url in [("opentofu",TOFU),("facilities",FAC),("apis-guru",API),("aws-ip",AWS),("gcp-ip",GCP)]:
        try:
            raw=fetch(url);d=json.loads(raw);(a.out/(name+".json")).write_bytes(raw)
            info={"sha256":hashlib.sha256(raw).hexdigest(),"source":url}
            if name=="opentofu":info.update(truncated=d["truncated"],tree_sha=d["sha"])
            elif name=="facilities":
                rows=d["data"];info.update(rows=len(rows),unique_ids=len({x["id"] for x in rows}),scope="active interconnection facility records")
            summary[name]=info
        except Exception as e:summary[name]={"error":type(e).__name__,"message":str(e),"complete":False}
    (a.out/"refresh-report.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
