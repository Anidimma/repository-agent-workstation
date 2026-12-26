import argparse,sys,shutil
from pathlib import Path
PKG=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PKG))
from bridge.project import Project
p=argparse.ArgumentParser();p.add_argument("repository");p.add_argument("--apply",action="store_true");a=p.parse_args()
r=Project(Path(a.repository).absolute());u=r.unity_dir()
rel=("Assets/Editor/RepoAgentBridge.cs" if u==r.root else r.relative(u)+"/Assets/Editor/RepoAgentBridge.cs")
dest=r.path(rel)
if dest.exists():raise SystemExit("Refusing overwrite of existing Editor bridge")
print("Install reviewed C# source into",dest)
if a.apply:
    dest.parent.mkdir(parents=True,exist_ok=True)
    with (PKG/"integrations/unity/RepoAgentBridge.cs").open("rb") as f,dest.open("xb") as g:shutil.copyfileobj(f,g)
    print("Installed. Open authorized Unity project to compile and inspect Console.")
