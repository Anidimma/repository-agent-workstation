param([switch]$Apply)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (-not $Apply) { Write-Host "Plan: create package-local .venv with Python 3.12 and install bridge/requirements.txt. No global install. Re-run with -Apply after review."; exit 0 }
if (-not (Test-Path ".venv\Scripts\python.exe")) {
  py -3.12 -m venv .venv
  if ($LASTEXITCODE -ne 0) { throw "Install Python 3.12 from python.org or use a compatible interpreter." }
}
& .\.venv\Scripts\python.exe -m pip install -r bridge\requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Bridge dependency installation failed" }
& .\.venv\Scripts\python.exe -c "import mcp,jsonschema; print('Bridge dependencies OK')"
if ($LASTEXITCODE -ne 0) { throw "Validation failed" }
