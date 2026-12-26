"""Fixed physics demonstration; no arbitrary XML includes or external assets."""
import csv,json,math,sys
from pathlib import Path
XML='<mujoco model="pendulum"><option timestep="0.005" gravity="0 0 -9.81"/><worldbody><body name="pendulum" pos="0 0 1.2"><joint type="hinge" axis="0 1 0" damping="0.03"/><geom type="capsule" fromto="0 0 0 0 0 -0.8" size="0.04" mass="1"/></body></worldbody></mujoco>'
def main(action,req):
    import mujoco
    if action=="status":return {"version":mujoco.__version__}
    if action!="pendulum":raise ValueError("Invalid action")
    steps=req["steps"];angle=float(req["angle_deg"])
    if type(steps) is not int or not 10<=steps<=2000 or not -90<=angle<=90:raise ValueError("Invalid parameters")
    model=mujoco.MjModel.from_xml_string(XML)
    data=mujoco.MjData(model)
    data.qpos[0]=math.radians(angle)
    mujoco.mj_forward(model,data)
    with open(req["out"],"x",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["time_s","angle_rad","angular_velocity_rad_s"])
        w.writerow([float(data.time),float(data.qpos[0]),float(data.qvel[0])])
        for _ in range(steps):
            mujoco.mj_step(model,data)
            v=[float(data.time),float(data.qpos[0]),float(data.qvel[0])]
            if not all(map(math.isfinite,v)):raise RuntimeError("Simulation nonfinite")
            w.writerow(v)
    return {"steps":steps,"duration_s":float(data.time)}
if __name__=="__main__":
    try:
        action,inp,out=sys.argv[1:]
        result={"ok":True,**main(action,json.loads(Path(inp).read_text(encoding="utf-8")))}
    except Exception as e:result={"ok":False,"error":str(e)[:500]}
    with open(out,"x",encoding="utf-8") as f:json.dump(result,f)
