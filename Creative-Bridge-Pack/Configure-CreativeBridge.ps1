param(
 [Parameter(Mandatory=$true)][string]$Repository,
 [Parameter(Mandatory=$true)][string]$Workstation,
 [string]$AppsFile="",
 [switch]$Update,
 [switch]$Apply
)
$ErrorActionPreference = "Stop"
$python = Join-Path $Workstation ".venv\Scripts\python.exe"
if (!(Test-Path -LiteralPath $python -PathType Leaf)) { throw "Install the original Workstation Bridge first." }
if ($Update -and !$AppsFile) { throw "Update requires an explicit -AppsFile." }
if (!$AppsFile) {$AppsFile=Join-Path $PSScriptRoot "apps.example.json"}
$Repository=(Resolve-Path -LiteralPath $Repository).Path
$AppsFile=(Resolve-Path -LiteralPath $AppsFile).Path
$python=(Resolve-Path -LiteralPath $python).Path
$arguments=@("-m","creative_bridge.configure",$Repository,"--apps",$AppsFile,"--bridge-python",$python)
if ($Update) {$arguments+="--update"}
if ($Apply) {$arguments+="--apply"}
Push-Location -LiteralPath $PSScriptRoot
try {
 & $python @arguments
 if ($LASTEXITCODE -ne 0) {throw "Setup stopped. Review diagnostic and any backup before retrying."}
} finally {Pop-Location}
