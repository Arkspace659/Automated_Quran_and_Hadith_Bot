<#
.SYNOPSIS
    Runs the Facebook Quran & Hadith publisher locally with timestamped logging.
#>
param(
    [switch]$DryRun,
    [switch]$Prepare,
    [int]$LeadMinutes = 15,
    [switch]$ForceRebuild,
    [switch]$NoPrepared,
    [ValidateSet("", "quran", "hadith", "dua", "rabbana_dua", "seerah", "calendar", "misconception")]
    [string]$Type = ""
)

$ErrorActionPreference = "Continue"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$LogDir = Join-Path $ProjectRoot "logs"
$LogFile = Join-Path $LogDir "publish.log"
$MaxLogBytes = 5MB

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

# Rotate log file if it exceeds 5 MB
if ((Test-Path $LogFile) -and ((Get-Item $LogFile).Length -gt $MaxLogBytes)) {
    Move-Item -Path $LogFile -Destination "$LogFile.1" -Force
}

function Write-Log {
    param([string]$Message)
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $Line = "[$Timestamp] $Message"
    Add-Content -Path $LogFile -Value $Line -Encoding utf8
    Write-Output $Line
}

if (-not (Test-Path $PythonExe)) {
    Write-Log "[ERROR] Virtual environment Python not found at: $PythonExe"
    exit 1
}

$env:PYTHONIOENCODING = "utf-8"

$PyArgs = @("-m", "src.main")
if ($Prepare) {
    $PyArgs += @("--prepare", "--lead-minutes", "$LeadMinutes")
    if ($ForceRebuild) {
        $PyArgs += "--force-rebuild"
    }
} else {
    if ($DryRun) {
        $PyArgs += "--dry-run"
    }
    if ($NoPrepared) {
        $PyArgs += "--no-prepared"
    }
}
if ($Type -ne "") {
    $PyArgs += @("--type", $Type)
}

$ModeTag = if ($Prepare) { "[PREPARE]" } else { "[PUBLISH]" }
Write-Log "[START]$ModeTag Running: $PythonExe $($PyArgs -join ' ')"

$Output = & $PythonExe @PyArgs 2>&1
$ExitCode = $LASTEXITCODE

foreach ($Line in $Output) {
    Add-Content -Path $LogFile -Value "$Line" -Encoding utf8
    Write-Output "$Line"
}

Write-Log "[END] Finished with exit code $ExitCode"
exit $ExitCode
