"""Real MCP stdio handshake, tools/list and tools/call; no cloud/network calls."""
import os
import sys
import pathlib
import unittest
import asyncio

ROOT=pathlib.Path(__file__).resolve().parents[1]
try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:
    ClientSession=None

@unittest.skipUnless(ClientSession is not None,"install pinned MCP SDK to run protocol tests")
class MCPTests(unittest.TestCase):
    def run_session(self, scoped):
        async def go():
            env=dict(os.environ)
            env["QUANTURA_PROVIDER"]=scoped
            params=StdioServerParameters(command=sys.executable,args=[str(ROOT/"mcp_server.py")],env=env)
            async with stdio_client(params) as (read,write):
                async with ClientSession(read,write) as s:
                    await s.initialize()
                    tools=await s.list_tools()
                    self.assertEqual(len(tools.tools),14)
                    r=await s.call_tool("location_discovery",{"provider":"runpod"})
                    self.assertFalse(r.isError)
                    self.assertIn("runpod_data_centers",str(r.content))
                    r=await s.call_tool("list_platforms",{"limit":1})
                    self.assertFalse(r.isError)
                    if scoped:
                        self.assertIn("runpod",str(r.content))
                        r=await s.call_tool("provider_documentation",{"provider":"aiven"})
                        self.assertTrue(r.isError)
                    r=await s.call_tool("plan_deployment",{"provider":"runpod","kind":"data","name":"runpod_data_centers"})
                    self.assertFalse(r.isError)
                    self.assertIn("independent cleanup approval",str(r.content))
        asyncio.run(go())
    def test_unscoped(self): self.run_session("")
    def test_scoped(self): self.run_session("runpod")
