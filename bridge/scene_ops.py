"""Runs in Blender only. No eval/exec and no model-supplied Python."""
import bpy, math
from mathutils import Vector
from .contract import scene
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
def populate(spec,live=False):
    spec=scene(spec)
    sc=bpy.context.scene; prefix="RA_"+spec["asset_id"]
    if bpy.data.collections.get(prefix):raise ValueError("Collection already exists")
    col=bpy.data.collections.new(prefix);sc.collection.children.link(col)
    groups={}; objects=[]
    for x in spec["objects"]:
        if x["collection"] not in groups:
            g=bpy.data.collections.new(prefix+"_"+x["collection"]);col.children.link(g);groups[x["collection"]]=g
        commands={"cube":bpy.ops.mesh.primitive_cube_add,"sphere":bpy.ops.mesh.primitive_uv_sphere_add,"cone":bpy.ops.mesh.primitive_cone_add,"cylinder":bpy.ops.mesh.primitive_cylinder_add,"plane":bpy.ops.mesh.primitive_plane_add,"torus":bpy.ops.mesh.primitive_torus_add}
        commands[x["kind"]](location=x["location"])
        o=bpy.context.object;o.name=prefix+"_"+x["name"];o.scale=x["scale"];o.rotation_euler=[math.radians(v) for v in x["rotation"]]
        mat=bpy.data.materials.new(o.name+"_Mat");mat.diffuse_color=(*x["color"],1);mat.use_nodes=True
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=mat.diffuse_color
        o.data.materials.append(mat)
        for old in list(o.users_collection):old.objects.unlink(o)
        groups[x["collection"]].objects.link(o);objects.append(o)
    if not live:
        bpy.ops.object.camera_add(location=spec["camera"]["location"]);sc.camera=bpy.context.object;aim(sc.camera,spec["camera"]["target"])
        bpy.ops.object.light_add(type="AREA",location=(3,-5,8));light=bpy.context.object;light.data.energy=1200;light.data.size=5;aim(light,[0,0,1])
    return objects
def describe(objects):
    return [{"name":o.name,"vertices":len(o.data.vertices),"faces":len(o.data.polygons),"dimensions":[round(x,4) for x in o.dimensions]} for o in objects if o.type=="MESH"]
