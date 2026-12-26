param([Parameter(Mandatory=$true)][string]$Repository,[switch]$Apply)
$ErrorActionPreference="Stop"
$py=Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$a=@((Join-Path $PSScriptRoot "tools\install_unity.py"),$Repository)
if($Apply){$a+="--apply"}
& $py @a
if($LASTEXITCODE -ne 0){throw "Unity bridge setup stopped."}
