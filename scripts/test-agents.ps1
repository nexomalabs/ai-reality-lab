# Proves the REAL3 demo works on this PC: two agents in one folder, worktrees + the hook, a stack of 3 PRs.
#   .\scripts\test-agents.ps1
# Needs only Git and Python 3.12+ (no packages, no AI, no GitHub account). Takes about a minute.
param()

$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = "python" }   # no .venv yet: the demo uses the standard library only
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Write-Host "Git is not installed: see 'First time?' in the README." -ForegroundColor Red; exit 1 }

& $py demos/agents/check.py
exit $LASTEXITCODE
