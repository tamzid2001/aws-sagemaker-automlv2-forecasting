"""Generate exact-object offline catalog wrappers from verified provider schemas."""
from __future__ import annotations
import argparse,base64,collections,gzip,hashlib,json,pathlib,re,shutil
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--schemas",required=True,type=pathlib.Path)
parser.add_argument("--research",required=True,type=pathlib.Path)
parser.add_argument("--output",required=True,type=pathlib.Path)
a=parser.parse_args()
SRC=a.schemas; RESEARCH=a.research; OUT=a.output
if OUT.exists(): raise SystemExit("Output must be a new directory; never overwrite the checked-in catalog")
(OUT/"next-tools").mkdir(parents=True)
shutil.copyfile(pathlib.Path(__file__).with_name("tf_catalog.py"),OUT/"next-tools"/"tf_catalog.py")
KINDS={"resource":"resource_schemas","data":"data_source_schemas","ephemeral":"ephemeral_resource_schemas","function":"functions"}
DIRS={"resource":"resources","data":"data_sources","ephemeral":"ephemeral","function":"functions"}
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding="utf-8")
def dump(p,v,compact=True):
 raw=(json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(",",":") if compact else None,indent=None if compact else 2)+"\n").encode()
 if p.parent.name=="catalog" and len(raw)>5000:
  raw=(json.dumps({"encoding":"gzip+base64","data":base64.b64encode(gzip.compress(raw,mtime=0)).decode(),"sha256":hashlib.sha256(raw).hexdigest()},separators=(",",":"))+"\n").encode()
 write(p,raw.decode())
def attr(v):
 o={k:v[k] for k in ("type","required","optional","computed","sensitive","deprecated","write_only") if k in v}
 if "nested_type" in v:o["nested"]=nested(v["nested_type"])
 return o
def normalize(block):
 return {"attributes":{k:attr(v) for k,v in block.get("attributes",{}).items()},"blocks":{k:nested(v) for k,v in block.get("block_types",{}).items()},**({"deprecated":True} if block.get("deprecated") else {})}
def nested(v):
 result={"mode":v.get("nesting_mode","single")}
 for key,new in (("min_items","min"),("max_items","max")):
  if key in v:result[new]=v[key]
 if "block" in v:result["block"]=normalize(v["block"])
 else:result.update(normalize(v))
 return result
def function(v):
 def par(p):return {k:p[k] for k in ("name","type","allow_null_value","allow_unknown_values") if k in p}
 return {"parameters":[par(p) for p in v.get("parameters",[])],"return":v.get("return",{}).get("type","dynamic"),**({"variadic_parameter":par(v["variadic_parameter"])} if "variadic_parameter" in v else {})}
