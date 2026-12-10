#!/usr/bin/env bash
# One-time setup, safe to run again: creates .venv, installs requirements.txt, downloads the face model.
# The other scripts run it first, so any of them works on a fresh clone. macOS / Linux version of setup.ps1.
#   ./scripts/setup.sh
cd "$(dirname "$0")/.." || exit 1

fail() { printf '\033[31m%s\033[0m\n' "$1"; exit 1; }
venv_python() { if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo .venv/Scripts/python.exe; fi; }  # Scripts/ = Git Bash on Windows

py=$(venv_python)
if [ ! -x "$py" ]; then
    echo "Creating .venv ..."
    for p in python3.12 python3 python; do
        command -v "$p" >/dev/null 2>&1 && "$p" -m venv .venv && break
    done
    py=$(venv_python)
    [ -x "$py" ] || fail "Couldn't create .venv: install Python 3.12 (macOS: python.org or 'brew install python@3.12', Ubuntu: 'sudo apt install python3.12-venv'), then run this again."
fi

# installed and the pinned versions? (offline-friendly: pip only runs when something is missing or different)
if ! "$py" -c "import importlib.metadata as m, sys; req = [l.split('==') for l in open('requirements.txt') if '==' in l and not l.startswith('#')]; sys.exit(any(m.version(n.strip()) != v.strip() for n, v in req))" 2>/dev/null; then
    echo "Installing requirements.txt (first run, about a minute) ..."
    "$py" -m pip install --quiet --disable-pip-version-check -r requirements.txt || fail "pip install failed: check your internet connection, then run this again."
fi

if ! out=$("$py" demos/fetch_assets.py); then
    echo "$out"
    fail "Couldn't get the face model: check your internet connection, then run this again."
fi
case "$out" in *downloading*) echo "$out" ;; esac
exit 0
