"""Offline address and static evidence lookup. No network, SDK import or execution."""
from __future__ import annotations
import argparse, functools, gzip, hashlib, json, re
from pathlib import Path
DATA=Path(__file__).resolve().parent/"data"
ADDRESS=re.compile(r"^[a-z0-9_-]+/[a-z0-9_-]+$")
VERSION=re.compile(r"^\d+\.\d+\.\d+$")
REGISTRIES={"registry.opentofu.org","registry.terraform.io"}

@functools.lru_cache(maxsize=2)
def manifest(kind):
    if kind not in ("address","evidence"):raise ValueError("unknown manifest")
    return json.loads((DATA/f"{kind}-manifest.json").read_text())

@functools.lru_cache(maxsize=12)
def _read(file,sha):
    path=(DATA/file).resolve()
    if DATA.resolve() not in path.parents:raise ValueError("invalid shard path")
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError("shard integrity failure")
    return json.loads(gzip.decompress(raw))

def read_shard(ref):
    rows=_read(ref["file"],ref["sha256"])
    if len(rows)!=ref["count"]:raise ValueError("shard record count mismatch")
    return rows

def summary():
    a=manifest("address");e=manifest("evidence")
    return {"address_counts":a["counts"],"categories":a["categories"],"source_counts":e["counts"],
            "languages":e["languages"],"archive_size_bytes":a["latest_stable_linux_amd64_archive_sum_bytes"],
            "scope":"Registry records and static evidence; not verified distinct vendors or live integrations."}

def iter_addresses():
    for ref in manifest("address")["manifest"].values():yield from read_shard(ref)

def inspect_address(address):
    if not isinstance(address,str) or len(address)>200:raise ValueError("invalid address input")
    key=address.casefold()
    b=f"{int(hashlib.sha256(key.encode()).hexdigest()[:2],16)%64:02x}"
    for row in read_shard(manifest("address")["manifest"][b]):
        if row["address"]==key:return row
    raise KeyError("address not observed in snapshot")

def _page(rows,offset,limit):
    if type(offset)!=int or offset<0 or type(limit)!=int or not 1<=limit<=100:raise ValueError("offset >= 0, 1 <= limit <= 100")
    total=0;out=[]
    for row in rows:
        if offset<=total<offset+limit:out.append(row)
        total+=1
    return {"total":total,"offset":offset,"next_offset":offset+len(out) if offset+len(out)<total else None,"items":out}

def search_addresses(query="",category="",status="",offset=0,limit=25):
    q=query.casefold()
    rows=(r for r in iter_addresses() if q in r["address"].casefold() and
          (not category or r["classification"]["category"]==category) and (not status or r["status"]==status))
    return _page(({"address":r["address"],"status":r["status"],"classification":r["classification"],
                    "recommended_pin":r["recommended_pin"],"repository_group":r.get("repository_group")} for r in rows),offset,limit)

def search_repository_groups(query="",offset=0,limit=25):
    """Search repository URL identities (not verified legal entities)."""
    q=query.casefold()
    return _page((r for r in read_shard(manifest("address")["repository_groups_file"])
                  if q in r["repository"].casefold() or any(q in x for x in r["addresses"])),offset,limit)

def provider_plan(address):
    r=inspect_address(address); pin=r["recommended_pin"]
    if not ADDRESS.fullmatch(r["address"]) or not pin:return {"address":r["address"],"status":"blocked","reason":"invalid address or no source-qualified stable pin","executes":False}
    registry=pin["registry"];version=pin["version"]
    if registry not in REGISTRIES or not VERSION.fullmatch(version):raise ValueError("invalid release evidence")
    engine="tofu" if registry=="registry.opentofu.org" else "terraform"
    full=registry+"/"+r["address"]
    config={"terraform":{"required_providers":{"target":{"source":full,"version":"= "+version}}}}
    return {"address":r["address"],"engine":engine,"configuration_filename":"main.tf.json",
            "configuration":config,"pin_basis":pin["basis"],"status":"offline configuration only",
            "executes":False,"requires_independent_review":True,"approval_requirements":[
            "Verify publisher and source ownership; review code, license and security.",
            "Download only an approved binary; verify signed checksums and artifact identity.",
            "Use a disposable, isolated environment without cloud credentials for schema and example checks.",
            "For live tests obtain explicit account, region/project, budget, teardown and operation approval."],
            "warning":"No resource blocks, credentials, lockfile, execution or live deployment; init itself downloads executable code."}

