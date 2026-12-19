"""Shared, fail-closed CLI for provider-specific catalog modules.

Offline by default. Live inventory is deliberately restricted to the single
reviewable operation recorded per service; mutating operations are never sent.
"""
from __future__ import annotations

import argparse
import importlib
import inspect
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_REGION = "us-east-1"

def load_params(path: str | None) -> dict:
    if not path:
        return {}
    parsed = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError("Parameter file must contain a JSON object")
    return parsed

def require_exact_confirmation(provider, service, operation, confirm):
    expected = f"{provider}:{service}:{operation}"
    if not operation or confirm != expected:
        raise ValueError(f"Live inventory requires --confirm {expected!r}")

def summarize(value):
    """No resource names, contents, identifiers, credentials or responses printed."""
    if isinstance(value, dict):
        return {"response_field_count": len(value),
                "array_lengths": {str(k): len(v) for k, v in value.items() if isinstance(v, list)}}
    if isinstance(value, (list, tuple)):
        return {"count": len(value)}
    return {"response_type": type(value).__name__}

def aws_plan(spec, operation, params, args):
    import botocore.session
    from botocore.validate import validate_parameters
    sess = botocore.session.get_session()
    model = sess.get_service_model(spec["id"])
    if operation is None:
        return {"service": model.service_name, "api_version": model.api_version,
                "operations": sorted(model.operation_names)}
    if operation not in model.operation_names:
        raise ValueError(f"Operation is not in installed SDK model: {operation}")
    op = model.operation_model(operation)
    if op.input_shape is None:
        if params:
            raise ValueError("This operation has no input parameters")
    else:
        validate_parameters(params, op.input_shape)
    result = {"operation": operation, "api_version": model.api_version,
              "required": sorted(op.input_shape.required_members if op.input_shape else []),
              "provided_fields": sorted(params), "live_inventory_only": operation == spec["inventory"]}
    if not args.live:
        return result
    require_exact_confirmation("aws", spec["id"], operation, args.confirm)
    if operation != spec["inventory"]:
        raise ValueError("Only the catalog's designated inventory operation may execute")
    if not operation.startswith(("List", "Describe")):
        raise ValueError("Non-inventory AWS operation")
    from botocore import xform_name
    from botocore.config import Config
    if args.profile:
        sess.set_config_variable("profile", args.profile)
    client = sess.create_client(spec["id"], region_name=args.region,
                                config=Config(connect_timeout=5, read_timeout=20,
                                              retries={"mode":"standard","total_max_attempts":2}))
    try:
        response = getattr(client, xform_name(operation))(**params)
        result["summary"] = summarize(response)
        for item in response.values():
            if hasattr(item, "close") and callable(item.close):
                item.close()
    finally:
        client.close()
    return result

def gcp_plan(spec, operation, params, args):
    from googleapiclient import discovery, discovery_cache
    from google.auth.credentials import AnonymousCredentials
    raw = discovery_cache.get_static_doc(spec["id"], spec["version"])
    if not raw:
        raise ValueError("Installed discovery package lacks this API/version")
    doc = json.loads(raw)
    def methods(node, prefix=()):
        for name, method in node.get("methods", {}).items():
            yield ".".join((*prefix, name)), method
        for name, child in node.get("resources", {}).items():
            yield from methods(child, (*prefix, name))
    available = dict(methods(doc))
    if operation is None:
        return {"service":spec["id"], "version":spec["version"],
                "operations":sorted(available)}
    if operation not in available:
        raise ValueError("Operation not present in installed discovery document")
    method = available[operation]
    credential = AnonymousCredentials()
    if args.live:
        require_exact_confirmation("gcp", spec["id"], operation, args.confirm)
        if operation != spec["inventory"] or method.get("httpMethod") != "GET":
            raise ValueError("Only designated GET list inventory may execute")
        import google.auth
        credential, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    api = discovery.build_from_document(raw, credentials=credential)
    try:
        chain = operation.split(".")
        target = api
        for segment in chain[:-1]:
            target = getattr(target, segment)()
        request = getattr(target, chain[-1])(**params)
        result={"operation":operation,"http_method":method.get("httpMethod"),
                "required":sorted(k for k,v in method.get("parameters",{}).items() if v.get("required")),
                "provided_fields":sorted(params), "version":spec["version"]}
        if args.live:
            result["summary"]=summarize(request.execute(num_retries=0))
        return result
    finally:
        api.close()

