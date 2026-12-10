# One-time setup, safe to run again: creates .venv, installs requirements.txt, downloads the face model.
# The other scripts run it first, so any of them works on a fresh clone.
#   .\scripts\setup.ps1
param()

$ErrorActionPreference = "Continue"   # native tools report through exit codes, checked below
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root
$py = Join-Path $root ".venv\Scripts\python.exe"

function Fail($msg) { Write-Host $msg -ForegroundColor Red; exit 1 }

if (-not (Test-Path $py)) {
    Write-Host "Creating .venv ..."
    if (Get-Command python -ErrorAction SilentlyContinue) { python -m venv .venv }
    elseif (Get-Command py -ErrorAction SilentlyContinue) { py -3 -m venv .venv }
    if (-not (Test-Path $py)) {
        Fail "Couldn't create .venv: install Python 3.12 from python.org (tick 'Add python.exe to PATH'), then run this again."
    }
}
# numpy 2.5 needs Python 3.12+: an older one would fail later in pip with a confusing message
& $py -c "import sys; sys.exit(sys.version_info < (3, 12))"
if ($LASTEXITCODE -ne 0) {
    Fail ".venv was made with Python $(& $py -c 'import platform; print(platform.python_version())'), it needs 3.12 or newer. Install Python 3.12 from python.org (tick 'Add python.exe to PATH'), delete the .venv folder, then run this again."
}

# installed and the pinned versions? (offline-friendly: pip only runs when something is missing or different)
& $py -c "import importlib.metadata as m, sys; req = [l.split('==') for l in open('requirements.txt') if '==' in l and not l.startswith('#')]; sys.exit(any(m.version(n.strip()) != v.strip() for n, v in req))" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing requirements.txt (first run, about a minute) ..."
    & $py -m pip install --quiet --disable-pip-version-check --only-binary=:all: -r requirements.txt
    if ($LASTEXITCODE -ne 0) { Fail "pip install failed: check your internet connection, then run this again." }
}

$out = & $py demos/fetch_assets.py
if ($LASTEXITCODE -ne 0) { $out | ForEach-Object { Write-Host $_ }; Fail "Couldn't get the face model: check your internet connection, then run this again." }
if ($out -match "downloading") { $out | ForEach-Object { Write-Host $_ } }
exit 0
