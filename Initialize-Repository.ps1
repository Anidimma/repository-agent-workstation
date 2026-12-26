param(
 [Parameter(Mandatory=$true)][string]$Repository,
 [ValidateSet("software","game","film","animation","architecture","devops","research")][string]$Profile="software",
 [string]$Blender="", [string]$Unity="", [string]$UnityProject="UnityProject",
 [int]$ComfyPort=0, [string[]]$Checkpoint=@(), [string]$Capabilities="",
 [switch]$Creative,[switch]$UpdateCreative,[string]$AppsFile="",
 [switch]$Apply,[switch]$InitGit,[switch]$Repair
)
$ErrorActionPreference="Stop"
$py=Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { throw "Review and run Install-Bridge.ps1 -Apply first." }
$argsList=@((Join-Path $PSScriptRoot "tools\bootstrap.py"),$Repository,"--profile",$Profile,"--bridge-python",$py,"--unity-project",$UnityProject)
if ($Blender) {$argsList+=@("--blender",$Blender)}
if ($Unity) {$argsList+=@("--unity",$Unity)}
if ($ComfyPort) {$argsList+=@("--comfy-port","$ComfyPort")}
foreach ($item in $Checkpoint) {$argsList+=@("--checkpoint",$item)}
if ($Capabilities) {$argsList+=@("--capabilities",$Capabilities)}
if ($Creative) {$argsList+="--creative"}
if ($UpdateCreative) {$argsList+="--update-creative"}
if ($AppsFile) {$argsList+=@("--apps",$AppsFile)}
if ($Apply) {$argsList+="--apply"}
if ($Repair) {
    if ($InitGit) {throw "Repair cannot initialize Git."}
    $argsList+="--repair"
}
if ($InitGit) {$argsList+="--init-git"}
& $py @argsList
if ($LASTEXITCODE -ne 0) {throw "Initializer stopped. Review errors; do not overwrite existing policy."}
