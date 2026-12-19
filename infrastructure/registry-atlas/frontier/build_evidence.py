"""Pack observed static evidence, never import downloaded SDKs or execute examples."""
import argparse, collections, gzip, hashlib, json
from pathlib import Path

def load(path):
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes())

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--research",type=Path,required=True)
    p.add_argument("--atlas",type=Path,default=Path(__file__).resolve().parent.parent)
    a=p.parse_args(); dest=a.atlas/"frontier/data"; src=a.research
    providers=load(a.atlas/"data/providers.json")
    summary={"providers":{},"pulumi":[],"counts":{},"languages":{}}
    counts=collections.Counter(); langs=collections.Counter()
    def write(rel,obj):
        path=dest/rel; path.parent.mkdir(parents=True,exist_ok=True)
        raw=json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
        b=gzip.compress(raw,compresslevel=9,mtime=0)
        path.write_bytes(b)
        return {"file":str(rel),"sha256":hashlib.sha256(b).hexdigest(),"count":len(obj)}
    def chunks(stem,rows,size=20000):
        out=[]
        for i in range(0,len(rows),size):
            out.append(write(f"{stem}-{i//size:03}.json.gz",rows[i:i+size]))
        return out
    evidence=collections.defaultdict(list); symbols=collections.defaultdict(list); apis=collections.defaultdict(list)
    for dirname in ("sdk-go","source"):
        for path in sorted((src/dirname).glob("*.json")):
            if path.name.endswith(".symbols.json"):continue
            m=load(path); k=m["provider"]; sid=dirname+":"+path.stem
            m["id"]=sid; m["kind"]=dirname
            sf=m.pop("symbol_file",None)
            if sf:
                rows=load(path.parent/sf)
                assert len(rows)==m["symbols"]
                for row in rows:langs[row[1]]+=1; symbols[k].append([sid,*row])
                counts[dirname+"_declarations"]+=len(rows)
            counts[dirname+"_attempts"]+=1
            counts[dirname+"_scanned"]+=bool(sf)
            for field,kind in (("rest","rest"),("api","rest"),("grpc_candidates","grpc"),("proto","proto"),("cli_candidates","cli")):
                rows=m.pop(field,[])
                for row in rows:apis[k].append({"source_id":sid,"kind":kind,"record":row})
                counts[kind+"_records"]+=len(rows)
                m[field+"_count"]=len(rows)
            evidence[k].append(m)
    for k in sorted(providers):
        product=src/"repo"/(k+".products.json"); product=load(product) if product.exists() else {"status":"not attempted"}
        manifest=src/"go"/(k+".json"); manifest=load(manifest) if manifest.exists() else {"status":"not attempted"}
        counts["product_pages_attempted"]+=product["status"]!="not attempted"
        counts["product_pages_retrieved"]+=product["status"]=="retrieved"
        counts["product_heading_candidates"]+=len(product.get("headings",[]))
        counts["product_link_candidates"]+=len(product.get("links",[]))
        records=evidence[k]
        prior=any(x.get("symbol_index") for x in providers[k]["sdk_packages"])
        standalone=[x for x in records if x.get("symbols") and (x["kind"]=="sdk-go" or not any(z in x.get("scope","") for z in ("not standalone SDK","not hosted management SDK","not management SDK")))]
        if not prior:
            counts["prior_sdk_gap_providers"]+=1
            counts["prior_gap_with_source_declarations"]+=bool(symbols[k])
            counts["prior_gap_with_non_provider_candidate"]+=bool(standalone)
        coverage={"provider":k,"sources":records,"product_evidence":product,"provider_go_manifest":manifest,"prior_sdk_symbol_index":prior,"new_non_provider_source_candidates":len(standalone)}
        summary["providers"][k]={"metadata":write(f"evidence/{k}.json.gz",coverage),"sources":len(records),
            "sources_with_declarations":sum(bool(x.get("symbols")) for x in records),
            "declarations":len(symbols[k]),"symbol_shards":chunks(f"symbols/{k}",symbols[k]),
            "api_shards":chunks(f"apis/{k}",apis[k],1500),"api_records":len(apis[k]),
            "product_status":product["status"],"prior_sdk_symbol_index":prior,"new_non_provider_source_candidates":len(standalone)}
    packages=[]
    for row in load(a.atlas/"data/pulumi.json.gz"):
        key=":".join(str(row[k]) for k in ("source","publisher","name","version"))
        path=src/"pulumi"/(hashlib.sha256(key.encode()).hexdigest()[:24]+".json")
        m=load(path) if path.exists() else {"key":key,"package":row,"status":"not attempted"}
        counts["pulumi_packages"]+=1
        counts["pulumi_attempted"]+=m["status"]!="not attempted"
        counts["pulumi_schemas_retrieved"]+=m["status"]=="retrieved schema metadata"
        for field in ("resources","functions","types"):counts["pulumi_"+field]+=len(m.get(field,[]))
        packages.append(m)
    summary["pulumi"]=chunks("pulumi/packages",packages,8)
    summary["counts"]=dict(counts);summary["languages"]=dict(langs)
    summary["caveat"]="Static source declaration candidates (not unique callable SDK methods), OpenAPI paths, proto/CLI candidates and product navigation evidence. No source execution, credentialed API calls, or new provider plugin validation."
    (dest/"evidence-manifest.json").write_text(json.dumps(summary,sort_keys=True,separators=(",",":"))+"\n")
    print(json.dumps({"counts":counts,"languages":langs,"providers_with_source_symbols":sum(x["declarations"]>0 for x in summary["providers"].values())},indent=2))
if __name__=="__main__":main()
