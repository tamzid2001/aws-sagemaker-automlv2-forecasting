"""Normalize public OpenAPI 2/3 path records without copying prose or executing APIs."""
from __future__ import annotations
import argparse,json,pathlib,re
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",required=True,type=pathlib.Path);p.add_argument("--output",required=True,type=pathlib.Path);a=p.parse_args()
methods={"get","post","put","patch","delete","head","options","trace"}
def resolve(doc,v):
    visited=set()
    while isinstance(v,dict) and "$ref" in v:
        ref=v["$ref"]
        if not isinstance(ref,str) or not ref.startswith("#/") or ref in visited:return None
        visited.add(ref)
        try:
            obj=doc
            for token in ref[2:].split("/"):
                token=token.replace("~1","/").replace("~0","~");obj=obj[int(token)] if isinstance(obj,list) else obj[token]
            v=obj
        except (KeyError,IndexError,ValueError,TypeError):return None
    return v
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,ensure_ascii=True,separators=(",",":"))+"\n")
for m in sorted(a.input.glob("*.metadata.json")):
    key=m.name.removesuffix(".metadata.json");assert re.fullmatch(r"[a-z0-9-]+",key)
    meta=json.loads(m.read_text());doc=json.loads((a.input/(key+".json")).read_text());rows=[];unresolved=[]
    for path,item in doc["paths"].items():
        if not isinstance(path,str) or not path.startswith("/") or path.startswith("//"):continue
        item=resolve(doc,item)
        if not isinstance(item,dict):unresolved.append({"path":path,"kind":"path"});continue
        for method,op in item.items():
            if method not in methods:continue
            op=resolve(doc,op)
            if not isinstance(op,dict):unresolved.append({"path":path,"method":method,"kind":"operation"});continue
            params={};body_required=False
            for raw in [*item.get("parameters",[]),*op.get("parameters",[])]:
                q=resolve(doc,raw)
                if not isinstance(q,dict) or "name" not in q or "in" not in q:
                    unresolved.append({"path":path,"method":method,"kind":"parameter"});continue
                kind=q["in"];name=q["name"]
                if kind=="body":body_required=body_required or bool(q.get("required"));continue
                if kind not in ("path","query","header","cookie","formData"):continue
                info=q.get("schema",q);info=resolve(doc,info) or {}
                params[(kind,name)]={"in":kind,"name":name,"required":bool(q.get("required")),"type":info.get("type") if isinstance(info,dict) else None}
            body=resolve(doc,op.get("requestBody",{}))
            if isinstance(body,dict):body_required=body_required or bool(body.get("required"))
            elif "requestBody" in op:unresolved.append({"path":path,"method":method,"kind":"body"})
            sec=op.get("security",doc.get("security",[])); security_schemes=sorted({k for item in sec if isinstance(item,dict) for k in item})
            rows.append({"method":method.upper(),"path":path,"operation_id":op.get("operationId") or method+" "+path,"tags":op.get("tags",[])[:8],"parameters":sorted(params.values(),key=lambda x:(x["in"],x["name"])),"body_required":body_required,"deprecated":bool(op.get("deprecated")),"security_scheme_names":security_schemes})
    rows.sort(key=lambda x:(x["path"],x["method"]));assert len(rows)==len({(x["method"],x["path"]) for x in rows})
    if not rows:continue
    d=a.output/key;d.mkdir(parents=True,exist_ok=True)
    meta.update({"operations":len(rows),"unresolved_references":len(unresolved),"scope":"Path-method metadata, not full request or response schemas. No private credentials or live operations."})
    write(d/"metadata.json",meta);write(d/"unresolved.json",unresolved)
    manifest=[]
    for i in range(0,len(rows),100):
        file=f"operations-{i//100:03}.json";write(d/file,rows[i:i+100]);manifest.append(file)
    write(d/"manifest.json",manifest)
    (d/"catalog.py").write_text(f'''#!/usr/bin/env python3
"""Inspect {key} API schemas offline."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from rest_catalog import main
if __name__=="__main__":
    main({key!r})
''')
    print(key,len(rows),len(unresolved))
