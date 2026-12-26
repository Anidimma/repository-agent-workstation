import argparse,asyncio,json,sys
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from .core import PACK,checked_abs
async def check_apps(session, names):
    report={}
    for app,tool in (("resolve","resolve_project_status"),("houdini","houdini_status"),("mujoco","mujoco_status")):
        if tool not in names:
            report[app]="disabled or manual"
            continue
        try:
            result=await asyncio.wait_for(session.call_tool(tool,{}),timeout=90)
            report[app]="failed: "+str(result.content)[:400] if result.isError else "ready"
        except Exception as exc:
            report[app]="failed: "+str(exc)[:400]
    return report

async def main(repo,schema,live=False):
    params=StdioServerParameters(command=sys.executable,args=["-m","creative_bridge.server","--root",str(checked_abs(repo,"dir"))],cwd=str(PACK))
    async with stdio_client(params) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()
            tools=await session.list_tools()
            result=await session.call_tool("creative_info",{})
            if result.isError:raise RuntimeError("creative_info failed")
            health=await check_apps(session,{t.name for t in tools.tools}) if live else {}
            print(json.dumps({"worker_checks":health,"tools":[t.model_dump(mode="json") if schema else t.name for t in tools.tools],"project":result.model_dump(mode="json")},indent=2))
            if any(v.startswith("failed") for v in health.values()):
                raise RuntimeError("One or more worker checks failed")
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("repository");a.add_argument("--schema",action="store_true");a.add_argument("--check-apps",action="store_true");args=a.parse_args();asyncio.run(main(args.repository,args.schema,args.check_apps))
