"""Read-only stdio service. No filesystem path import, credentials or cloud execution."""
from mcp.server.fastmcp import FastMCP
import engine
server=FastMCP("Scout integration workspaces")

@server.tool()
def integration_summary() -> dict:
    """Get counts by evidence level; not live integrations."""
    return engine.summary()
@server.tool()
def search_integrations(query: str="",state: str="",offset: int=0,limit: int=25) -> dict:
    """Search address-specific adapters."""
    return engine.search(query,state,offset,limit)
@server.tool()
def inspect_integration(address: str) -> dict:
    """Return bounded integration status and evidence, with document counts."""
    r=engine.get(address)
    return {**{k:v for k,v in r.items() if k not in ('documents','details')},'document_entries':len(r['documents']),'detail_entries':len(r['details'])}
@server.tool()
def initialization_config(address: str) -> dict:
    """Return exact source and version requirements; no resource or execution."""
    return engine.provider_config(engine.get(address))
@server.tool()
def integration_objects(address: str,kind: str="",query: str="",offset: int=0,limit: int=25) -> dict:
    """Page machine-schema and documented object evidence without guessing names."""
    return engine.list_objects(address,kind,query,offset,limit)
@server.tool()
def inspect_object(address: str,kind: str,name: str) -> dict:
    """Get exact existing schema or document-derived fields."""
    return engine.inspect_object(address,kind,name)
@server.tool()
def draft_terraform(address: str,kind: str,name: str,inputs: dict,provider_inputs: dict | None=None,allow_document_draft: bool=False) -> dict:
    """Generate offline JSON, using existing schema or explicit documentation draft. Never run it."""
    return engine.build_terraform(address,kind,name,inputs,provider_inputs,allow_document_draft=allow_document_draft)
@server.tool()
def search_pulumi(query: str="",offset: int=0,limit: int=25) -> dict:
    """Search observed Pulumi package schema shapes."""
    return engine.pulumi_search(query,offset,limit)
@server.tool()
def pulumi_objects(key: str,kind: str="resources",query: str="",offset: int=0,limit: int=25) -> dict:
    """List observed schema tokens."""
    return engine.pulumi_objects(key,kind,query,offset,limit)
@server.tool()
def inspect_pulumi_object(key: str,kind: str,token: str) -> dict:
    """Return the retained public shape with digest."""
    return engine.pulumi_inspect(key,kind,token)
@server.tool()
def draft_pulumi_resource(key: str,token: str,inputs: dict,logical_name: str="example") -> dict:
    """Generate a validated, non-executing Pulumi YAML resource fragment."""
    return engine.build_pulumi(key,token,inputs,logical_name)
@server.tool()
def draft_pulumi_invoke(key: str,token: str,inputs: dict,logical_name: str="result") -> dict:
    """Generate a non-executing Pulumi invoke fragment, not a live API call."""
    return engine.build_pulumi_invoke(key,token,inputs,logical_name)

if __name__=="__main__":server.run(transport="stdio")
