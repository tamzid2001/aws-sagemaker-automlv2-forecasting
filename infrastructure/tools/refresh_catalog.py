"""Regenerate public provider metadata into a staging folder; no cloud credentials.

Install the provider's requirements first; Azure refresh also needs beautifulsoup4.
Public HTTP access is used only for the Google preferred-version directory and
Microsoft namespace documentation. Review diffs before replacing committed files.
"""
from __future__ import annotations
import argparse
import ast
import importlib
import json
import re
import urllib.request
from datetime import date
from pathlib import Path

def fetch(url):
    request=urllib.request.Request(url,headers={"User-Agent":"Quantura-cloud-catalog/1.0"})
    with urllib.request.urlopen(request,timeout=30) as response:
        return response.read(30_000_000)

def harmless(name):
    return name.startswith(("List","Describe")) and not re.search(
        "secret|credential|token|password|keymaterial|authorization|presigned|message|query|result|logevent|finding|document|object|record|data|sample|content",name,re.I)

def aws():
    import botocore.session
    s=botocore.session.get_session()
    rows=[]
    for service in sorted(s.get_available_services()):
        m=s.get_service_model(service); candidates=[]
        for op in m.operation_names:
            if harmless(op):
                shape=m.operation_model(op).input_shape
                required=sorted(shape.required_members if shape else [])
                candidates.append((len(required),not op.startswith("List"),op,required))
        selected=min(candidates,default=None)
        rows.append({"id":service,"title":m.metadata.get("serviceFullName",service),"api_version":m.api_version,
                     "operations":len(m.operation_names),"inventory":selected[2] if selected else None,
                     "required":selected[3] if selected else [],
                     "docs":f"https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/{service}.html"})
    return rows

def gcp():
    from googleapiclient import discovery_cache
    docs={}
    for path in Path(discovery_cache.DISCOVERY_DOC_DIR).glob("*.json"):
        d=json.loads(path.read_text())
        if d.get("name") and d.get("version"):docs.setdefault(d["name"],[]).append(d)
    preferred={d["name"]:d["version"] for d in json.loads(fetch("https://discovery.googleapis.com/discovery/v1/apis?preferred=true"))["items"]}
    def choices(node,parent=()):
        for name,method in node.get("methods",{}).items():
            if method.get("httpMethod")=="GET" and name.startswith("list") and not re.search("secret|token|key|credential|message|log|query|finding|data|object|content",name,re.I):
                req=sorted(k for k,v in method.get("parameters",{}).items() if v.get("required"))
                yield (len(req),len(parent),".".join((*parent,name)),req)
        for name,child in node.get("resources",{}).items():yield from choices(child,(*parent,name))
    rows=[]
    for name,entries in sorted(docs.items()):
        d=next((d for d in entries if d["version"]==preferred.get(name)),
               sorted(entries,key=lambda x:(not bool(re.fullmatch(r"v\d+",x["version"])),x["version"]))[0])
        selected=min(choices(d),default=None)
        rows.append({"id":name,"version":d["version"],"title":d.get("title",name),
                     "inventory":selected[2] if selected else None,"required":selected[3] if selected else [],
                     "docs":d.get("documentationLink") or "https://developers.google.com/discovery/","root":d.get("rootUrl","")})
    return rows

def azure():
    from bs4 import BeautifulSoup
    url="https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-services-resource-providers"
    soup=BeautifulSoup(fetch(url),"html.parser");out={}
    for row in soup.select("table tr"):
        cells=row.find_all("td")
        if cells:
            name=cells[0].get_text(" ",strip=True)
            if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*\.[A-Za-z0-9_.-]+",name):
                out[name]={"id":name,"title":cells[1].get_text(" ",strip=True) if len(cells)>1 else name,"docs":url}
    if not out:raise ValueError("No resource provider rows; review upstream HTML")
    return [out[k] for k in sorted(out)]

def oci():
    import oci as sdk
    rows=[]
    for p in sorted(Path(sdk.__file__).parent.iterdir()):
        if not p.is_dir() or not(p/"__init__.py").is_file() or p.name.startswith("_") or p.name=="auth":continue
        clients=[]
        for path in sorted(p.glob("*_client.py")):
            tree=ast.parse(path.read_text())
            for cls in (c for c in tree.body if isinstance(c,ast.ClassDef) and c.name.endswith("Client")):
                methods=[]
                for fn in cls.body:
                    if isinstance(fn,ast.FunctionDef) and fn.name.startswith(("list_","describe_")) and harmless("List"+fn.name[5:]):
                        args=fn.args.posonlyargs+fn.args.args;nreq=len(args)-len(fn.args.defaults)
                        req=[x.arg for x in args[:nreq] if x.arg!="self"]+[x.arg for x,d in zip(fn.args.kwonlyargs,fn.args.kw_defaults) if d is None]
                        methods.append((len(req),fn.name,req))
                c=min(methods,default=None)
                clients.append({"class":cls.name,"inventory":c[1] if c else None,"required":c[2] if c else []})
        if clients:
            module=importlib.import_module("oci."+p.name)
            if not all(hasattr(module,c["class"]) for c in clients):
                raise ValueError(f"Unexported SDK client in {p.name}; review public API")
            rows.append({"id":p.name,"title":p.name.replace("_"," ").title(),"clients":clients,"docs":"https://docs.oracle.com/en-us/iaas/tools/python/latest/"})
    return rows

def snowflake():
    import snowflake.core
    rows=[]
    for p in sorted(Path(snowflake.core.__file__).parent.iterdir()):
        if not p.is_dir() or not(p/"__init__.py").exists() or p.name.startswith("_"):continue
        classes=[]
        for f in p.glob("*.py"):
            tree=ast.parse(f.read_text())
            classes += [n.name for n in tree.body if isinstance(n,ast.ClassDef) and n.name.endswith("Collection")]
        if classes:
            mod=importlib.import_module("snowflake.core."+p.name)
            if not all(hasattr(mod,c) for c in classes):raise ValueError(f"Unexported resource in {p.name}")
            rows.append({"id":p.name,"title":p.name.replace("_"," ").title(),"collections":sorted(set(classes)),
                         "docs":"https://docs.snowflake.com/en/developer-guide/snowflake-python-api/reference/latest/index"})
    return rows

def main():
    providers={"aws":aws,"gcp":gcp,"azure":azure,"oci":oci,"snowflake":snowflake}
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider",choices=providers)
    parser.add_argument("--out",type=Path,required=True,help="New staging directory")
    a=parser.parse_args()
    rows=providers[a.provider]()
    if not rows:raise ValueError("Empty source catalog")
    output=a.out/a.provider/"catalog.json"
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x",encoding="utf-8") as f:
        json.dump({"provider":a.provider,"snapshot_date":date.today().isoformat(),"services":rows},f,indent=2)
        f.write("\n")
    print(f"{a.provider}: {len(rows)} records stored at {output}; review before publishing")

if __name__=="__main__":
    main()
