"""Fixed worker invoked with an immutable temporary JSON spec/output directory."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy
from bridge.contract import scene
from bridge.scene_ops import populate,describe
mode,spec_file,out_dir=sys.argv[sys.argv.index("--")+1:]
out=Path(out_dir)
if mode=="create":
    spec=scene(json.loads(Path(spec_file).read_text(encoding="utf-8")))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system="METRIC"
    objects=populate(spec)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    # Apply transform for game export. Export only generated meshes, not camera/light.
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"asset.blend"),compress=False)
    bpy.ops.export_scene.fbx(filepath=str(out/"asset.fbx"),use_selection=True,object_types={"MESH"},axis_forward="-Z",axis_up="Y",add_leaf_bones=False,bake_anim=False)
    bpy.ops.export_scene.gltf(filepath=str(out/"asset.glb"),export_format="GLB",use_selection=True)
    (out/"result.json").write_text(json.dumps({"objects":describe(objects),"units":"meters","exports":["asset.blend","asset.fbx","asset.glb"]},indent=2))
elif mode=="inspect":
    # Input .blend is opened by the parent command with autoexec disabled.
    (out/"result.json").write_text(json.dumps({"objects":describe(bpy.context.scene.objects)},indent=2))
else:raise ValueError("Unknown worker mode")
