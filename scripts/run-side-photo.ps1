# Runs any photo through the experiment and explains the result in plain words (6 state changes = a clean run).
#   .\scripts\run-side-photo.ps1                                # the sample stage photo, demos\sample\me.png: "State changes: 82"
#   .\scripts\run-side-photo.ps1 -Photo C:\path\to\photo.jpg    # your photo; a clear close-up gives 6
#   .\scripts\run-side-photo.ps1 -NoWindow                      # just compute and save to results\
#   .\scripts\run-side-photo.ps1 -Speed 0.5                     # slow motion (space = pause, q = quit)
param([string]$Photo = "demos\sample\me.png", [switch]$NoWindow, [double]$Speed = 1.0)

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"
& "$PSScriptRoot\setup.ps1"   # first run on a fresh clone: .venv + requirements + face model
if ($LASTEXITCODE -ne 0) { exit 1 }
Set-Location $root
if (-not (Test-Path $Photo)) { Write-Host "Missing $Photo : put the photo in demos\assets\ or pass -Photo <file>." -ForegroundColor Red; exit 1 }

$speedText = $Speed.ToString([Globalization.CultureInfo]::InvariantCulture)
$pyArgs = @("demos\track_crowd.py", "--photo", $Photo, "--speed", $speedText)
if ($NoWindow) { $pyArgs += "--no-window" }
# Python's own messages (e.g. "No clear face found") arrive on stderr: show them as text, not as a PowerShell error
$ErrorActionPreference = "Continue"
$out = & $py @pyArgs 2>&1 | ForEach-Object { "$_" }
$code = $LASTEXITCODE
$ErrorActionPreference = "Stop"
$out | ForEach-Object { Write-Host $_ }
if ($code -ne 0) { exit $code }
if ($out -match "^Stopped at") { exit 0 }

$changes = @($out | Select-String "^\s+\d+\.\d s\s").Count
Write-Host ""
Write-Host "State changes: $changes   (a clean, front-facing photo gives 6)"
if ($changes -gt 6) {
    Write-Host "The face score sits near the 0.90 cut-off, so the rules keep switching TRACKING <-> PREDICTING." -ForegroundColor Yellow
    Write-Host "Same rules, harder photo: a threshold tuned on one kind of image can fail on another. Test it on real data."
} else {
    Write-Host "Clean story: TRACKING -> PREDICTING -> LOST -> TRACKING." -ForegroundColor Green
}
