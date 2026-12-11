#!/usr/bin/env bash
# Proves the REAL3 demo works on this machine. macOS / Linux version of test-agents.ps1.
#   ./scripts/test-agents.sh
# Needs only Git and Python 3.12+ (no packages, no AI, no GitHub account). Takes about a minute.
cd "$(dirname "$0")/.." || exit 1
py=.venv/bin/python
[ -x "$py" ] || py=.venv/Scripts/python.exe   # Git Bash on Windows
[ -x "$py" ] || py=$(command -v python3.12 || command -v python3 || command -v python)
command -v git >/dev/null || { echo "Git is not installed: see 'First time?' in the README."; exit 1; }
exec "$py" demos/agents/check.py
