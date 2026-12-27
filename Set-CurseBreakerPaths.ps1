# Dot-source this file to set variables in the current terminal only.
$workstation = $PSScriptRoot
$repo = [IO.Path]::GetFullPath((Join-Path $workstation '..\..\Built\Games\CurseBreaker'))
$pack = Join-Path $workstation 'Creative-Bridge-Pack'
$bridgePython = Join-Path $workstation '.venv\Scripts\python.exe'
$blender = Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.3\blender.exe'
$unity = Join-Path $env:ProgramFiles 'Unity\Hub\Editor\6000.7.1f1\Editor\Unity.exe'
$resolve = Join-Path $env:ProgramFiles 'Blackmagic Design\DaVinci Resolve\Resolve.exe'
$comfyDesktop = Join-Path $env:LOCALAPPDATA 'Programs\Comfy Desktop\Comfy Desktop.exe'
$comfyRoot = Join-Path $env:LOCALAPPDATA 'Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI'
$comfyPython = Join-Path $comfyRoot '.venv\Scripts\python.exe'
$resolveStatus = Join-Path $env:APPDATA 'Blackmagic Design\DaVinci Resolve\Support\Fusion\Scripts\Utility\CurseBreaker_Status.lua'
$resolveServer = Join-Path $workstation 'davinci-resolve-lua-mcp\server\status\index.js'
$node = Join-Path $env:ProgramFiles 'nodejs\node.exe'
$comfyWorker = @{ Repository=$repo; ComfyRoot=$comfyRoot; ComfyPython=$comfyPython }
$creativePaths = [ordered]@{
    Project=$repo; Workstation=$workstation; CreativeBridge=$pack; BridgePython=$bridgePython
    Blender=$blender; Unity=$unity; Resolve=$resolve; ResolveScript=$resolveStatus
    Node=$node; ResolveServer=$resolveServer; ComfyDesktop=$comfyDesktop
    ComfyBackend=(Join-Path $comfyRoot 'main.py'); ComfyPython=$comfyPython
}
foreach ($entry in $creativePaths.GetEnumerator()) {
    [pscustomobject]@{Tool=$entry.Key; Found=(Test-Path -LiteralPath $entry.Value); Path=$entry.Value}
}
# Avoid changing the default Python or Node for other tools.
foreach ($app in $blender,$unity,$resolve,$comfyDesktop) {
    $bin = Split-Path -Parent $app
    if ((Test-Path -LiteralPath $app -PathType Leaf) -and ($env:Path -split ';' -notcontains $bin)) {
        $env:Path += ";$bin"
    }
}
