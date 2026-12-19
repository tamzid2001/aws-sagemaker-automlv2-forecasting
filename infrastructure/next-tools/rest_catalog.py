"""Offline OpenAPI/Swagger method and path catalog. Never performs an API call."""
from __future__ import annotations
import argparse,json,pathlib,re
BASE=pathlib.Path(__file__).resolve().parent/"rest"
def load(provider,base=BASE):
    d=base/provider;m=json.loads((d/"metadata.json").read_text())
    files=json.loads((d/"manifest.json").read_text())
    rows=[x for f in files for x in json.loads((d/f).read_text())]
    if len(rows)!=m["operations"]:raise ValueError("operation count mismatch")
    return m,rows
def main(provider=None):
    p=argparse.ArgumentParser(description=__doc__)
    if not provider:p.add_argument("provider",choices=sorted(x.name for x in BASE.iterdir() if x.is_dir()))
    p.add_argument("--list",action="store_true")
    p.add_argument("--method",choices=["GET","POST","PUT","PATCH","DELETE","HEAD","OPTIONS","TRACE"])
    p.add_argument("--path",help="Exact path template")
    p.add_argument("--tag",help="Filter list by exact API tag")
    p.add_argument("--example",action="store_true",help="Required parameter placeholders, not a real request")
    a=p.parse_args(); provider=provider or a.provider;meta,rows=load(provider)
    if a.method or a.path:
        if not a.method or not a.path:p.error("provide both --method and --path")
        matches=[x for x in rows if x["method"]==a.method and x["path"]==a.path]
        if len(matches)!=1:p.error("choose an exact method/path from --list")
        row=matches[0]
        if a.example:
            data={"method":row["method"],"path_template":row["path"],"parameter_placeholders":{q["in"]+":"+q["name"]:"<provide locally>" for q in row["parameters"] if q["required"]},"body_required":row["body_required"],"live_execution":False,"note":"Consult actual provider spec for schema, account scope, auth and serialization."}
        else:data=row
        print(json.dumps(data,indent=2));return
    if a.list or a.tag:
        for x in rows:
            if not a.tag or a.tag in x["tags"]:print(x["method"],x["path"],x["operation_id"])
        return
    print(json.dumps({"provider":provider,"operations":len(rows),"source":meta["source"],"live_execution":False},indent=2))
if __name__=="__main__":main()
