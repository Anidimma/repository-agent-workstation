# Read-only inventory. No repository search, installs, login or permission changes.
$names=@("code","codex","git","py","python","node","blender","Unity","godot","docker","terraform","kubectl","gh","az","plantuml")
foreach ($n in $names) {
 $cmd=Get-Command $n -ErrorAction SilentlyContinue | Select-Object -First 1
 if ($cmd) {Write-Output "$n : $($cmd.Source)"} else {Write-Output "$n : not in PATH (may be installed elsewhere)"}
}
$u=Join-Path $env:ProgramFiles "Unity\Hub\Editor"
if(Test-Path $u){Get-ChildItem $u -Directory | ForEach-Object { $e=Join-Path $_.FullName "Editor\Unity.exe"; if(Test-Path $e) {Write-Output "Unity: $e"} }}
$b=Join-Path $env:ProgramFiles "Blender Foundation"
if(Test-Path $b){Get-ChildItem $b -Directory | ForEach-Object { $e=Join-Path $_.FullName "blender.exe"; if(Test-Path $e) {Write-Output "Blender: $e"} }}
if(Get-Command nvidia-smi -ErrorAction SilentlyContinue) { & nvidia-smi --query-gpu=name,memory.total --format=csv }
Write-Output "ComfyUI: locate your existing main.py and Python runtime manually; do not scan unrelated projects."
