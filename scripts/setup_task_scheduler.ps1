<#
.SYNOPSIS
    Registers two coordinated Windows Task Scheduler jobs:
      1. FacebookQuranHadithPrepare  — pre-renders HyperFrames Reels & Stories LeadMinutes before posting.
      2. FacebookQuranHadithPublisher — uploads pre-rendered media right on schedule at daily peak times.
#>
param(
    [string[]]$DailyTimes = @("08:00", "13:30", "20:15"),
    [int]$LeadMinutes = 15,
    [string]$TaskName = "FacebookQuranHadithPublisher",
    [string]$PrepareTaskName = "FacebookQuranHadithPrepare"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$RunnerScript = Join-Path $ProjectRoot "scripts\run_local.ps1"

if (-not (Test-Path $RunnerScript)) {
    throw "Runner script not found: $RunnerScript"
}

$PrepareTimes = @(
    foreach ($time in $DailyTimes) {
        $parsed = [DateTime]::ParseExact($time, "HH:mm", [System.Globalization.CultureInfo]::InvariantCulture)
        $parsed.AddMinutes(-$LeadMinutes).ToString("HH:mm")
    }
)

# 1. Pre-render / Prepare task (runs LeadMinutes before each scheduled posting time)
$PrepareAction = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$RunnerScript`" -Prepare -LeadMinutes $LeadMinutes" `
    -WorkingDirectory $ProjectRoot

$PrepareTriggers = @(
    foreach ($pt in $PrepareTimes) {
        New-ScheduledTaskTrigger -Daily -At $pt
    }
)

$PrepareSettings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 25)

$PrepareTimesLabel = $PrepareTimes -join ", "
Register-ScheduledTask `
    -TaskName $PrepareTaskName `
    -Action $PrepareAction `
    -Trigger $PrepareTriggers `
    -Settings $PrepareSettings `
    -Description "Pre-renders HyperFrames Reels and Stories $LeadMinutes minutes ahead of scheduled posting ($PrepareTimesLabel)." `
    -Force | Out-Null

# 2. On-time Publish task (uploads pre-rendered Reel/Post right at scheduled peak times)
$PublishAction = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$RunnerScript`"" `
    -WorkingDirectory $ProjectRoot

$PublishTriggers = @(
    foreach ($time in $DailyTimes) {
        New-ScheduledTaskTrigger -Daily -At $time
    }
)

$PublishSettings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 20)

$TimesLabel = $DailyTimes -join ", "
Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $PublishAction `
    -Trigger $PublishTriggers `
    -Settings $PublishSettings `
    -Description "Publishes pre-rendered verified Islamic content & HyperFrames Reels to Facebook on schedule ($TimesLabel)." `
    -Force | Out-Null

Write-Host "[OK] Prepare task '$PrepareTaskName' registered (daily at $PrepareTimesLabel, LeadMinutes=$LeadMinutes)."
Write-Host "[OK] Publish task '$TaskName' registered (daily at $TimesLabel, StartWhenAvailable=True)."
Get-ScheduledTask -TaskName $PrepareTaskName, $TaskName | Select-Object TaskName, State
