"""Read-only, source-attributed Scout infrastructure catalog. Python 3.10+."""
from __future__ import annotations
import argparse
import base64
import hashlib
from functools import lru_cache
import gzip
import json
import pathlib
import re
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent
INFRA = ROOT.parent
DATA = ROOT / "data"
MAX_RESULTS = 100

@lru_cache(maxsize=128)
def read(path: pathlib.Path) -> Any:
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            return json.load(handle)
    value = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(value, dict) and set(value) == {"encoding", "sha256", "data"} and value["encoding"] == "gzip+base64":
        raw = gzip.decompress(base64.b64decode(value["data"], validate=True))
        if hashlib.sha256(raw).hexdigest() != value["sha256"]:
            raise ValueError("catalog digest mismatch")
        return json.loads(raw)
    return value

def snapshot() -> dict:
    return read(DATA / "summary.json")

def _limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_RESULTS:
        raise ValueError("limit must be an integer from 1 to 100")
    return limit

def _query(query: str) -> str:
    if not isinstance(query, str) or not 1 <= len(query) <= 120:
        raise ValueError("query must contain 1–120 characters")
    return query.casefold()

def _provider(provider: str) -> dict:
    if not isinstance(provider, str):
        raise ValueError("invalid provider")
    rows = read(DATA / "providers.json")
    if provider not in rows:
        raise ValueError("unknown provider; see list_platforms")
    return rows[provider]

def list_platforms(query: str = "", limit: int = 75) -> list:
    q = _query(query) if query else ""
    return [{"key": key, "name": row["name"], "category": row["category"]}
            for key, row in read(DATA / "providers.json").items()
            if q in f"{key} {row['name']} {row['category']}".casefold()][:_limit(limit)]

def get_platform(provider: str) -> dict:
    return _provider(provider)

def registry_search(query: str, registry: str = "all", limit: int = 30) -> dict:
    q = _query(query)
    limit = _limit(limit)
    allowed = {"terraform", "opentofu", "opentofu-modules", "pulumi", "apis-guru"}
    if registry not in allowed | {"all"}:
        raise ValueError("unknown registry")
    registries = sorted(allowed) if registry == "all" else [registry]
    matches = []
    for registry in registries:
        for row in read(DATA / (registry + ".json.gz")):
            if q in json.dumps(row, ensure_ascii=False).casefold():
                matches.append({"registry": registry, **row})
    return {"matches": len(matches), "results": matches[:limit],
            "scope": "Registry entries/packages/API specs, not unique firms or facilities"}

def location_inventory(provider: str) -> dict:
    row = _provider(provider)
    return {"provider": provider, "candidate_terraform_data_sources": row["location_data_sources"],
            "documentation": row["api_reference"],
            "note": "Schema discovery only; no account inventory was queried. A region, zone, campus, or edge POP is not a physical facility."}

def facilities(country: str = "", limit: int = 20) -> dict:
    data = read(DATA / "facility-aggregates.json")
    limit = _limit(limit)
    if country and not re.fullmatch(r"[A-Za-z]{2}", country):
        raise ValueError("use a two-letter country code")
    code = country.upper()
    return {"source": data["source"], "scope": data["scope"], "total": data["active_facility_records"],
            "country": code or None, "country_count": data["by_country"].get(code, 0) if code else None,
            "country_distribution": sorted(data["by_country"].items(),key=lambda x:(-x[1],x[0]))[:limit] if not code else None,
            "organizations": data["organizations"], "countries_territories": data["countries_territories"]}

def location_scopes(cloud: str) -> dict:
    data = read(DATA / "public-cloud-scopes.json")
    if cloud not in data:
        raise ValueError("available: " + ", ".join(sorted(data)))
    return data[cloud]

def sdk_search(provider: str, query: str, limit: int = 30) -> dict:
    row = _provider(provider)
    q, limit = _query(query), _limit(limit)
    results, count = [], 0
    for package in row["sdk_packages"]:
        path = package.get("symbol_index")
        if not path:
            continue
        for symbol in read(DATA / path):
            if q in " ".join(map(str, symbol)).casefold():
                count += 1
                if len(results) < limit:
                    results.append({"package":package["package"], "version":package.get("version"),
                                    "language":package.get("language","python"),"symbol":symbol})
    return {"matches":count,"results":results,"scope":"Static public symbol candidates, not callable or exhaustive API methods; no imports executed"}

