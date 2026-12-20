"""Local MCP server for schema inspection, offline request drafts and protobuf encoding."""
import api,providers,rpc,releases,documents,evidence
from mcp.server.fastmcp import FastMCP
server=FastMCP('Scout provider contracts')
def register(prefix,module,names):
    for name in names.split():
        fn=getattr(module,name)
        server.tool(name=prefix+'_'+name,description=fn.__doc__ or f'Offline {prefix} {name}. No cloud calls.')(fn)
register('evidence',evidence,'search fields inspect check')
register('documents',documents,'search')
register('registry',releases,'search status initialize candidate')
register('tofu',providers,'search provenance objects inspect template build documentation')
register('rest',api,'routes operation definition draft check_response')
register('rpc',rpc,'routes inspect encode decode')
import sys
sys.path.insert(0, str(providers.ROOT.parents[1] / 'applications' / 'mcp'))
import scout_apps
register('app',scout_apps,'search inspect check draft response provider symbols')
import bindings
register('binding',bindings,'search operations inspect draft guide categories documents_by_category')
@server.tool()
def available_contracts() -> dict:
    """Summarize observed release, archive, REST and RPC coverage."""
    import json
    return {'review':evidence.index()['counts'],'registry':json.loads((providers.ROOT/'releases.json').read_text())['counts'],'archive':providers.INDEX['counts'],'rest':api.INDEX,'rpc':rpc.INDEX}
if __name__=='__main__':server.run(transport='stdio')
