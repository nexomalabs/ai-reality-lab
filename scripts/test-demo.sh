#!/usr/bin/env bash
# Proves the talk's one experiment works on this machine. macOS / Linux version of test-demo.ps1.
#   ./scripts/test-demo.sh
"$(dirname "$0")/setup.sh" || exit 1   # .venv + requirements + face model
cd "$(dirname "$0")/.." || exit 1
py=.venv/bin/python
[ -x "$py" ] || py=.venv/Scripts/python.exe   # Git Bash on Windows
fails=0

check() {  # check "name" "detail" <command...>: PASS when the command succeeds
    name=$1; detail=$2; shift 2
    if "$@"; then printf '  \033[32mPASS\033[0m  %s\n' "$name"
    else printf '  \033[31mFAIL\033[0m  %s  %s\n' "$name" "$detail"; fails=$((fails + 1)); fi
}
has() { printf '%s\n' "$out" | grep -qE "$1"; }
relit() { printf '%s\n' "$out" | sed -n '/LOST/,$p' | grep -qE 'TRACKING +3 frames above 0\.90'; }

printf '\n[1/3] assets\n'
out=$("$py" demos/fetch_assets.py); code=$?
check "model downloaded (checksum OK) + sample photo in the repo" "$out" [ "$code" -eq 0 -a -f demos/sample/me.png ]

printf '\n[2/3] follow one person through a crowded room (AI + tracking + rules)\n'
out=$("$py" demos/track_crowd.py --no-window 2>&1)
check "AI finds the face -> rules start tracking" "$out" has 'TRACKING +3 frames above 0\.90: start tracking'
check "someone in between -> tracker keeps predicting" "$out" has 'PREDICTING +no face above 0\.90'
check "the face reappears where the tracker predicted" "$out" has 'TRACKING +face found again where the tracker predicted'
check "lights down -> rules stop after 2 s" "$out" has 'LOST +confidence too low for 2 s'
check "lights back -> tracking starts again" "$out" relit
check "results/track-crowd.png + .md + .mp4 written" "" [ -f results/track-crowd.png -a -f results/track-crowd.md -a -f results/track-crowd.mp4 ]

printf '\n[3/3] your own photo (--photo): a mirrored, bigger, off-center copy of the sample photo\n'
photo="${TMPDIR:-/tmp}/nexoma-test-photo.jpg"
"$py" -c "import sys,cv2,numpy as np; im=cv2.resize(cv2.flip(cv2.imread('demos/sample/me.png'),1),None,fx=1.2,fy=1.2); h,w=im.shape[:2]; c=np.full((h+300,w+400,3),(90,120,150),np.uint8); c[100:100+h,300:300+w]=im; cv2.imwrite(sys.argv[1],c)" "$photo"
out=$("$py" demos/track_crowd.py --no-window --photo "$photo" 2>&1)
own() { has 'LOST +confidence too low' && [ -f results/track-crowd-nexoma-test-photo.png ]; }
check "the AI finds the face in another photo and the same rules run" "$out" own
check "the sample photo's result is not overwritten" "" [ results/track-crowd.png -ot results/track-crowd-nexoma-test-photo.png ]
rm -f results/track-crowd-nexoma-test-photo.* "$photo"

echo
if [ "$fails" -eq 0 ]; then printf '\033[32mALL CHECKS PASSED\033[0m\n'; exit 0; fi
printf '\033[31m%s CHECK(S) FAILED\033[0m\n' "$fails"; exit 1
