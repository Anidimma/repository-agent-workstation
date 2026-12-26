"""Launch via: python -m bridge.server --root ABSOLUTE_REPOSITORY (stdio)."""
import argparse,sys,os
from typing import Any,Literal
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from .project import Project
from .comfy import Comfy
from .contract import scene
READ=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)
WRITE=ToolAnnotations(readOnlyHint=False,destructiveHint=False,idempotentHint=False,openWorldHint=False)
TOOL_GROUPS={
 "project":["project_info","list_project_files","read_project_text"],
 "blender":["blender_create_asset","blender_inspect_asset","blender_queue_preview","blender_job_status"],
 "unity":["unity_import_asset","unity_job_status"],
 "comfy":["comfy_approved_models","comfy_generate_texture","comfy_job_status","comfy_collect_texture","comfy_cancel_queued"]
}
def allowed(capabilities):return [t for c,ts in TOOL_GROUPS.items() if c in capabilities for t in ts]
def create_server(project):
    mcp=FastMCP("Repository Agent Bridge")
    @mcp.tool(annotations=READ)
    def project_info()->dict:
        """Return identity and enabled application capabilities for this one project."""
        return project.info()
    @mcp.tool(annotations=READ)
    def list_project_files(path:str=".")->list[dict]:
        """List approved project-relative directory; sensitive/runtime paths and symlinks excluded."""
        return project.list_files(path)
    @mcp.tool(annotations=READ)
    def read_project_text(path:str)->dict:
        """Read a project-relative UTF-8 file up to 200KB; no secrets, junctions or cross-repo paths."""
        return project.read_text(path)
    if "blender" in project.capabilities:
        @mcp.tool(annotations=WRITE)
        def blender_create_asset(asset_id:str,objects:list[dict[str,Any]],camera:dict[str,list[float]]|None=None)->dict:
            """Create original Blender primitive scene and .blend/.fbx/.glb exports. Objects: unique name, kind cube/sphere/cone/cylinder/plane/torus, optional location, scale, rotation degrees, RGB color, collection. Max 80. New asset ID only; never overwrites. Human approval requested by Codex."""
            spec={"asset_id":asset_id,"objects":objects}
            if camera is not None:spec["camera"]=camera
            return project.create_asset(spec)
        @mcp.tool(annotations=READ)
        def blender_inspect_asset(asset_id:str)->dict:
            """Reopen a generated Blender file with autoexec disabled and return mesh metrics."""
            return project.inspect_asset(asset_id)
        @mcp.tool(annotations=WRITE)
        def blender_queue_preview(asset_id:str,objects:list[dict[str,Any]])->dict:
            """Queue structured live Blender preview for manual application in currently saved authorized scene. Does not save the scene."""
            return project.queue_live({"asset_id":asset_id,"objects":objects})
        @mcp.tool(annotations=READ)
        def blender_job_status(job_id:str)->dict:
            """Inspect status of a locally owned live-preview job."""
            return project.job_status("blender",job_id)
    if "unity" in project.capabilities:
        @mcp.tool(annotations=WRITE)
        def unity_import_asset(asset_id:str,mode:Literal["queue","batch"]="queue")->dict:
            """Import verified generated FBX into configured Unity project and create new prefab and demo scene. Queue for human-operated live Editor, or run trusted batch mode with explicit approval."""
            return project.unity_job(asset_id,mode)
        @mcp.tool(annotations=READ)
        def unity_job_status(job_id:str)->dict:
            """Read an owned Unity import job result."""
            return project.job_status("unity",job_id)
    if "comfy" in project.capabilities:
        @mcp.tool(annotations=READ)
        def comfy_approved_models()->dict:
            """List operator-approved checkpoints actually available on this project's dedicated ComfyUI worker."""
            return Comfy(project).models()
        @mcp.tool(annotations=WRITE)
        def comfy_generate_texture(checkpoint:str,prompt:str,negative:str="",width:int=512,height:int=512,steps:int=16,seed:int=1)->dict:
            """Submit bounded one-image stock-node text-to-image recipe. Requires explicit Codex approval; no arbitrary custom nodes or global queue operations."""
            return Comfy(project).submit(checkpoint,prompt,negative,width,height,steps,seed)
        @mcp.tool(annotations=READ)
        def comfy_job_status(job_id:str)->dict:
            """Check only a prompt ID submitted by this repository."""
            return Comfy(project).status(job_id)
        @mcp.tool(annotations=WRITE)
        def comfy_collect_texture(job_id:str)->dict:
            """Copy validated owned PNG outputs to new generated-texture asset folder."""
            return Comfy(project).collect(job_id)
        @mcp.tool(annotations=WRITE)
        def comfy_cancel_queued(job_id:str)->dict:
            """Request deletion of this project's queued job only; does not interrupt another running job."""
            return Comfy(project).cancel_queued(job_id)
    return mcp
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--root",required=True);a=p.parse_args()
    create_server(Project(a.root)).run(transport="stdio")
