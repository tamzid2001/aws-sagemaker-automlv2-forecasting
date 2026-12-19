"""Scout registry discovery MCP server. Local stdio, read-only, no credentials."""
from __future__ import annotations
import os
from mcp.server.fastmcp import FastMCP
import atlas

server=FastMCP("Quantura Infrastructure Registry Atlas")
# Deploy one installation for all providers, or one scoped stdio server per provider.
scope=os.environ.get("QUANTURA_PROVIDER","")
if scope:
    atlas.get_platform(scope)

def authorized(provider: str) -> None:
    if scope and provider != scope:
        raise ValueError("this server is scoped to "+scope)

@server.tool()
def catalog_summary() -> dict:
    """Get independently counted public registries and validation status."""
    return atlas.snapshot()

@server.tool()
def list_platforms(query: str="", limit: int=75) -> list:
    """List cataloged providers or filter by name/category."""
    if scope:
        atlas._limit(limit)
        return [x for x in atlas.list_platforms(query,75) if x["key"]==scope]
    return atlas.list_platforms(query,limit)

@server.tool()
def provider_documentation(provider: str) -> dict:
    """Get source-attributed vendor references and package inventories."""
    authorized(provider)
    return atlas.get_platform(provider)

@server.tool()
def search_registry(query: str, registry: str="all", limit: int=30) -> dict:
    """Search offline Terraform, OpenTofu, Pulumi or APIs.guru metadata."""
    return atlas.registry_search(query,registry,limit)

@server.tool()
def facility_counts(country: str="", limit: int=20) -> dict:
    """Count active PeeringDB facility records (not all worldwide buildings)."""
    return atlas.facilities(country,limit)

@server.tool()
def cloud_location_scopes(cloud: str) -> dict:
    """Get AWS/GCP region/scope labels observed in published IP range metadata."""
    return atlas.location_scopes(cloud)

@server.tool()
def location_discovery(provider: str) -> dict:
    """Find provider Terraform data-source candidates for region/zone/facility discovery."""
    authorized(provider)
    return atlas.location_inventory(provider)

@server.tool()
def search_sdk(provider: str, query: str, limit: int=30) -> dict:
    """Search static public SDK candidates; does not import or invoke them."""
    authorized(provider)
    return atlas.sdk_search(provider,query,limit)

@server.tool()
def search_cli(provider: str, query: str="", limit: int=30) -> dict:
    """Search package console scripts and static command candidates, not a live command tree."""
    authorized(provider)
    return atlas.cli_catalog(provider,limit,query)

@server.tool()
def search_api(provider: str, query: str="GET", limit: int=30) -> dict:
    """Search offline indexed method/path operations, not live endpoints."""
    authorized(provider)
    return atlas.api_operations(provider,query,limit)

@server.tool()
def search_terraform(provider: str, query: str, kind: str="data", limit: int=30) -> dict:
    """List matching exported Terraform objects."""
    authorized(provider)
    return atlas.terraform_objects(provider,query,kind,limit)

@server.tool()
def inspect_schema(provider: str,kind: str,name: str) -> dict:
    """Return the exact pinned Terraform object schema."""
    authorized(provider)
    return atlas.terraform_schema(provider,kind,name)

@server.tool()
def check_validation(provider: str) -> dict:
    """Report observed test results and coverage gaps."""
    authorized(provider)
    return atlas.validation_status(provider)

@server.tool()
def plan_deployment(provider: str,kind: str,name: str) -> dict:
    """Return an offline recipe and approval checklist. Never provisions."""
    authorized(provider)
    return atlas.deployment_recipe(provider,kind,name)

if __name__=="__main__":
    server.run(transport="stdio")
