# Running the experiment: every option, every photo

Run everything from the **project folder** (`ai-reality-lab`), in PowerShell.

## One-time setup

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force   # this window may run .ps1 scripts (Windows blocks them by default)
.\scripts\test-demo.ps1                       # creates .venv, installs requirements, downloads the face model, 9 checks
```

Or step by step:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe demos\fetch_assets.py   # the YuNet face model (232 KB), SHA-256 checked
```

## The options

| Option | What it does |
|---|---|
| *(none)* | plays the experiment in a window **and** saves the results |
| `--no-window` | doesn't play it, just computes and saves (fast, used by the test) |
| `--photo <file>` | any photo with one clear face instead of the sample photo |
| `--speed <x>` | window playback speed: `0.5` = slow motion. Above `1` it's limited by how fast your PC computes the frames. |

In the window: **space** = pause / continue, **q** or **Esc** = quit (quitting early keeps the last full run's `.png` and `.md`).

Every run saves 3 files in `results\`: `.mp4` (the whole run), `.png` (4 snapshots: TRACKING → PREDICTING → LOST → TRACKING) and `.md` (what happened + numbers).

---

## 1. `sample\me.png`: the sample photo ⚠️ (default, ships with the repo)

A real stage photo of me: head down, turned, sharpened with Canva AI. Its license is in [`sample/LICENSE.md`](sample/LICENSE.md) (use it only to run this demo).

```powershell
.\.venv\Scripts\python.exe demos\track_crowd.py                  # play it
.\.venv\Scripts\python.exe demos\track_crowd.py --speed 0.5      # slow motion
.\.venv\Scripts\python.exe demos\track_crowd.py --no-window      # just save
```

Or with the shortcut script, which runs any photo and explains the result in plain words:

```powershell
.\scripts\run-side-photo.ps1                # plays it, then: "State changes: 82 (a clean photo gives 6)"
.\scripts\run-side-photo.ps1 -NoWindow      # just compute and save
.\scripts\run-side-photo.ps1 -Speed 0.5     # slow motion
.\scripts\run-side-photo.ps1 -Photo C:\path\to\my-photo.jpg   # your own photo
```

Saves `results\track-crowd.mp4 | .png | .md` (the `.png` is the image in the main README). The program warns you first:

```
Note: the face is only 47 px wide in this photo, so it gets enlarged 1.9x and blurry.
      Expect scores near the 0.90 cut-off. For a clean run use a close-up, face at least ~100 px wide.
```

**Flickers: 82 state changes.** Clear view only 0.89–0.91, right on the cut-off, so it keeps switching between
TRACKING and PREDICTING. Best score in the dark 0.05. Sharpening didn't help, because the problem is the **pose**
(head down), not the pixels. Even so, while predicting, the tracker stays within 37 px of the face.

---

## Your own photos

Put the photo in `demos\assets\` (that folder is git-ignored: your photos never go to GitHub) and add `--photo`.
Results are saved as `results\track-crowd-<photo name>.*` (also git-ignored) and never overwrite the sample photo's run.

The two photos below are ones I tried while building the talk. They're on my machine, not in the repo.

### 2. `me.jpg`: a clear, front-facing close-up ✅ (the run in the talk)

It sits next to the sample (`sample\me.jpg`) but is git-ignored: only `sample\me.png` ships.

```powershell
.\.venv\Scripts\python.exe demos\track_crowd.py --photo demos\sample\me.jpg
```

Saves `results\track-crowd-me.*`. **Clean run, 6 events:**

```
  0.1 s  TRACKING    3 frames above 0.90: start tracking
  3.5 s  PREDICTING  no face above 0.90: keep following by prediction
  4.8 s  TRACKING    face found again where the tracker predicted (after 33 frames)
  7.8 s  PREDICTING  no face above 0.90: keep following by prediction
  9.8 s  LOST        confidence too low for 2 s: stop, don't guess
 10.7 s  TRACKING    3 frames above 0.90: start tracking
```

Clear view 0.92–0.94 · tracker off by at most 31 px while predicting · best score in the dark 0.67.

### 3. `1722041786701.jfif`: stage photo, small face, looking down ⚠️

```powershell
.\.venv\Scripts\python.exe demos\track_crowd.py --photo demos\assets\1722041786701.jfif
```

Saves `results\track-crowd-1722041786701.*`. Warning: *face only 24 px wide, enlarged 3.7x*.
**Flickers: 71 state changes.** Clear view 0.89–0.91, best score in the dark 0.05: the same story as the sample photo.

---

## Compare the three

| Photo | Face in the photo | Clear-view score | State changes | Best score in the dark | Result |
|---|---|---|---|---|---|
| `sample\me.png` | 47 × 60 px, head down | 0.89–0.91 | 82 | 0.05 | ⚠️ flickers at the cut-off (default, in the repo) |
| `me.jpg` | ~330 px, front | 0.92–0.94 | 6 | 0.67 | ✅ clean story (used in the talk) |
| `1722041786701.jfif` | 24 × 31 px, head down | 0.89–0.91 | 71 | 0.05 | ⚠️ flickers at the cut-off |

The lesson: the **rules** never changed (0.90 cut-off, 3 frames to start, 2 s of prediction). Only the photo did.
A threshold tuned on one kind of image can fail on another, so test it on real data.

## Tips for your own photo

- One face, **looking at the camera**, in even light.
- A close-up: the face at least ~100 px wide. A 400 × 400 profile picture is ideal.
- No face found? You get `No clear face found in …` instead of a crash: try a different photo.

## Other files here

| File | What |
|---|---|
| `track_crowd.py` | the experiment: AI (YuNet) + tracking (Kalman filter) + rules |
| `fetch_assets.py` | downloads the YuNet face model, checks SHA-256 |
| `sample\me.png` + `LICENSE.md` | the sample photo (in the repo, not MIT: demo use only) |
| `assets\` | the model + your own photos (git-ignored) |
| `..\scripts\run-side-photo.ps1` | runs any `-Photo` (default: the sample photo) and explains the result |
