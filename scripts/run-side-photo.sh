#!/usr/bin/env bash
# Runs any photo through the experiment and explains the result in plain words (6 state changes = a clean run).
# macOS / Linux version of run-side-photo.ps1.
#   ./scripts/run-side-photo.sh                              # the sample stage photo, demos/sample/me.png: "State changes: 82"
#   ./scripts/run-side-photo.sh --photo ~/Pictures/me.jpg    # your photo; a clear close-up gives 6
#   ./scripts/run-side-photo.sh --no-window                  # just compute and save to results/
#   ./scripts/run-side-photo.sh --speed 0.5                  # slow motion (space = pause, q = quit)
photo=demos/sample/me.png
args=()
while [ $# -gt 0 ]; do
    case "$1" in
        --photo) photo=$2; shift 2 ;;
        --speed) args+=(--speed "$2"); shift 2 ;;
        --no-window) args+=(--no-window); shift ;;
        *) echo "Unknown option: $1 (use --photo <file>, --no-window, --speed <n>)"; exit 1 ;;
    esac
done
[ -f "$photo" ] && photo=$(cd "$(dirname "$photo")" && pwd)/$(basename "$photo")   # relative to where you typed it

"$(dirname "$0")/setup.sh" || exit 1   # first run on a fresh clone: .venv + requirements + face model
cd "$(dirname "$0")/.." || exit 1
py=.venv/bin/python
[ -x "$py" ] || py=.venv/Scripts/python.exe   # Git Bash on Windows
[ -f "$photo" ] || { printf '\033[31mMissing %s : put the photo in demos/assets/ or pass --photo <file>.\033[0m\n' "$photo"; exit 1; }

log=$(mktemp)
"$py" -u demos/track_crowd.py --photo "$photo" "${args[@]}" 2>&1 | tee "$log"
code=${PIPESTATUS[0]}
changes=$(grep -cE '^ +[0-9]+\.[0-9] s ' "$log")
stopped=$(grep -c '^Stopped at' "$log")
rm -f "$log"
[ "$code" -eq 0 ] || exit "$code"
[ "$stopped" -eq 0 ] || exit 0

echo
echo "State changes: $changes   (a clean, front-facing photo gives 6)"
if [ "$changes" -gt 6 ]; then
    printf '\033[33m%s\033[0m\n' "The face score sits near the 0.90 cut-off, so the rules keep switching TRACKING <-> PREDICTING."
    echo "Same rules, harder photo: a threshold tuned on one kind of image can fail on another. Test it on real data."
else
    printf '\033[32m%s\033[0m\n' "Clean story: TRACKING -> PREDICTING -> LOST -> TRACKING."
fi
