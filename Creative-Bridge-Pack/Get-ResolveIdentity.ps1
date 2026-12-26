param(
 [Parameter(Mandatory=$true)][string]$Workstation,
 [Parameter(Mandatory=$true)][string]$AppsFile
)
$ErrorActionPreference="Stop"
$py=(Resolve-Path -LiteralPath (Join-Path $Workstation ".venv\Scripts\python.exe")).Path
$apps=(Resolve-Path -LiteralPath $AppsFile).Path
Push-Location -LiteralPath $PSScriptRoot
try { & $py -m creative_bridge.operator resolve-identity --apps $apps; if ($LASTEXITCODE -ne 0) {throw "Resolve identity unavailable; use manual job handoff."} } finally {Pop-Location}