def azure_plan(spec, operation, params, args):
    if operation not in (None, "providers.get"):
        raise ValueError("This ARM namespace supports provider metadata discovery only")
    if params:
        raise ValueError("Pass subscription through --subscription or AZURE_SUBSCRIPTION_ID")
    result={"namespace":spec["id"],"operation":"providers.get",
            "required":["subscription_id"], "note":"Does not register a provider"}
    if not args.live:
        return result
    require_exact_confirmation("azure", spec["id"], "providers.get", args.confirm)
    subscription=args.subscription or os.getenv("AZURE_SUBSCRIPTION_ID")
    if not subscription:
        raise ValueError("Supply --subscription or AZURE_SUBSCRIPTION_ID")
    from azure.identity import DefaultAzureCredential
    from azure.mgmt.resource import ResourceManagementClient
    credential=DefaultAzureCredential()
    client=ResourceManagementClient(credential,subscription)
    try:
        provider=client.providers.get(spec["id"])
        result["summary"]={"registration_state":provider.registration_state,
                           "resource_type_count":len(provider.resource_types or [])}
    finally:
        client.close()
        credential.close()
    return result

def oci_plan(spec, operation, params, args):
    module=importlib.import_module("oci."+spec["id"])
    clients={x["class"]:x for x in spec["clients"]}
    if operation is None:
        return {"service":spec["id"],"clients":sorted(clients),
                "inventory_candidates":[x for x in spec["clients"] if x["inventory"]]}
    cls, sep, method=operation.partition(".")
    if not sep or cls not in clients or not method or method.startswith("_"):
        raise ValueError("Unknown OCI client/operation")
    typ=getattr(module,cls)
    func=getattr(typ,method)
    if not callable(func):
        raise ValueError("Requested operation is not callable")
    signature=inspect.signature(func)
    signature.bind(None,**params)
    result={"client":cls,"operation":operation,"provided_fields":sorted(params)}
    if not args.live:
        return result
    require_exact_confirmation("oci", spec["id"], operation, args.confirm)
    if method!=clients[cls]["inventory"] or not method.startswith(("list_","describe_")):
        raise ValueError("Only catalog-designated OCI inventory may execute")
    import oci
    config=oci.config.from_file(profile_name=args.profile or "DEFAULT")
    if args.oci_region:
        config["region"]=args.oci_region
    client=typ(config,timeout=(5,20),retry_strategy=oci.retry.NoneRetryStrategy())
    response=getattr(client,method)(**params)
    result["summary"]=summarize(response.data)
    return result

# Verified Snowflake Python API collection paths. Others support SDK inspection only.
SNOW_PATHS = {
    "database": ("databases",),
    "schema": ("databases","$database","schemas"),
    "warehouse": ("warehouses",),
    "table": ("databases","$database","schemas","$schema","tables"),
    "view": ("databases","$database","schemas","$schema","views"),
    "stage": ("databases","$database","schemas","$schema","stages"),
    "task": ("databases","$database","schemas","$schema","tasks"),
    "user": ("users",),
    "role": ("roles",),
}
def snowflake_plan(spec, operation, params, args):
    mod=importlib.import_module("snowflake.core."+spec["id"])
    classes=[name for name in spec["collections"] if hasattr(mod,name)]
    path=SNOW_PATHS.get(spec["id"])
    result={"resource":spec["id"],"collections":classes,"live_collection":list(path or ()),
            "provided_fields":sorted(params)}
    if operation is not None and operation!="iter":
        raise ValueError("Snowflake catalog exposes only collection.iter")
    if not args.live:
        return result
    require_exact_confirmation("snowflake",spec["id"],"iter",args.confirm)
    if not path or operation!="iter":
        raise ValueError("No reviewed live collection path for this SDK module")
    from snowflake.connector import connect
    from snowflake.core import Root
    expected={p[1:] for p in path if p.startswith("$")}
    if set(params)!=expected or any(not isinstance(v,str) or not v for v in params.values()):
        raise ValueError(f"Parameters must be exactly these nonempty identifiers: {sorted(expected)}")
    # User-managed Snowflake connection profile, role and authentication (no embedded passwords).
    with connect(connection_name=args.profile or "default") as conn:
        resource=Root(conn)
        for part in path:
            resource=resource[params[part[1:]]] if part.startswith("$") else getattr(resource,part)
        from itertools import islice
        count=sum(1 for _ in islice(resource.iter(),args.limit))
    result["summary"]={"count_up_to_limit":count,"limit":args.limit}
    return result

