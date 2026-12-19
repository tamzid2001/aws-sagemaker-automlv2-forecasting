"""Offline provider-schema catalog and literal-only Terraform JSON generator.

No provider is configured, no network calls, state changes, or Terraform commands
are performed. Read generated files and the pinned provider documentation before
running Terraform yourself. This is shape checking, not a deployment guarantee.
"""
from __future__ import annotations
import argparse
import base64
import gzip
import hashlib
import json
import re
from pathlib import Path
from typing import Any

IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
OBJECT_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
PROVIDER = re.compile(r"^[a-z0-9-]+/[a-z0-9-]+$")
VERSION = re.compile(r"^\d+\.\d+\.\d+$")
KINDS = {"resource", "data", "ephemeral", "function"}

def read_json(path):
    value=json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(value,dict) and value.get("encoding")=="gzip+base64" and set(value)=={"encoding","sha256","data"}:
        raw=gzip.decompress(base64.b64decode(value["data"],validate=True))
        if hashlib.sha256(raw).hexdigest()!=value["sha256"]: raise ValueError("catalog digest mismatch")
        return json.loads(raw)
    return value

def error(path, message):
    raise ValueError(f"{path}: {message}")

def is_var(value):
    return isinstance(value, dict) and set(value) == {"$variable"}

def contains_sensitive(schema):
    return schema.get("sensitive", False) or any(
        contains_sensitive(v) for v in schema.get("attributes", {}).values()
    ) or any(contains_sensitive(v) for v in schema.get("blocks", {}).values()) or (
        contains_sensitive(schema["nested"]) if "nested" in schema else False
    ) or (contains_sensitive(schema["block"]) if "block" in schema else False)

def var_ref(value, variables, path):
    name = value["$variable"]
    if not isinstance(name, str) or not IDENT.fullmatch(name):
        error(path, "variable name must be a safe identifier")
    variables[name] = {"type": "any", "sensitive": True, "nullable": False}
    return "${var." + name + "}"

def literal(value):
    if isinstance(value, str):
        return value.replace("${", "$${").replace("%{", "%%{")
    if isinstance(value, list):
        return [literal(v) for v in value]
    if isinstance(value, dict):
        return {literal(k): literal(v) for k, v in value.items()}
    return value

def check_type(value, spec, path):
    if value is None: error(path, "null is unsupported; omit optional fields")
    if spec is None or spec == "dynamic": return
    if spec == "string" and not isinstance(value, str): error(path, "expected string")
    if spec == "bool" and type(value) is not bool: error(path, "expected boolean")
    if spec == "number" and type(value) not in (int, float): error(path, "expected number")
    if isinstance(spec, list) and spec:
        kind, inner = spec[0], spec[1]
        if kind in ("list", "set"):
            if not isinstance(value, list): error(path, "expected list")
            for i, v in enumerate(value): check_type(v, inner, f"{path}[{i}]")
        elif kind == "map":
            if not isinstance(value, dict): error(path, "expected object")
            for k,v in value.items(): check_type(v, inner, f"{path}.{k}")
        elif kind == "tuple":
            if not isinstance(value, list) or len(value) != len(inner): error(path, "tuple arity mismatch")
            for i,(v,t) in enumerate(zip(value,inner)): check_type(v,t,f"{path}[{i}]")
        elif kind == "object":
            if not isinstance(value,dict) or set(value) != set(inner): error(path,"object attributes mismatch")
            for k,v in value.items(): check_type(v,inner[k],f"{path}.{k}")

def check_nested(value, schema, variables, path, *, block=False):
    mode=schema.get("mode","single")
    shape=schema.get("block",schema)
    if not block and is_var(value):
        return var_ref(value,variables,path)
    if mode in ("single","group"):
        return check_block(value,shape,variables,path)
    if mode in ("set","list"):
        if not isinstance(value,list): error(path,"expected array")
        n=len(value)
        if n < schema.get("min",0) or (schema.get("max",0) and n>schema["max"]):
            error(path,"block cardinality outside schema bounds")
        return [check_block(v,shape,variables,f"{path}[{i}]") for i,v in enumerate(value)]
    if mode=="map":
        if not isinstance(value,dict): error(path,"expected keyed object")
        return {k:check_block(v,shape,variables,f"{path}.{k}") for k,v in value.items()}
    error(path,"unrecognized nesting mode")

SECRET_FIELD = re.compile(r"(^|_)(password|passwd|secret|token|private_key|access_key|api_key|client_secret|credential|credentials)(_|$)", re.I)

def check_attr(value, attr, variables, path):
    if is_var(value): return var_ref(value,variables,path)
    if attr.get("sensitive") or attr.get("write_only") or SECRET_FIELD.search(path.split(".")[-1]): error(path,"sensitive values must use a $variable reference, not a literal")
    if "nested" in attr: return check_nested(value,attr["nested"],variables,path)
    check_type(value,attr.get("type"),path)
    return literal(value)

def check_block(values, schema, variables, path="input"):
    if not isinstance(values,dict): error(path,"expected JSON object")
    attrs, blocks=schema.get("attributes",{}),schema.get("blocks",{})
    unknown=set(values)-set(attrs)-set(blocks)
    if unknown: error(path,"unknown fields: "+", ".join(sorted(unknown)))
    missing=[k for k,v in attrs.items() if v.get("required") and k not in values]
    missing += [k for k,v in blocks.items() if v.get("min",0)>0 and k not in values]
    if missing: error(path,"required fields missing: "+", ".join(sorted(missing)))
    output={}
    for k,v in values.items():
        p=f"{path}.{k}"
        if k in attrs:
            a=attrs[k]
            if not (a.get("required") or a.get("optional")): error(p,"read-only/computed field")
            output[k]=check_attr(v,a,variables,p)
        else: output[k]=check_nested(v,blocks[k],variables,p,block=True)
    return output

