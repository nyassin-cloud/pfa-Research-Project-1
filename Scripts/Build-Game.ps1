param(
    [string]$Engine = 'D:\UE_5.8',
    [ValidateSet('Editor','Development','Shipping')][string]$Configuration = 'Editor',
    [string]$Output = ''
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$buildLogs = Join-Path $projectRoot 'Saved'
[IO.Directory]::CreateDirectory($buildLogs) | Out-Null
Start-Transcript -LiteralPath (Join-Path $buildLogs 'NativeBuildConsole.txt') -Force | Out-Null
$project = Join-Path $projectRoot 'ArabianRunner.uproject'
$original = [IO.File]::ReadAllText($project)
$descriptor = $original | ConvertFrom-Json
$modules = @(@{Name='ArabianRunner'; Type='Runtime'; LoadingPhase='Default'})
$descriptor | Add-Member -NotePropertyName Modules -NotePropertyValue $modules -Force
[IO.File]::WriteAllText($project, ($descriptor | ConvertTo-Json -Depth 10), [Text.UTF8Encoding]::new($false))
try {
    if ($Configuration -eq 'Editor') {
        $dotnet = Join-Path $Engine 'Engine\Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe'
        $ubt = Join-Path $Engine 'Engine\Binaries\DotNET\UnrealBuildTool\UnrealBuildTool.dll'
        $cache = Join-Path $projectRoot 'Saved\BuildCache'
        & $dotnet $ubt ArabianRunnerEditor Win64 Development "-Project=$project" -WaitMutex -NoHotReloadFromIDE "-UBARootDir=$cache"
    } else {
        if ($Configuration -eq 'Shipping') {
            $report = Join-Path $projectRoot 'Saved\RuntimeConfiguration.json'
            if (-not (Test-Path -LiteralPath $report)) { throw 'Runtime art and MetaHuman assembly must be configured before a Shipping build.' }
            if (-not (Get-Content -Raw -LiteralPath $report | ConvertFrom-Json).character_ready) {
                throw 'The production MetaHuman and retargeted animations are not ready. Shipping build withheld.'
            }
        }
        if (-not $Output) { $Output = Join-Path $projectRoot 'Build\Windows' }
        & (Join-Path $Engine 'Engine\Build\BatchFiles\RunUAT.bat') BuildCookRun "-project=$project" -noP4 -platform=Win64 "-clientconfig=$Configuration" -build -cook -stage -pak -iostore -archive "-archivedirectory=$Output" -utf8output
    }
    if ($LASTEXITCODE -ne 0) { throw "Unreal build failed with exit code $LASTEXITCODE. See build output." }
} catch {
    # Leave the currently working environment project openable after a failed first build.
    if ($original -notmatch '"Modules"') {
        [IO.File]::WriteAllText($project, $original, [Text.UTF8Encoding]::new($false))
    }
    throw
} finally {
    Stop-Transcript | Out-Null
}
