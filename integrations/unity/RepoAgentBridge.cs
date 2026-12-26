// Install only into the trusted Unity project's Assets/Editor folder.
// Fixed operations, no eval, no shell, no arbitrary method names.
using System;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class RepoAgentBridge
{
    [Serializable] private class Config { public string root; public string project_id; public string unity_project; public string[] capabilities; }
    [Serializable] private class Job { public string project_id; public string job_id; public string asset_id; public string source_fbx; public string fbx_sha256; public string unity_project; }
    [Serializable] private class Result { public string job_id; public string status; public string asset_path; public string prefab; public string scene; public string error; }
    private static bool NameOk(string s) => !String.IsNullOrEmpty(s) && Regex.IsMatch(s, "^[a-zA-Z0-9][a-zA-Z0-9_-]{0,47}$");
    private static bool JobOk(string s) => !String.IsNullOrEmpty(s) && Regex.IsMatch(s, "^[0-9a-f]{32}$");
    private static bool Eq(string x, string y) => String.Equals(Path.GetFullPath(x).TrimEnd(Path.DirectorySeparatorChar), Path.GetFullPath(y).TrimEnd(Path.DirectorySeparatorChar), Application.platform == RuntimePlatform.WindowsEditor ? StringComparison.OrdinalIgnoreCase : StringComparison.Ordinal);
    private static string Safe(string root, string relative)
    {
        if(String.IsNullOrEmpty(relative) || relative.Contains("\\") || relative.Contains(":") || relative.StartsWith("/") || relative.Split('/').Any(x => x == ".." || x == "" || x == "."))
            throw new InvalidOperationException("Unsafe relative path");
        string p = root;
        foreach(string part in relative.Split('/')) {
            if(part.EndsWith(".") || part.EndsWith(" ")) throw new InvalidOperationException("Ambiguous path");
            p=Path.Combine(p,part);
            if((File.Exists(p) || Directory.Exists(p)) && (File.GetAttributes(p)&FileAttributes.ReparsePoint)!=0) throw new InvalidOperationException("Reparse point rejected");
        }
        string full=Path.GetFullPath(p);string prefix=Path.GetFullPath(root).TrimEnd(Path.DirectorySeparatorChar)+Path.DirectorySeparatorChar;
        var comparison=Application.platform==RuntimePlatform.WindowsEditor?StringComparison.OrdinalIgnoreCase:StringComparison.Ordinal;
        if(!full.StartsWith(prefix,comparison))throw new InvalidOperationException("Outside project");
        return full;
    }
    private static string Locate(out Config cfg)
    {
        var unityRoot=Path.GetFullPath(Path.Combine(Application.dataPath,".."));
        DirectoryInfo d=new DirectoryInfo(unityRoot);
        for(var check=d;check!=null;check=check.Parent)if((check.Attributes&FileAttributes.ReparsePoint)!=0)throw new InvalidOperationException("Linked Unity root rejected");
        while(d!=null) {
            var mark=Safe(d.FullName,".codex/bridge.local.json");
            if(File.Exists(mark)){
                if(new FileInfo(mark).Length>100000)throw new InvalidOperationException("Config too large");
                cfg=JsonUtility.FromJson<Config>(File.ReadAllText(mark));
                if(cfg==null || !Eq(cfg.root,d.FullName) || cfg.capabilities==null || !cfg.capabilities.Contains("unity"))throw new InvalidOperationException("Repository identity/capability mismatch");
                string expected=cfg.unity_project=="."?d.FullName:Safe(d.FullName,cfg.unity_project);
                if(!Eq(expected,unityRoot))throw new InvalidOperationException("Wrong Unity project");
                return d.FullName;
            }
            d=d.Parent;
        }
        throw new InvalidOperationException("No repository marker");
    }
    private static Job ReadJob(string root,Config cfg,string id)
    {
        if(!JobOk(id))throw new InvalidOperationException("Invalid job id");
        string f=Safe(root,".agent-runtime/unity/inbox/"+id+".json");
        if(new FileInfo(f).Length>100000)throw new InvalidOperationException("Job too large");
        var j=JsonUtility.FromJson<Job>(File.ReadAllText(f));
        if(j==null || j.job_id!=id || j.project_id!=cfg.project_id || !NameOk(j.asset_id) || j.unity_project!=cfg.unity_project)throw new InvalidOperationException("Job identity mismatch");
        if(j.source_fbx!="Assets/Generated/"+j.asset_id+"/"+j.asset_id+".fbx")throw new InvalidOperationException("Unexpected FBX path");
        if(File.Exists(Safe(root,".agent-runtime/unity/results/"+id+".json")))throw new InvalidOperationException("Job already handled");
        return j;
    }
    private static void Process(string root,Config cfg,Job j)
    {
        var resultPath=Safe(root,".agent-runtime/unity/results/"+j.job_id+".json");
        Directory.CreateDirectory(Path.GetDirectoryName(resultPath));
        // Reserve result so the same request cannot run twice. On interruption the status stays executing.
        using(var s=new FileStream(resultPath,FileMode.CreateNew,FileAccess.Write))using(var w=new StreamWriter(s))w.Write(JsonUtility.ToJson(new Result{job_id=j.job_id,status="executing"}));
        var r=new Result{job_id=j.job_id,status="error"};
        Scene newScene=default(Scene);GameObject instance=null;
        try {
            if(EditorApplication.isPlayingOrWillChangePlaymode)throw new InvalidOperationException("Exit Play mode before import");
            var source=Safe(root,j.source_fbx);
            if(!File.Exists(source) || new FileInfo(source).Length>100000000)throw new InvalidOperationException("FBX missing/too large");
            using(var sha=System.Security.Cryptography.SHA256.Create())using(var stream=File.OpenRead(source)){var h=BitConverter.ToString(sha.ComputeHash(stream)).Replace("-","").ToLowerInvariant();if(h!=j.fbx_sha256)throw new InvalidOperationException("FBX hash mismatch");}
            string unityRoot=Path.GetFullPath(Path.Combine(Application.dataPath,".."));
            string assetDir="Assets/AgentGenerated/"+j.asset_id;string absDir=Safe(unityRoot,assetDir);
            if(Directory.Exists(absDir))throw new InvalidOperationException("Asset ID already present; use a new ID");
            Directory.CreateDirectory(absDir);r.asset_path=assetDir+"/"+j.asset_id+".fbx";
            File.Copy(source,Safe(unityRoot,r.asset_path),false);
            AssetDatabase.ImportAsset(r.asset_path,ImportAssetOptions.ForceSynchronousImport);
            var model=AssetDatabase.LoadAssetAtPath<GameObject>(r.asset_path);
            if(model==null)throw new InvalidOperationException("Unity import yielded no model");
            newScene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);
            instance=(GameObject)PrefabUtility.InstantiatePrefab(model,newScene);
            if(instance==null)throw new InvalidOperationException("Could not instantiate imported model");
            instance.name=j.asset_id;
            r.prefab=assetDir+"/"+j.asset_id+".prefab";
            if(PrefabUtility.SaveAsPrefabAsset(instance,r.prefab)==null)throw new InvalidOperationException("Prefab save failed");
            var cam=new GameObject("Preview Camera");SceneManager.MoveGameObjectToScene(cam,newScene);
            cam.AddComponent<Camera>();cam.transform.position=new Vector3(8,6,-10);cam.transform.LookAt(instance.transform.position+Vector3.up);
            var light=new GameObject("Preview Light");SceneManager.MoveGameObjectToScene(light,newScene);light.AddComponent<Light>().type=LightType.Directional;light.transform.rotation=Quaternion.Euler(40,-30,0);
            r.scene=assetDir+"/"+j.asset_id+".unity";if(!EditorSceneManager.SaveScene(newScene,r.scene))throw new InvalidOperationException("Scene save failed");
            AssetDatabase.SaveAssets();r.status="completed";
        } catch(Exception e){r.error=e.Message;throw;}
        finally{
            if(newScene.IsValid()&&newScene.isLoaded)EditorSceneManager.CloseScene(newScene,true);
            File.WriteAllText(resultPath,JsonUtility.ToJson(r,true));
        }
    }
    [MenuItem("Tools/Repo Agent/Import next queued asset")]
    public static void ImportNext()
    {
        try {
            Config cfg;var root=Locate(out cfg);var dir=Safe(root,".agent-runtime/unity/inbox");
            if(!Directory.Exists(dir)){EditorUtility.DisplayDialog("Repo Agent","No jobs queued.","OK");return;}
            var f=Directory.GetFiles(dir,"*.json").OrderBy(x=>x).FirstOrDefault(x=>JobOk(Path.GetFileNameWithoutExtension(x))&&!File.Exists(Safe(root,".agent-runtime/unity/results/"+Path.GetFileNameWithoutExtension(x)+".json")));
            if(f==null){EditorUtility.DisplayDialog("Repo Agent","No pending jobs.","OK");return;}
            var j=ReadJob(root,cfg,Path.GetFileNameWithoutExtension(f));
            if(EditorUtility.DisplayDialog("Approve scoped import","Project: "+cfg.project_id+"\nAsset: "+j.asset_id+"\nCreate new prefab and demo scene?","Import","Cancel")){
                Process(root,cfg,j);EditorUtility.DisplayDialog("Repo Agent","Import complete. Inspect Assets/AgentGenerated.","OK");
            }
        } catch(Exception e){Debug.LogError("Repo Agent: "+e.Message);EditorUtility.DisplayDialog("Repo Agent",e.Message,"OK");}
    }
    public static void RunBatch()
    {
        try {
            var args=Environment.GetCommandLineArgs();int i=Array.IndexOf(args,"-repoAgentJob");
            if(i<0 || i+1>=args.Length)throw new InvalidOperationException("Missing job ID");
            Config cfg;var root=Locate(out cfg);Process(root,cfg,ReadJob(root,cfg,args[i+1]));
        } catch(Exception e){Debug.LogError(e);EditorApplication.Exit(1);}
    }
}
