import argparse
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from .core import Project, TOOLS, selected_tools
READ=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)
WRITE=ToolAnnotations(readOnlyHint=False,destructiveHint=False,idempotentHint=False,openWorldHint=False)
def make_server(p):
    m=FastMCP("Repository Creative Bridge")
    @m.tool(annotations=READ)
    def creative_info()->dict:
        """Report repository identity, base adapters, companion enablement and handoff modes."""
        return p.info()
    @m.tool(annotations=WRITE)
    def creative_queue_handoff(application:str,job_id:str,description:str,inputs:list[str],expected_outputs:list[str])->dict:
        """Create a new per-repository operator handoff. Inputs relative only. Expected outputs are extensions, e.g. .fbx. No application execution."""
        return p.queue(application,job_id,description,inputs,expected_outputs)
    @m.tool(annotations=READ)
    def creative_job_status(application:str,job_id:str)->dict:
        """Inspect a project-bound job and verify receipt output hashes if completed."""
        return p.status(application,job_id)
    @m.tool(annotations=READ)
    def resolve_project_status()->dict:
        """Read identity and timeline count of exact operator-bound open Resolve project. No project discovery."""
        return p.resolve("status")
    @m.tool(annotations=WRITE)
    def resolve_import_media(job_id:str,paths:list[str])->dict:
        """With explicit approval import up to 12 existing project-local media files to bound Resolve project, if enabled; no timeline changes or rendering."""
        return p.resolve("import",job_id,paths)
    @m.tool(annotations=READ)
    def houdini_status()->dict:
        """Run fixed version probe under configured hython, may check out application license."""
        return p.houdini("status")
    @m.tool(annotations=WRITE)
    def houdini_create_geometry(job_id:str,shape:str="box",size:float=1)->dict:
        """With approval construct a box or sphere. Export only fixed .bgeo.sc under a fresh job. No arbitrary HIP or Python."""
        return p.houdini("geometry",job_id,shape,size)
    @m.tool(annotations=READ)
    def mujoco_status()->dict:
        """Check MuJoCo version in configured simulation Python."""
        return p.mujoco("status")
    @m.tool(annotations=WRITE)
    def mujoco_simulate_pendulum(job_id:str,steps:int=400,angle_deg:float=25)->dict:
        """Run fixed bounded pendulum model, returns hashed CSV trajectory; no arbitrary XML or asset paths."""
        return p.mujoco("pendulum",job_id,steps,angle_deg)
    enabled = selected_tools(p.cfg["apps"])
    for name in TOOLS:
        if name not in enabled:
            m.remove_tool(name)
    return m
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",required=True)
    make_server(Project(p.parse_args().root)).run(transport="stdio")
