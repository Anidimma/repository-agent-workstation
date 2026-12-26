param(
 [Parameter(Mandatory=$true)][string]$Repository,
 [Parameter(Mandatory=$true)][string]$Workstation,
 [switch]$CheckApps,
 [switch]$Schema
)
$ErrorActionPreference="Stop"
$py=(Resolve-Path -LiteralPath (Join-Path $Workstation ".venv\Scripts\python.exe")).Path
$repo=(Resolve-Path -LiteralPath $Repository).Path
$arguments=@("-m","creative_bridge.probe",$repo)
if ($CheckApps) {$arguments+="--check-apps"}
if ($Schema) {$arguments+="--schema"}
Push-Location -LiteralPath $PSScriptRoot
try { & $py @arguments; if ($LASTEXITCODE -ne 0) {throw "Probe failed."} } finally {Pop-Location}
