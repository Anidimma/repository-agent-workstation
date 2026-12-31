[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')][string]$Name,
    [ValidateSet('software','game','film','animation','architecture','devops','research')][string]$Profile='software',
    [switch]$Apply
)
$ErrorActionPreference='Stop'
# Only create a new direct child of this workstation. Existing projects use Initialize-Repository.
$root=Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
if ((Get-Location).Path -ne $root -or !(Test-Path -LiteralPath (Join-Path $root 'Repository-Session.ps1'))) {throw 'Run from the Studio-Workstation root.'}
if ($Name -match '^(CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])$') {throw 'Reserved device name.'}
if ($env:GIT_DIR -or $env:GIT_WORK_TREE -or $env:GIT_COMMON_DIR) {throw 'Remove Git location overrides first.'}
$target=Join-Path $root $Name
if (Test-Path -LiteralPath $target) {throw 'Existing target. Review it separately.'}
if (!(Test-Path -LiteralPath (Join-Path $PSScriptRoot '.venv\Scripts\python.exe'))) {throw 'Missing repository bridge Python.'}
if (!$Apply) {Write-Output "Preview only. Create Git root $target and apply profile $Profile.";return}
New-Item -ItemType Directory -Path $target | Out-Null
git init -- $target
if ($LASTEXITCODE) {throw 'Git initialization failed. Inspect the new directory.'}
$actual=git -C $target rev-parse --show-toplevel
if ($LASTEXITCODE -or [IO.Path]::GetFullPath($actual) -ne $target) {throw 'Git root mismatch.'}
& "$PSScriptRoot\Initialize-Repository.ps1" -Repository $target -Profile $Profile
& "$PSScriptRoot\Initialize-Repository.ps1" -Repository $target -Profile $Profile -Apply
