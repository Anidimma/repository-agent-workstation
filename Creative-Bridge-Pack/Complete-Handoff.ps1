param(
 [Parameter(Mandatory=$true)][string]$Repository,
 [Parameter(Mandatory=$true)][string]$Workstation,
 [Parameter(Mandatory=$true)][string]$Application,
 [Parameter(Mandatory=$true)][string]$JobId,
 [Parameter(Mandatory=$true)][string]$Notes
)
$ErrorActionPreference="Stop"
$py=(Resolve-Path -LiteralPath (Join-Path $Workstation ".venv\Scripts\python.exe")).Path
$repo=(Resolve-Path -LiteralPath $Repository).Path
Push-Location -LiteralPath $PSScriptRoot
try { & $py -m creative_bridge.operator complete $repo $Application $JobId --notes $Notes; if ($LASTEXITCODE -ne 0) {throw "Handoff not completed."} } finally {Pop-Location}