def required_example(schema,prefix="input"):
    out={}
    for k,v in schema.get("attributes",{}).items():
        if v.get("required"):
            out[k]={"$variable":re.sub("[^A-Za-z0-9_]","_",prefix+"_"+k)}
    for k,v in schema.get("blocks",{}).items():
        if not v.get("min",0): continue
        mode=v.get("mode","single")
        if mode in ("list","set"):
            out[k]=[required_example(v["block"],f"{prefix}_{k}_{i}") for i in range(v["min"])]
        elif mode=="map": out[k]={f"item{i}":required_example(v["block"],f"{prefix}_{k}_{i}") for i in range(v["min"])}
        else: out[k]=required_example(v["block"],f"{prefix}_{k}")
    return out

def function_args(values, spec, variables):
    if not isinstance(values,dict) or set(values)!={"args"} or not isinstance(values["args"],list):
        error("input","function inputs must be an object with args array")
    args=values["args"]; parameters=spec.get("parameters",[]); variadic=spec.get("variadic_parameter")
    if len(args)<len(parameters) or (not variadic and len(args)!=len(parameters)): error("args","incorrect function argument count")
    cooked=[]
    for i,v in enumerate(args):
        param=parameters[i] if i<len(parameters) else variadic
        if is_var(v): cooked.append(var_ref(v,variables,f"args[{i}]"))
        else:
            if v is None and param.get("allow_null_value"): cooked.append(None)
            else: check_type(v,param.get("type"),f"args[{i}]"); cooked.append(literal(v))
    return cooked

def build_config(metadata,kind,name,spec,values):
    source,version=metadata["source"],metadata["version"]
    if not PROVIDER.fullmatch(source) or not VERSION.fullmatch(version) or not OBJECT_IDENT.fullmatch(name) or kind not in KINDS:
        error("catalog","invalid provider/entry")
    short=source.split("/")[1]
    variables={}
    config={"terraform":{"required_version":">= 1.14.0","required_providers":{short:{"source":source,"version":version}}}}
    if kind=="function":
        args=function_args(values,spec,variables)
        # All function arguments become sensitive input variables; expressions are
        # never constructed from untrusted input values.
        refs=[]
        for i,(original,cooked) in enumerate(zip(values["args"],args)):
            if is_var(original): refs.append(cooked[2:-1])
            else:
                # Provider functions can operate on sensitive values. Never persist
                # a supplied literal as a variable default.
                error(f"args[{i}]","functions require $variable references")
        config["output"]={"result":{"value":"${provider::"+short+"::"+name+"("+", ".join(refs)+")}","sensitive":True}}
    else:
        config[kind]={name:{"example":check_block(values,spec,variables)}}
    if metadata.get("provider_required"):
        config["provider"]={short:{field:var_ref({"$variable":"provider_"+re.sub("[^A-Za-z0-9_]","_",field)},variables,"provider."+field) for field in metadata["provider_required"]}}
    if variables: config["variable"]=variables
    return config

def run(provider_dir, kind=None, name=None, shard=None, family=None):
    provider_dir=Path(provider_dir)
    metadata=read_json(provider_dir/"metadata.json")
    p=argparse.ArgumentParser(description="Offline Terraform schema and configuration generator")
    p.add_argument("--schema",action="store_true",help="show normalized provider schema")
    p.add_argument("--example",action="store_true",help="show required-input variable placeholders, not credentials")
    p.add_argument("--params-file",type=Path,help="JSON input (never put credentials in Git)")
    p.add_argument("--emit",type=Path,help="write config to a NEW directory; never invokes Terraform")
    if kind is None:
        p.add_argument("--kind",choices=sorted(KINDS))
        p.add_argument("--name")
        p.add_argument("--list",action="store_true",help="list all object types")
    a=p.parse_args()
    if kind is None:
        index=read_json(provider_dir/"index.json")
        if family is not None:
            allowed=read_json(provider_dir/"families.json")[family]
            index={k:{n:index[k][n] for n in ns} for k,ns in allowed.items()}
        if a.list or (family is not None and not a.kind and not a.name):
            for k in sorted(index):
                for n in sorted(index[k]): print(k,n)
            return
        kind,name=a.kind,a.name
        if not kind or not name or name not in index.get(kind,{}): p.error("choose --kind and --name from --list")
        shard=index[kind][name]
    spec=read_json(provider_dir/"catalog"/shard)[name]
    if a.schema: print(json.dumps(spec,indent=2,sort_keys=True));return
    example={"args":[{"$variable":f"arg_{i}"} for i,_ in enumerate(spec.get("parameters",[]))]} if kind=="function" else required_example(spec)
    if a.example: print(json.dumps(example,indent=2));return
    if a.emit:
        if not a.params_file: p.error("--emit requires --params-file; inspect --example first")
        try:
            values=read_json(a.params_file)
            config=build_config(metadata,kind,name,spec,values)
            if a.emit.exists(): error("output","directory already exists")
            a.emit.mkdir(parents=True,exist_ok=False)
            (a.emit/"main.tf.json").write_text(json.dumps(config,indent=2)+"\n",encoding="utf-8")
        except (ValueError,OSError,TypeError,KeyError) as e:
            # Do not echo provider inputs or credential values.
            p.error(str(e) if isinstance(e,ValueError) and not isinstance(e,json.JSONDecodeError) else type(e).__name__)
        print("Created config only. Review scope, credentials, price and Terraform plan; no resources created.")
        return
    if a.params_file: p.error("--params-file requires --emit")
    print(json.dumps({"provider":metadata["source"],"version":metadata["version"],"kind":kind,"name":name,
                      "required_inputs":list(example),"documentation":metadata["registry"]},sort_keys=True))
