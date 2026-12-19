"""Fetch exact provider schemas with Terraform, without account credentials or plans.

Usage: python refresh.py --output NEW_DIRECTORY --terraform terraform
The same installed Terraform version should be used for all providers. This
downloads plugins from the official registry, verifies Terraform's checksums,
and writes their JSON schemas. It does not install provider skills or invoke APIs.
"""
import argparse,concurrent.futures,hashlib,json,os,pathlib,re,shutil,subprocess,sys

BASE=pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument("--output",required=True,type=pathlib.Path)
p.add_argument("--terraform",default="terraform")
p.add_argument("--provider",action="append",help="registry source, repeat to filter")
p.add_argument("--workers",type=int,default=2,choices=range(1,5))
a=p.parse_args()
exe=shutil.which(a.terraform)
if not exe: p.error("Terraform CLI not found")
out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
entries=json.loads((BASE/"providers.json").read_text())
if a.provider:
    unknown=set(a.provider)-{m["source"] for m in entries}
    if unknown:p.error("unknown registry source: "+", ".join(sorted(unknown)))
    entries=[m for m in entries if m["source"] in a.provider]
dirs={json.loads(path.read_text())["source"]:path.parent.name for path in BASE.parent.glob("*/metadata.json")}
def call(cmd,cwd,env):
    return subprocess.run([exe,*cmd],cwd=cwd,env=env,check=True,capture_output=True,text=True,timeout=300).stdout
def fetch(m):
    src,ver=m["source"],m["version"]
    if not re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+",src) or not re.fullmatch(r"\d+\.\d+\.\d+",ver):raise ValueError("invalid provider/version")
    d=out/dirs[src];proj=d/"project";proj.mkdir(parents=True)
    (proj/"main.tf.json").write_text(json.dumps({"terraform":{"required_providers":{src.split("/")[1]:{"source":src,"version":ver}}}}))
    # Do not inherit cloud credentials or provider plugin overrides.
    env={k:v for k,v in os.environ.items() if k in ("PATH","LANG","LC_ALL","HTTPS_PROXY","HTTP_PROXY","NO_PROXY","https_proxy","http_proxy","no_proxy","SSL_CERT_FILE","SSL_CERT_DIR")}
    home=d/"home";home.mkdir()
    rc=d/"terraform.rc";rc.write_text("provider_installation { direct {} }\n")
    env.update(HOME=str(home),TF_CLI_CONFIG_FILE=str(rc),TF_IN_AUTOMATION="1",CHECKPOINT_DISABLE="1")
    call(["init","-backend=false","-input=false","-no-color"],proj,env)
    model=json.loads(call(["providers","schema","-json"],proj,env))["provider_schemas"]["registry.terraform.io/"+src]
    raw=json.dumps(model,separators=(",",":")).encode();(d/"schema.json").write_bytes(raw)
    record={k:v for k,v in m.items() if k not in ("schema_sha256","resources","data_sources","ephemeral_resources","functions","starter","archive_sha256","download_url","source_index","provider_required","families")}
    record["starter"]={"validated":False,"reason":"Fresh schema extraction; starter must be revalidated separately."}
    record.update({"resources":len(model.get("resource_schemas",{})),"data_sources":len(model.get("data_source_schemas",{})),"ephemeral_resources":len(model.get("ephemeral_resource_schemas",{})),"functions":len(model.get("functions",{})),"schema_sha256":hashlib.sha256(raw).hexdigest()})
    (d/"metadata.json").write_text(json.dumps(record,indent=2)+"\n")
    research=BASE.parent/dirs[src]/"upstream-index.json"
    r=out/"research";r.mkdir(exist_ok=True);shutil.copyfile(research,r/(dirs[src]+".json"))
    print(src,ver,record["resources"],record["data_sources"],flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=a.workers) as pool:
    list(pool.map(fetch,entries))
