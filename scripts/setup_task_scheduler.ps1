<#
.SYNOPSIS
    Registers a Windows Task Scheduler job to run the publisher locally every 1 hour (60 minutes).
#>
param(
    [int]$IntervalMinutes = 60,
    [string]$TaskName = "FacebookQuranHadithPublisher"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$RunnerScript = Join-Path $ProjectRoot "scripts\run_local.ps1"

if (-not (Test-Path $RunnerScript)) {
    throw "Runner script not found: $RunnerScript"
}

$Action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$RunnerScript`"" `
    -WorkingDirectory $ProjectRoot

$Trigger = New-ScheduledTaskTrigger `
    -Once `
    -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval (New-TimeSpan -Minutes $IntervalMinutes)

$Settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 15)

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Publishes a verified Quran verse or Sahih Hadith to Facebook every $IntervalMinutes minute(s)." `
    -Force | Out-Null

Write-Host "[OK] Scheduled task '$TaskName' registered (every $IntervalMinutes minute(s), StartWhenAvailable=True)."
Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State
