bl_info={"name":"Repository Agent Preview","author":"Repository Agent Workstation","version":(0,1,0),"blender":(4,0,0),"location":"View3D > Sidebar > Repo Agent","description":"Manually review and apply a safe structured preview tied to the open project","category":"3D View"}
import bpy, json, re
from pathlib import Path
from .contract import safe,no_reparse,scene
from .scene_ops import populate,describe
def locate():
    if not bpy.data.filepath:raise ValueError("Save the .blend inside the authorized repository before using this add-on")
    current=Path(bpy.data.filepath)
    for p in [current,*current.parents]:no_reparse(p)
    for root in current.parents:
        marker=root/".codex/bridge.local.json"
        if marker.is_file():
            cfg=json.loads(safe(root,".codex/bridge.local.json",True).read_text(encoding="utf-8"))
            if Path(cfg["root"]).resolve()!=root.resolve() or "blender" not in cfg["capabilities"]:raise ValueError("Project authorization mismatch")
            return root.resolve(),cfg["project_id"]
    raise ValueError("No repository marker found for this Blender file")
def next_job(root,pid):
    folder=safe(root,".agent-runtime/blender/inbox",True)
    for file in sorted(folder.glob("*.json")):
        if not re.fullmatch(r"[0-9a-f]{32}\.json",file.name):continue
        f=safe(root,file.relative_to(root).as_posix(),True)
        if f.stat().st_size>150000:raise ValueError("Job too large")
        raw=json.loads(f.read_text(encoding="utf-8"))
        if raw.get("project_id")!=pid or raw.get("job_id")!=file.stem:raise ValueError("Foreign preview job rejected")
        result=safe(root,f".agent-runtime/blender/results/{file.stem}.json")
        if not result.exists():return raw,scene(raw["spec"]),result
    raise ValueError("No pending preview")
class RA_OT_apply(bpy.types.Operator):
    bl_idname="repo_agent.apply_preview"
    bl_label="Review and apply next preview"
    bl_options={"REGISTER","UNDO"}
    job_id:bpy.props.StringProperty()
    preview:bpy.props.StringProperty()
    def invoke(self,context,event):
        try:
            root,pid=locate();job,spec,_=next_job(root,pid)
            self.job_id=job["job_id"];self.preview=f'{spec["asset_id"]} — {len(spec["objects"])} objects; creates a new collection, no auto-save'
            return context.window_manager.invoke_props_dialog(self)
        except Exception as e:self.report({"ERROR"},str(e));return {"CANCELLED"}
    def draw(self,context):self.layout.label(text=self.preview)
    def execute(self,context):
        try:
            root,pid=locate();job,spec,result=next_job(root,pid)
            if job["job_id"]!=self.job_id:raise ValueError("Pending job changed; review again")
            result.parent.mkdir(parents=True,exist_ok=True)
            with result.open("x",encoding="utf-8") as f:
                try:
                    meshes=populate(spec,live=True)
                    report={"job_id":self.job_id,"status":"applied_unsaved","objects":describe(meshes)}
                except Exception as e:report={"job_id":self.job_id,"status":"error","error":str(e)};json.dump(report,f);raise
                json.dump(report,f)
            self.report({"INFO"},"Preview created. Review, then save manually.");return {"FINISHED"}
        except Exception as e:self.report({"ERROR"},str(e));return {"CANCELLED"}
class RA_PT_panel(bpy.types.Panel):
    bl_label="Repository Agent";bl_idname="RA_PT_panel";bl_space_type="VIEW_3D";bl_region_type="UI";bl_category="Repo Agent"
    def draw(self,context):
        self.layout.label(text="Only the open saved repository")
        self.layout.operator("repo_agent.apply_preview")
def register():
    for c in (RA_OT_apply,RA_PT_panel):bpy.utils.register_class(c)
def unregister():
    for c in (RA_PT_panel,RA_OT_apply):bpy.utils.unregister_class(c)
