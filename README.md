# AI Reality Lab: AI or Algorithm?

The code behind the talk **"AI or Algorithm? The Right Tool for the Job"**, the first episode of the AI Reality Lab
series on Nexoma Labs. The talk's idea: the question isn't *can* AI solve this, it's *should* it.
Problems that need **certainty** belong to deterministic algorithms, problems that need **prediction** are where AI
shines, and great products combine both, with engineering to verify. It ends with a word to young researchers:
a prediction is not yet a contribution.

The talk is about 11 minutes, given on stage, with **one live experiment** run on a laptop at the moment it asks
"how do you teach a camera to follow one person through a crowded room?". **This repo is that experiment.**
The other demos (face detection vs light, a calculator vs a local AI, an approval gate) are in the companion talk
[ai-loss-job-lab](https://github.com/nexomalabs/ai-loss-job-lab).

<!-- ▶ Watch the talk: add the YouTube link here once the video is up -->

| Part | The idea |
|---|---|
| The better question | "Which AI should I use for this?" (engineers, managers, PhD students) → *should* AI solve this problem? |
| Certainty | 15 × 23: you'd use a calculator. Algorithms guarantee; AI predicts, with clear rules around it. |
| Prediction | A camera following one person: **live experiment** → the intelligence is the **design**. |
| Create and verify | Why I use Copilot and Claude Code: AI helps me create, engineering helps me verify. |
| The answer | Certainty or prediction? The future belongs to engineers who know where AI creates value. |
| Young researchers | From cleaning data and predicting a trend to real research: five habits. |
| What's next | The series roadmap, subscribe. |

## The experiment: follow one person through a crowded room

```
 a face photo walking through a simulated room, 345 frames at 25 fps
 (default: a real stage photo of me, demos/sample/me.png · or yours: --photo)
        │
        ▼
 AI · RECOGNIZE      YuNet face detector (OpenCV, 232 KB)   → face box + SCORE 0..1
        │
        ▼
 TRACKING · PREDICT  Kalman filter (position + speed)        → where they'll be next
        │
        ▼
 SOFTWARE · DECIDE   plain rules, no AI                       → SEARCHING / TRACKING / PREDICTING / LOST
                     count a face only above 0.90 · start after 3 good frames
                     predict at most 2 s without the AI · ignore faces > 120 px from the prediction
```

What happens in the talk, with a clear, front-facing photo of me (same result every run):

| Time | State | Why |
|---|---|---|
| 0.1 s | TRACKING | 3 frames above 0.90: start tracking |
| 3.5 s | PREDICTING | someone walks in between: no face above 0.90, keep following by prediction |
| 4.8 s | TRACKING | face found again where the tracker predicted (after 33 frames, 1.3 s) |
| 7.8 s | PREDICTING | the lights go down: the score stays under 0.90 |
| 9.8 s | LOST | confidence too low for 2 s: stop, don't guess |
| 10.7 s | TRACKING | lights back: 3 good frames, start again |

**After cloning you get a harder photo.** The sample in this repo is a real stage photo of me: head down, turned,
the face only 47 px wide. The AI's score sits right on the 0.90 cut-off (0.89, 0.91, 0.89…), so the same rules keep
switching between TRACKING and PREDICTING: **82 state changes instead of 6**. Same code, same rules, only the photo
changed. Give it your own clear close-up (below) and you get the clean 6.

![Four moments of the experiment with the sample stage photo: tracking, predicting behind someone, lost in the dark, tracking again](results/track-crowd.png)

*The default run, with the sample stage photo: exactly what you get after cloning the repo.*

## What you need

| Tool | Version tested | Why |
|---|---|---|
| Windows 11 + PowerShell | 5.1 | the `.ps1` commands below |
| or macOS / Linux + bash | bash 3.2+ (the macOS default) | the `.sh` commands in [macOS / Linux](#macos--linux): same scripts, same results |
| Python | 3.12 | the experiment (`opencv-python`, `numpy` pinned in `requirements.txt`) |

No AI service, no API key, no internet after the first download (the 232 KB face model).

## Run it

Run every command from the `ai-reality-lab` folder (the one with this README), in PowerShell
(on macOS / Linux: [the same in bash](#macos--linux)).

```powershell
git clone https://github.com/nexomalabs/ai-reality-lab
cd ai-reality-lab
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force   # lets this window run the .ps1 scripts
.\scripts\test-demo.ps1                              # first time: creates .venv, installs requirements, downloads the model, 9 checks → ALL CHECKS PASSED
.\.venv\Scripts\python.exe demos\track_crowd.py      # plays the experiment in a window and saves the results
```

You can also start with any other command below: the scripts set everything up on the first run, and `track_crowd.py`
downloads the face model itself if it's missing.

### Every command

| Command | What it does |
|---|---|
| `.\.venv\Scripts\python.exe demos\track_crowd.py` | plays the sample photo in a window **and** saves the results |
| `.\.venv\Scripts\python.exe demos\track_crowd.py --speed 0.5` | slow motion (above `1` it's limited by how fast your PC computes the frames) |
| `.\.venv\Scripts\python.exe demos\track_crowd.py --no-window` | doesn't play it, just computes and saves (fast) |
| `.\.venv\Scripts\python.exe demos\track_crowd.py --photo C:\path\to\my-photo.jpg` | your own photo instead of the sample |
| `.\scripts\run-side-photo.ps1` | plays the sample photo, then explains: *State changes: 82 (a clean, front-facing photo gives 6)* |
| `.\scripts\run-side-photo.ps1 -Photo C:\path\to\my-photo.jpg` | the same for your photo (add `-NoWindow` or `-Speed 0.5` if you like) |
| `.\scripts\setup.ps1` | only the setup: `.venv`, `requirements.txt`, the face model (safe to run again) |
| `.\scripts\test-demo.ps1` | the setup, then 9 checks |

In the window: **space** = pause / continue, **q** or **Esc** = quit.

Every full run saves 3 files: `.mp4` (the whole run), `.png` (4 snapshots: TRACKING → PREDICTING → LOST → TRACKING)
and `.md` (what happened + numbers). The sample photo's run is `results\track-crowd.*`.

### macOS / Linux

The same three scripts as `.sh`, in Terminal. They need Python 3.12 (macOS: `brew install python@3.12` or python.org;
Ubuntu: `sudo apt install python3.12-venv`).

```bash
git clone https://github.com/nexomalabs/ai-reality-lab
cd ai-reality-lab
./scripts/test-demo.sh                                  # first time: creates .venv, installs requirements, downloads the model, 9 checks → ALL CHECKS PASSED
.venv/bin/python demos/track_crowd.py                   # plays the experiment in a window and saves the results
./scripts/run-side-photo.sh                             # the sample photo, then: State changes: 82
./scripts/run-side-photo.sh --photo ~/Pictures/me.jpg   # your photo (add --no-window or --speed 0.5 if you like)
```

Any `.\.venv\Scripts\python.exe demos\track_crowd.py ...` command above is `.venv/bin/python demos/track_crowd.py ...` here.

## Try it with your own photo

Any photo with **one clear face** works: a selfie, a team photo crop, a portrait.

```powershell
.\scripts\run-side-photo.ps1 -Photo C:\path\to\my-photo.jpg                   # plays it and counts the state changes
.\.venv\Scripts\python.exe demos\track_crowd.py --photo C:\path\to\my-photo.jpg  # or run it directly
```

```bash
./scripts/run-side-photo.sh --photo ~/Pictures/my-photo.jpg                   # macOS / Linux
```

- The AI finds the face first, then the code cuts the same head-and-shoulders frame and scales the face to 90 px,
  so the room, the timing and the rules stay exactly the same. Only the **scores** change: that's the AI part.
- Your run is saved as `results\track-crowd-my-photo.png | .md | .mp4` (named after your file) and never overwrites the sample photo's result.
  Those files are in `.gitignore`: your face stays on your machine. To keep photos inside the project, put them in
  `demos\assets\` (also git-ignored).
- No face found? You get a clear message instead of a crash. Use a photo looking at the camera, in good light.
- **6 state changes = a clean run.** Far more than 6 means the score sits on the 0.90 cut-off, like the sample photo.
- Use a **close-up**: face at least ~100 px wide. A face of 24 px from a wide shot gets enlarged 3.7x, turns blurry and scores
  around 0.89-0.91, right on the cut-off, so the system flips between tracking and predicting (the script warns you).
  That's a real lesson too: a threshold tuned on one kind of image can fail on another.
- Different faces behave differently in the dark (my clear close-up 0.67, the sample stage photo 0.05, other photos anywhere in between). The rules decide the same way.
- The 4 snapshots are picked by **state**, not by time: the first frame (from 0.8 s) that is TRACKING above 0.90, then
  PREDICTING behind the person, LOST in the dark, TRACKING again. Any photo gives the same 4-step picture.

## Good to know

- The detector looks at a **half-size** frame (640×360): 4× less work, so the window plays close to real time
  (about 17 s for 13.8 s of video). The story is identical at full size.
- With a clear photo, in the dark the AI still reports a face at about 0.4–0.7. It's the **rule** (0.90 for 2 s), not the model, that stops the tracking.
- The Kalman filter only knows position and speed. It never saw a face: that's why it needs the AI, and the AI needs it.
- `running scripts is disabled on this system`? That's Windows' default for `.ps1` files: run the `Set-ExecutionPolicy -Scope Process ...`
  line from "Run it" first. It only changes that one PowerShell window.
- `Missing Python package: cv2`? You ran it with a Python that doesn't have the requirements: run `.\scripts\setup.ps1` once,
  then use `.\.venv\Scripts\python.exe`.
- Pressing **q** before the end keeps the last full run's `.png` and `.md` (only a full run saves them).
- Model: YuNet, OpenCV Zoo, MIT license.

## What's in the repo

| File | What |
|---|---|
| `demos/track_crowd.py` | the experiment: AI (YuNet) + tracking (Kalman filter) + rules |
| `demos/fetch_assets.py` | downloads the YuNet face model, checks SHA-256 (`track_crowd.py` calls it when the model is missing) |
| `demos/sample/me.png` + `LICENSE.md` | the sample photo (not MIT: demo use only) |
| `demos/assets/` | created on the first run: the face model + any photos you add (git-ignored) |
| `scripts/setup.ps1` | `.venv` + `requirements.txt` + the face model; the other scripts run it first |
| `scripts/test-demo.ps1` | the setup, then 9 checks |
| `scripts/run-side-photo.ps1` | runs any `-Photo` (default: the sample) and explains the result |
| `results/track-crowd.png` + `.md` | the sample photo's run (the image above) |

## License

- **Code:** [MIT](LICENSE) © 2026 Nexoma Labs LLC.
- **Sample photo** `demos/sample/me.png`: a stage photo of me, **not MIT**. You may use it only to run and demonstrate this code:
  see [`demos/sample/LICENSE.md`](demos/sample/LICENSE.md). Want your own face in it? Use `--photo`.
- **YuNet model:** not in this repo; `demos/fetch_assets.py` downloads it (MIT, OpenCV Zoo).