def launcher(kind=None,name=None,shard=None,family=None):
 if family is not None:doc=f"Explore provider object naming family {family}.";call=f"run(Path(__file__).resolve().parents[1], family={family!r})";parents=2
 elif kind is not None:doc=f"Offline schema and Terraform JSON generator for {kind} {name}.";call=f"run(Path(__file__).resolve().parents[1], {kind!r}, {name!r}, {shard!r})";parents=2
 else:doc="List and generate Terraform JSON for all objects in this pinned provider.";call="run(Path(__file__).resolve().parent)";parents=1
 return f'''#!/usr/bin/env python3
"""{doc}"""
import sys
from pathlib import Path
BASE = Path(__file__).resolve().parents[{parents}]
sys.path.insert(0, str(BASE / "next-tools"))
from tf_catalog import run

if __name__ == "__main__":
    {call}
'''
metas=[]
for sd in sorted(SRC.iterdir()):
 if not (sd/"metadata.json").is_file() or not (sd/"schema.json").is_file():continue
 meta=json.loads((sd/"metadata.json").read_text()); key=meta["key"]; name=meta["name"]; d=OUT/key
 assert re.fullmatch("[a-z0-9-]+",key)
 raw=(sd/"schema.json").read_bytes();data=json.loads(raw)
 assert hashlib.sha256(raw).hexdigest()==meta["schema_sha256"]
 s=meta["source"];v=meta["version"];short=s.split("/")[-1]
 assert re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+",s) and re.fullmatch(r"\d+\.\d+\.\d+",v)
 rp=RESEARCH/(key+".json");research=json.loads(rp.read_text()) if rp.exists() else {"repo":meta.get("repo"),"revision":None,"docs":[],"examples":[],"skills":[],"method":"registry metadata; source tree unavailable"}
 meta.update({"display_name":name,"registry":f"https://registry.terraform.io/providers/{s}/{v}/docs","provider_required":[k for k,v in data.get("provider",{}).get("block",{}).get("attributes",{}).items() if v.get("required")],"source_index":{"revision":research.get("revision"),"tree_sha":research.get("tree_sha"),"truncated":research.get("truncated"),"documentation_paths":len(research.get("docs",[])),"example_paths":len(research.get("examples",[])),"registry_docs_count":research.get("registry_docs_count",0),"method":research.get("method")}})
 # Source tree paths are untrusted metadata; not copied code or instructions.
 dump(d/"upstream-index.json",research,False)
 dump(d/"provider-schema.json",normalize(data.get("provider",{}).get("block",{})))
 index={k:{} for k in KINDS}; families=collections.defaultdict(lambda:collections.defaultdict(list))
 for kind,rawkind in KINDS.items():
  group=collections.defaultdict(list)
  for obj,schema in sorted(data.get(rawkind,{}).items()):
   assert re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*",obj),(key,obj)
   family=obj.removeprefix(short+"_").split("_")[0] if kind!="function" else "provider-functions"
   family=re.sub(r"[^A-Za-z0-9_-]","_",family)
   if not family:family="other"
   families[family][kind].append(obj)
   spec=function(schema) if kind=="function" else normalize(schema.get("block",{}))
   group[family].append((obj,spec))
  for family,records in sorted(group.items()):
   num=0;current={};length=0
   def flush():
    global num,current,length
    if not current:return
    shard=f"{kind}-{family}-{num:03}.json"
    dump(d/"catalog"/shard,current)
    for obj in current:
     index[kind][obj]=shard
     write(d/DIRS[kind]/(obj+".py"),launcher(kind,obj,shard))
    num+=1;current={};length=0
   for obj,spec in records:
    n=len(json.dumps(spec,separators=(",",":")))
    if current and n+length>85000:flush()
    current[obj]=spec;length+=n
   flush()
 for k in KINDS:
  assert len(index[k])==meta[{"resource":"resources","data":"data_sources","ephemeral":"ephemeral_resources","function":"functions"}[k]]
 dump(d/"index.json",index);dump(d/"families.json",families)
 write(d/"catalog.py",launcher())
 for family in sorted(families):write(d/"services"/(family+".py"),launcher(family=family))
 meta["families"]=len(families)
 dump(d/"metadata.json",meta,False)
 starter=meta.get("starter",{})
 if starter.get("validated"):
  tf=d/"terraform";tf.mkdir(parents=True,exist_ok=True)
  shutil.copyfile(sd/"starter.tf.json",tf/"main.tf.json")
  if (sd/"terraform.lock.hcl").exists():shutil.copyfile(sd/"terraform.lock.hcl",tf/".terraform.lock.hcl")
  write(tf/"README.md",f"""# {name}: schema-derived starter

Actual Terraform validation passed for the pinned plugin and `{starter['kind']} {starter['name']}`. Selected from the provider's schema using a conservative object-name heuristic, **not a hand-audited production deployment**. A managed resource can incur charges immediately (even network, project, tag, or storage); a data source can expose account-sensitive data or cause billable reads. No deploy or live account access has been performed.

Fill all input variables using scoped credentials / explicitly verified identifiers and unique sandbox names. No defaults are included. Read the exact provider docs and inspect service-specific dependencies and conditional requirements. Never commit variables, secrets, state or plan files.

```bash
terraform init
terraform validate
# after account, region, expected charges and scope are approved:
terraform plan -out=sandbox.plan
terraform show sandbox.plan
# ONLY after exact plan approval (resource template only):
terraform apply sandbox.plan
# Export results, verify isolated state and owned resources; separate cleanup approval:
terraform plan -destroy -out=cleanup.plan
terraform show cleanup.plan
# ONLY after separate exact cleanup approval:
terraform apply cleanup.plan
```

For data-source starters, use a scoped read-only role, do not apply or publish outputs; cleanup of local state is sufficient unless separately created resources exist. Provider lockfile reflects the checksum for the downloaded Linux plugin; other platforms may need official registry checksum refresh.
""")
 else:
  write(d/"terraform"/"README.md",f"""# {name}: no validated starter configuration

Provider schema discovery succeeded. The starter selector did not find a minimal object that passed schema validation. Use `catalog.py --list` and the exact provider documentation, build an isolated configuration and run `terraform validate`. No scaffold is claimed validated. No plan/apply/destroy occurred.
""")
 first_kind=next(k for k in KINDS if index[k]); first=next(iter(index[first_kind]))
 total=sum(len(x) for x in index.values())
 source_url=meta.get("repo","")
 version_ref=research.get("revision")
 source_href=f"{source_url}/tree/{version_ref}" if source_url and version_ref else source_url
 write(d/"README.md",f"""# {name}

Category: **{meta['category']}**. This is a developer platform/catalog entry, not necessarily an independent data-center operator. Verified Terraform Registry release: [{s} {v}]({meta['registry']}), tier `{meta.get('tier','unknown')}`. The provider can implement only a subset of the vendor's APIs.

| Type | Entries |
| --- | ---: |
| Managed resources | {meta['resources']} |
| Data sources | {meta['data_sources']} |
| Ephemeral resources | {meta['ephemeral_resources']} |
| Provider functions | {meta['functions']} |
| Total | {total} |
| Naming families | {len(families)} |

- [Pinned provider documentation]({meta['registry']})
- [Upstream provider source]({source_href})
- `upstream-index.json`: registry documentation metadata where available and upstream file path index, not copied or executed examples.
- `SKILL.md`: repository-specific agent instructions.
- `services/`: naming-family launchers (heuristic groups, not official product families).
- One executable Python launcher for each exported object in `resources/`, `data_sources/`, `ephemeral/`, or `functions/`.
- `terraform/`: schema-derived starter status: **{'validated ' + starter.get('kind','') + ' ' + starter.get('name','') if starter.get('validated') else 'no validated starter'}**.

```bash
python infrastructure/{key}/catalog.py --list
python infrastructure/{key}/catalog.py --kind {first_kind} --name {first} --schema
python infrastructure/{key}/catalog.py --kind {first_kind} --name {first} --example
```

`--params-file inputs.json --emit new-directory` generates Terraform JSON offline. Provider credentials must be scoped, provided separately, and never committed. Credential-like fields require protected variable references. No cloud API is invoked by these entry points. Check all conditional requirements and review an actual plan before any billable deployment. See [the expansion guide](../EXPANSION_75.md).
""")
 write(d/"SKILL.md",f"""---
name: {key}-cloud-infrastructure
description: Inspect and generate offline Terraform configuration for {name} provider objects.
---

# {name} provider tooling

Read the [pinned provider docs]({meta['registry']}) and [repository operating policy](../AGENTS.md).

1. List exact object types with `python infrastructure/{key}/catalog.py --list`; choose supported managed resource or data source.
2. Inspect the schema and required-input example. The normalized catalog is not a substitute for conditional requirements or region/edition restrictions.
3. Use JSON with scoped variables to generate a new isolated Terraform configuration; never place credentials in input files or Git.
4. Validate only before reviewing the actual account/project, permission scope, named resources, costs, and plan. Do not automatically apply, use privileged identities, import existing resources, enable services or force deletion.
5. Export results and require separately approved exact destroy plan against the isolated state before removing any owned resources.
""")
 metas.append(meta);print(key,total,len(families),starter.get("validated"),flush=True)
dump(OUT/"next-tools"/"providers.json",metas,False)
