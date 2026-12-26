# Snapshot only. No changes, no termination. Process working set is RAM, not VRAM.
Get-Process | Where-Object {$_.ProcessName -match '^(blender|unity|python|pythonw|codex|code|comfyui)$'} | Select-Object ProcessName,Id,CPU,@{n='RAM_MB';e={[math]::Round($_.WorkingSet64/1MB,1)}} | Format-Table
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
  & nvidia-smi --query-gpu=name,memory.used,memory.total,utilization.gpu --format=csv
} else { Write-Output "Use Windows Task Manager > Performance > GPU for dedicated memory." }
