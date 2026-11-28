<#
.SYNOPSIS
    Registers a Windows Task Scheduler job to run the publisher at 4 daily peak times (07:30, 13:15, 19:00, 21:30).
#>
param(
    [string[]]$DailyTimes = @("07:30", "13:15", "19:00", "21:30"),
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

$Triggers = @(
    foreach ($time in $DailyTimes) {
        New-ScheduledTaskTrigger -Daily -At $time
    }
)

$Settings = New-ScheduledTaskSettingsSet `
    -StartWhenAvailable `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew `
    -ExecutionTimeLimit (New-TimeSpan -Minutes 15)

$TimesLabel = $DailyTimes -join ", "
Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Triggers `
    -Settings $Settings `
    -Description "Publishes verified Islamic content to Facebook at daily peak times ($TimesLabel)." `
    -Force | Out-Null

Write-Host "[OK] Scheduled task '$TaskName' registered (daily at $TimesLabel, StartWhenAvailable=True)."
Get-ScheduledTask -TaskName $TaskName | Select-Object TaskName, State