def _provider(provider):
    try:return manifest("evidence")["providers"][provider]
    except KeyError:raise KeyError("unknown provider key") from None

def provider_evidence(provider):
    return read_shard(_provider(provider)["metadata"])

def search_symbols(provider,query="",language="",offset=0,limit=25):
    q=query.casefold()
    def rows():
        for ref in _provider(provider)["symbol_shards"]:
            for sid,path,lang,kind,name,line,visibility in read_shard(ref):
                if (not language or lang==language) and q in name.casefold():
                    yield {"source_id":sid,"path":path,"language":lang,"kind":kind,"name":name,"line":line,"visibility":visibility}
    return _page(rows(),offset,limit)

def search_apis(provider,query="",kind="",offset=0,limit=25):
    q=query.casefold()
    if kind and kind not in {"rest","grpc","proto","cli"}:raise ValueError("unknown API evidence kind")
    return _page((r for ref in _provider(provider)["api_shards"] for r in read_shard(ref)
                 if (not kind or r["kind"]==kind) and q in json.dumps(r["record"]).casefold()),offset,limit)

def product_evidence(provider):
    return provider_evidence(provider)["product_evidence"]

def search_pulumi(query="",offset=0,limit=25):
    q=query.casefold()
    return _page(({"key":r["key"],"package":r["package"],"status":r["status"],
                   "resources":len(r.get("resources",[])),"functions":len(r.get("functions",[])),"types":len(r.get("types",[]))}
                  for ref in manifest("evidence")["pulumi"] for r in read_shard(ref) if q in r["key"].casefold()),offset,limit)

def pulumi_tokens(key,kind="resources",query="",offset=0,limit=25):
    if kind not in ("resources","functions","types"):raise ValueError("unknown token kind")
    for ref in manifest("evidence")["pulumi"]:
        for r in read_shard(ref):
            if r["key"]==key:
                return {"key":key,"status":r["status"],"source":r.get("source"),"sha256":r.get("sha256"),
                        **_page((x for x in r.get(kind,[]) if query.casefold() in x.casefold()),offset,limit)}
    raise KeyError("unknown package key")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("command",choices=["summary","inspect","plan","search","symbols","apis","products","provider","pulumi","tokens","repositories"])
    p.add_argument("subject",nargs="?",default="");p.add_argument("--query",default="");p.add_argument("--kind",default="")
    p.add_argument("--category",default="");p.add_argument("--status",default="");p.add_argument("--offset",type=int,default=0);p.add_argument("--limit",type=int,default=25)
    a=p.parse_args()
    commands={"summary":lambda:summary(),"inspect":lambda:inspect_address(a.subject),"plan":lambda:provider_plan(a.subject),
              "search":lambda:search_addresses(a.subject,a.category,a.status,a.offset,a.limit),
              "symbols":lambda:search_symbols(a.subject,a.query,a.kind,a.offset,a.limit),
              "apis":lambda:search_apis(a.subject,a.query,a.kind,a.offset,a.limit),
              "products":lambda:product_evidence(a.subject),"provider":lambda:provider_evidence(a.subject),
              "repositories":lambda:search_repository_groups(a.subject,a.offset,a.limit),
              "pulumi":lambda:search_pulumi(a.subject,a.offset,a.limit),
              "tokens":lambda:pulumi_tokens(a.subject,a.kind or "resources",a.query,a.offset,a.limit)}
    print(json.dumps(commands[a.command](),indent=2,ensure_ascii=False))
if __name__=="__main__":main()