def cli_catalog(provider: str, limit: int = 30, query: str = "") -> dict:
    row = _provider(provider)
    limit = _limit(limit)
    q = _query(query) if query else ""
    records = []
    for package in row["sdk_packages"]:
        for cmd in package.get("console_scripts", []):
            records.append({"package":package["package"],"version":package.get("version"),"kind":"console_script", "entry":cmd})
        binary = package.get("bin")
        if binary:
            records.append({"package":package["package"],"version":package.get("version"),"kind":"npm_bin", "entry":binary})
        if package.get("command_index"):
            for cmd in read(DATA / package["command_index"]):
                records.append({"package":package["package"],"kind":"static_candidate","entry":cmd})
    records = [x for x in records if q in json.dumps(x).casefold()]
    return {"matches":len(records),"results":records[:limit],
            "scope":"Static entry points or literal command definitions. Not an executed help tree; some candidates may be unrelated/deprecated."}

def api_operations(provider: str, query: str = "GET", limit: int = 30) -> dict:
    row = _provider(provider)
    q, limit = _query(query), _limit(limit)
    results, count = [], 0
    for source in row["api_indexes"]:
        records = []
        if source["type"] == "existing-official":
            base = INFRA / "next-tools" / "rest" / source["key"]
            for f in read(base / "manifest.json"):
                records.extend(read(base / f))
        elif source["type"] in {"third-party-historical","public-vendor-spec"}:
            records = read(DATA / source["file"])
        for entry in records:
            if q in json.dumps(entry, ensure_ascii=False).casefold():
                count += 1
                if len(results) < limit:
                    results.append({"reference":source["source"],"scope":source["type"],**entry})
    return {"matches":count,"results":results,"scope":"Offline operation index. No API calls, auth, or credentials."}

def terraform_objects(provider: str, query: str, kind: str = "data", limit: int = 30) -> dict:
    _provider(provider)
    if kind not in {"data", "resource", "ephemeral", "function"}:
        raise ValueError("invalid kind")
    q, limit = _query(query), _limit(limit)
    index = read(INFRA / provider / "index.json").get(kind, {})
    matches = sorted(x for x in index if q in x.casefold())
    return {"matches":len(matches), "results":matches[:limit], "provider":provider, "kind":kind}

def terraform_schema(provider: str, kind: str, name: str) -> dict:
    _provider(provider)
    if kind not in {"data", "resource", "ephemeral", "function"}:
        raise ValueError("invalid kind")
    index = read(INFRA / provider / "index.json").get(kind, {})
    if name not in index:
        raise ValueError("unknown exact exported Terraform object")
    schema = read(INFRA / provider / "catalog" / index[name])[name]
    return {"provider": provider, "kind": kind, "name": name, "schema":schema, "live_execution":False}

def validation_status(provider: str) -> dict:
    row = _provider(provider)
    return {"provider":provider,"terraform":row["terraform"], "upstream_examples":row["examples"],
            "sdk_packages":row["sdk_packages"],"api_indexes":row["api_indexes"],
            "live_test":"not_run_offline_only", "undocumented_apis":"not discoverable or authorized"}

def deployment_recipe(provider: str, kind: str, name: str) -> dict:
    terraform_schema(provider, kind, name)
    return {"provider":provider, "object":name,"kind":kind,"execution":False,
            "required_approval":["account/project", "region", "isolated state", "resource names",
                                 "scoped role", "cost cap", "exact reviewed plan", "independent cleanup approval"],
            "offline_command":["python",f"infrastructure/{provider}/catalog.py","--kind",kind,"--name",name,"--example"],
            "live_recipe":"See LIVE_TESTING.md. No cloud action or credentials are accepted by this tool."}

def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    for key in ("summary","platforms","facilities"):sub.add_parser(key)
    p=sub.add_parser("provider");p.add_argument("provider")
    p=sub.add_parser("registry");p.add_argument("query");p.add_argument("--registry",default="all");p.add_argument("--limit",type=int,default=30)
    for key in ("sdk","api","cli"):
        p=sub.add_parser(key);p.add_argument("provider");p.add_argument("query");p.add_argument("--limit",type=int,default=30)
    p=sub.add_parser("locations");p.add_argument("provider")
    p=sub.add_parser("schema");p.add_argument("provider");p.add_argument("kind");p.add_argument("name")
    p=sub.add_parser("validation");p.add_argument("provider")
    a=parser.parse_args()
    out={"summary":lambda:snapshot(),"platforms":lambda:list_platforms(),"facilities":lambda:facilities(),
         "provider":lambda:get_platform(a.provider),"registry":lambda:registry_search(a.query,a.registry,a.limit),
         "sdk":lambda:sdk_search(a.provider,a.query,a.limit),"api":lambda:api_operations(a.provider,a.query,a.limit),
         "cli":lambda:cli_catalog(a.provider,a.limit,a.query),"locations":lambda:location_inventory(a.provider),
         "schema":lambda:terraform_schema(a.provider,a.kind,a.name),"validation":lambda:validation_status(a.provider)}[a.action]()
    print(json.dumps(out,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
