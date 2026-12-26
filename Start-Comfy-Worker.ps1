param([Parameter(Mandatory=$true)][string]$Repository,
      [Parameter(Mandatory=$true)][string]$ComfyRoot,
      [Parameter(Mandatory=$true)][string]$ComfyPython,
      [string]$ModelPaths,[switch]$LowVram,[switch]$Cpu,[switch]$Apply)
$ErrorActionPreference="Stop"
$p=Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$a=@((Join-Path $PSScriptRoot "tools\start_comfy.py"),$Repository,"--comfy-root",$ComfyRoot,"--python",$ComfyPython)
if ($ModelPaths) {$a+=@("--model-paths",$ModelPaths)}
if ($LowVram) {$a+="--lowvram"}
if ($Cpu) {$a+="--cpu"}
if ($Apply) {$a+="--apply"}
& $p @a
if ($LASTEXITCODE -ne 0) {throw "ComfyUI worker did not start or exited with an error."}
