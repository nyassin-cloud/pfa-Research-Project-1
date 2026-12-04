param([string]$EngineRoot='D:\UE_5.8',[string]$ProjectRoot,[switch]$WaitForCompletion)
$ErrorActionPreference='Stop'
if (-not $ProjectRoot) { $ProjectRoot=Split-Path $PSScriptRoot -Parent }
$projectRoot=$ProjectRoot
$runtime=Join-Path $projectRoot 'Saved\BackgroundAudit'
New-Item -ItemType Directory -Force -Path $runtime,(Join-Path $runtime 'Temp'),(Join-Path $runtime 'User'),'E:\ArabianRunner\Unreal\BuildCache\DerivedData' | Out-Null
$env:TEMP=Join-Path $runtime 'Temp'
$env:TMP=$env:TEMP
[Environment]::SetEnvironmentVariable('UE-LocalDataCachePath','E:\ArabianRunner\Unreal\BuildCache\DerivedData','Process')
$editor=Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$arguments=@(
    ('"'+(Join-Path $projectRoot 'ArabianRunner.uproject')+'"'),
    '-run=pythonscript',
    ('-script="'+(Join-Path $projectRoot 'Scripts\audit_assets.py')+'"'),
    '-unattended','-nullrhi','-nosplash','-nosound','-NoLiveCoding',
    '-NoZenAutoLaunch','-NoAssetRegistryCache','-NoTrace','-NoTraceServer','-UTF8Output','-stdout','-FullStdOutLogOutput',
    ('-UserDir="'+(Join-Path $runtime 'User')+'"'),
    ('-abslog="'+(Join-Path $runtime 'Unreal.log')+'"')
)
$process=Start-Process -FilePath $editor -ArgumentList $arguments -WorkingDirectory (Split-Path $editor -Parent) -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput (Join-Path $runtime 'stdout.log') `
    -RedirectStandardError (Join-Path $runtime 'stderr.log')
$process.Id | Set-Content (Join-Path $runtime 'process-id.txt')
Write-Output "Background asset audit started. PID: $($process.Id)"
Write-Output "Report: $(Join-Path $runtime 'asset-audit.json')"
if ($WaitForCompletion) {
    $process.WaitForExit()
    [PSCustomObject]@{ExitCode=$process.ExitCode;ReportExists=(Test-Path (Join-Path $runtime 'asset-audit.json'));Completed=(Get-Date).ToString('o')} | ConvertTo-Json | Set-Content (Join-Path $runtime 'exit-status.json')
    Write-Output "Audit exit code: $($process.ExitCode)"
}
