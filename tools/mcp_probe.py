"""Read-only MCP health check; direct SDK call, not a test of Codex approvals."""
import argparse,asyncio,json,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
p=argparse.ArgumentParser();p.add_argument("repository");p.add_argument("--schema",action="store_true");a=p.parse_args()
async def main():
    root=str(Path(a.repository).resolve());pkg=str(Path(__file__).resolve().parents[1])
    async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","bridge.server","--root",root],cwd=pkg)) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize()
            tools=await s.list_tools()
            if a.schema:print(json.dumps([t.model_dump(mode="json",exclude_none=True) for t in tools.tools],indent=2))
            else:
                result=await s.call_tool("project_info",{})
                print(json.dumps({"tools":[t.name for t in tools.tools],"project":result.model_dump(mode="json")},indent=2))
                if result.isError:raise RuntimeError("project_info failed")
asyncio.run(main())
