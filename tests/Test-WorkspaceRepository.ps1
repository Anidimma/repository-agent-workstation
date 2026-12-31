$ErrorActionPreference='Stop'
$scriptPath=Join-Path (Split-Path $PSScriptRoot -Parent) 'New-WorkspaceRepository.ps1'
$name='Preview'+[guid]::NewGuid().ToString('N')
foreach ($profile in 'software','game','animation','architecture','devops','film','research') {
    $message=& $scriptPath -Name $name -Profile $profile
    if ($message -notlike "*$profile*" -or (Test-Path -LiteralPath $name)) {throw 'Preview regression'}
}
foreach ($invalid in 'Engineering','..','CON','bad/path') {
    $rejected=$false
    try {& $scriptPath -Name $invalid} catch {$rejected=$true}
    if (!$rejected) {throw 'Expected target rejection'}
}
Write-Output 'Seven previews and four target rejection tests passed.'
