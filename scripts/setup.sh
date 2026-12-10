#!/usr/bin/env bash
# One-time setup, safe to run again: creates .venv, installs requirements.txt, downloads the face model.
# The other scripts run it first, so any of them works on a fresh clone. macOS / Linux version of setup.ps1.
#   ./scripts/setup.sh
cd "$(dirname "$0")/.." || exit 1

fail() { printf '\033[31m%s\033[0m\n' "$1"; exit 1; }
venv_python() { if [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo .venv/Scripts/python.exe; fi; }  # Scripts/ = Git Bash on Windows
new_enough() { "$1" -c "import sys; sys.exit(sys.version_info < (3, 12))" 2>/dev/null; }  # numpy 2.5 needs Python 3.12+
install_python="Install Python 3.12 (see 'First time?' in README.md), then run this again."

# OpenCV 5.1 ships ready-made for macOS 15 (Sequoia) and newer only: on older macOS pip would try to compile it for hours
if [ "$(uname)" = Darwin ]; then
    macos=$(sw_vers -productVersion)
    [ "${macos%%.*}" -ge 15 ] || fail "This needs macOS 15 (Sequoia) or newer, this Mac has macOS $macos. Update macOS (Apple menu > System Settings > General > Software Update)."
fi

py=$(venv_python)
if [ -x "$py" ] && ! new_enough "$py"; then
    fail ".venv was made with Python $("$py" -c 'import platform; print(platform.python_version())'), it needs 3.12 or newer. Delete it with: rm -rf .venv   then: $install_python"
fi
if [ ! -x "$py" ]; then
    echo "Creating .venv ..."
    for p in python3.12 python3.13 python3.14 python3 python; do
        command -v "$p" >/dev/null 2>&1 && new_enough "$p" && "$p" -m venv .venv && break
    done
    py=$(venv_python)
    [ -x "$py" ] || fail "Couldn't find Python 3.12 or newer (python3 --version says: $(python3 --version 2>&1)). $install_python"
fi

# installed and the pinned versions? (offline-friendly: pip only runs when something is missing or different)
if ! "$py" -c "import importlib.metadata as m, sys; req = [l.split('==') for l in open('requirements.txt') if '==' in l and not l.startswith('#')]; sys.exit(any(m.version(n.strip()) != v.strip() for n, v in req))" 2>/dev/null; then
    echo "Installing requirements.txt (first run, about a minute) ..."
    # ready-made packages only: fail in seconds with a clear error instead of compiling OpenCV
    "$py" -m pip install --quiet --disable-pip-version-check --only-binary=:all: -r requirements.txt || fail "pip install failed: check your internet connection, then run this again."
fi

if ! out=$("$py" demos/fetch_assets.py); then
    echo "$out"
    fail "Couldn't get the face model: check your internet connection, then run this again."
fi
case "$out" in *downloading*) echo "$out" ;; esac
exit 0
