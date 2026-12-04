# Proves the talk's one experiment works on this PC.
#   .\scripts\test-demo.ps1
param()

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"
$fails = 0

function Check($name, $ok, $detail) {
    if ($ok) { Write-Host "  PASS  $name" -ForegroundColor Green }
    else { Write-Host "  FAIL  $name  $detail" -ForegroundColor Red; $script:fails++ }
}

if (-not (Test-Path $py)) {
    Write-Host "Creating .venv ..."
    python -m venv .venv
}
& $py -m pip install --quiet --disable-pip-version-check -r requirements.txt

Write-Host "`n[1/3] assets"
$out = & $py demos/fetch_assets.py
Check "model downloaded (checksum OK) + sample photo in the repo" ($LASTEXITCODE -eq 0 -and (Test-Path demos/sample/me.png)) ($out -join " ")

Write-Host "`n[2/3] follow one person through a crowded room (AI + tracking + rules)"
$out = (& $py demos/track_crowd.py --no-window) -join "`n"
Check "AI finds the face -> rules start tracking" ($out -match "TRACKING\s+3 frames above 0\.90: start tracking") $out
Check "someone in between -> tracker keeps predicting" ($out -match "PREDICTING\s+no face above 0\.90") $out
Check "the face reappears where the tracker predicted" ($out -match "TRACKING\s+face found again where the tracker predicted") $out
Check "lights down -> rules stop after 2 s" ($out -match "LOST\s+confidence too low for 2 s") $out
Check "lights back -> tracking starts again" ($out -match "(?s)LOST.*TRACKING\s+3 frames above 0\.90") $out
Check "results/track-crowd.png + .md + .mp4 written" ((Test-Path results/track-crowd.png) -and (Test-Path results/track-crowd.md) -and (Test-Path results/track-crowd.mp4)) ""

Write-Host "`n[3/3] your own photo (--photo): a mirrored, bigger, off-center copy of the sample photo"
$photo = Join-Path $env:TEMP "nexoma-test-photo.jpg"
& $py -c "import cv2,numpy as np; im=cv2.resize(cv2.flip(cv2.imread('demos/sample/me.png'),1),None,fx=1.2,fy=1.2); h,w=im.shape[:2]; c=np.full((h+300,w+400,3),(90,120,150),np.uint8); c[100:100+h,300:300+w]=im; cv2.imwrite(r'$photo',c)"
$out = (& $py demos/track_crowd.py --no-window --photo $photo) -join "`n"
Check "the AI finds the face in another photo and the same rules run" ($out -match "LOST\s+confidence too low" -and (Test-Path results/track-crowd-nexoma-test-photo.png)) $out
Check "the sample photo's result is not overwritten" ((Get-Item results/track-crowd.png).LastWriteTime -lt (Get-Item results/track-crowd-nexoma-test-photo.png).LastWriteTime) ""
Remove-Item results/track-crowd-nexoma-test-photo.*, $photo -ErrorAction SilentlyContinue

Write-Host ""
if ($fails -eq 0) { Write-Host "ALL CHECKS PASSED" -ForegroundColor Green; exit 0 }
Write-Host "$fails CHECK(S) FAILED" -ForegroundColor Red; exit 1