RUNNERS={"aws":aws_plan,"gcp":gcp_plan,"azure":azure_plan,"oci":oci_plan,"snowflake":snowflake_plan}

def default_operation(provider,spec):
    if provider in ("aws","gcp"):
        return spec.get("inventory")
    if provider=="azure":
        return "providers.get"
    if provider=="oci":
        return next((f"{x['class']}.{x['inventory']}" for x in spec["clients"] if x.get("inventory")),None)
    if provider=="snowflake":
        return "iter" if spec["id"] in SNOW_PATHS else None
    return None

def run_service(provider,spec,argv=None):
    parser=argparse.ArgumentParser(description=f"{provider} {spec['id']}: offline catalog, plan and opt-in inventory")
    parser.add_argument("--operation",help="Exact SDK operation to inspect/validate")
    parser.add_argument("--inventory",action="store_true",help="Select documented inventory operation")
    parser.add_argument("--list-operations",action="store_true",help="Inspect installed SDK model, no cloud calls")
    parser.add_argument("--params-file",help="JSON parameters; never include secrets")
    parser.add_argument("--live",action="store_true",help="Explicit one-operation inventory call; charges may apply")
    parser.add_argument("--confirm",help="Exact provider:service:operation confirmation")
    parser.add_argument("--region",default=DEFAULT_REGION)
    parser.add_argument("--oci-region")
    parser.add_argument("--profile")
    parser.add_argument("--subscription")
    parser.add_argument("--limit",type=int,default=10)
    args=parser.parse_args(argv)
    if not 1<=args.limit<=100:
        parser.error("--limit must be 1..100")
    if sum((bool(args.operation),args.inventory,args.list_operations)) > 1:
        parser.error("Choose one of --operation, --inventory, --list-operations")
    if args.list_operations and (args.live or args.params_file):
        parser.error("--list-operations is offline and accepts no parameters")
    if args.live and not (args.inventory or args.operation):
        parser.error("Select an operation explicitly for live access")
    operation=default_operation(provider,spec) if args.inventory else args.operation
    if args.live and not operation:
        parser.error("This service has no designated live inventory operation")
    try:
        if args.list_operations:
            result=RUNNERS[provider](spec,None,{},args)
        elif not operation and not args.live:
            result={"mode":"catalog","provider":provider,**spec,
                    "default_inventory":default_operation(provider,spec)}
        else:
            result=RUNNERS[provider](spec,operation,load_params(args.params_file),args)
        print(json.dumps(result,indent=2,default=str))
        return 0
    except Exception as exc:
        # Do not log SDK wire responses, resource contents, credentials or parameter values.
        print(f"{provider}/{spec['id']}: {type(exc).__name__}; inspect local configuration and documentation",file=sys.stderr)
        return 1

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider",choices=sorted(RUNNERS))
    parser.add_argument("service")
    args, rest=parser.parse_known_args(argv)
    catalog=json.loads((ROOT/args.provider/"catalog.json").read_text())
    spec=next((x for x in catalog["services"] if x["id"]==args.service),None)
    if not spec:
        parser.error("Unknown service; see provider catalog.json")
    return run_service(args.provider,spec,rest)

if __name__=="__main__":
    sys.exit(main())
