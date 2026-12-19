"""Local read-only stdio MCP server for the full discovery ledger."""
from mcp.server.fastmcp import FastMCP
import catalog
server=FastMCP("Scout Infrastructure Frontier")
for tool in (catalog.summary,catalog.search_addresses,catalog.inspect_address,catalog.search_repository_groups,catalog.provider_plan,
             catalog.provider_evidence,catalog.search_symbols,catalog.search_apis,catalog.product_evidence,
             catalog.search_pulumi,catalog.pulumi_tokens):
    server.tool()(tool)
if __name__=="__main__":server.run(transport="stdio")
