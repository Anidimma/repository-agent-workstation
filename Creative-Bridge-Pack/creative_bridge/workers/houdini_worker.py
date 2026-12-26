"""Fixed geometry example using HOM, no arbitrary .hip loading or code."""
import json, sys
from pathlib import Path
def main(action,req):
    import hou
    if action=="status":return {"version":hou.applicationVersionString()}
    if action!="geometry":raise ValueError("Invalid action")
    shape=req["shape"];size=float(req["size"]);out=Path(req["out"])
    if shape not in ("box","sphere") or not 0.1<=size<=10 or out.exists():raise ValueError("Invalid geometry request")
    obj=hou.node("/obj")
    geo=obj.createNode("geo","creative_bridge_geometry",run_init_scripts=False)
    sop=geo.createNode(shape)
    # Build at default dimensions; scale through Transform SOP uniformly.
    transform=geo.createNode("xform")
    transform.setInput(0,sop)
    transform.parm("scale").set(size)
    mesh=transform.geometry()
    mesh.saveToFile(str(out))
    return {"points":len(mesh.points()),"primitives":len(mesh.prims())}
if __name__=="__main__":
    try:
        action,inp,out=sys.argv[1:]
        result={"ok":True,**main(action,json.loads(Path(inp).read_text(encoding="utf-8")))}
    except Exception as e:result={"ok":False,"error":str(e)[:500]}
    with open(out,"x",encoding="utf-8") as f:json.dump(result,f)
