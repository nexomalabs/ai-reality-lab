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

▶ **Watch the talk:** [AI or Algorithm? The Right Tool for the Job](https://www.youtube.com/watch?v=9NvwrsEUh7Q) (12 min, Nexoma Labs on YouTube)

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
| or macOS 15 (Sequoia)+ / Linux + bash | bash 3.2+ (the macOS default) | the `.sh` commands in [macOS / Linux](#macos--linux): same scripts, same results |
| Git | any | to download (clone) this repo |
| Python | 3.12 (3.13+ also works, **3.11 and older don't**) | the experiment (`opencv-python`, `numpy` pinned in `requirements.txt`) |

No AI service, no API key, no internet after the first download (the 232 KB face model).

### First time? Install these first

Never used Git or Python? Do the steps for your computer once. Each one ends with a check: if it prints what's shown, you're ready.

**Windows 11**

1. Open **PowerShell**: Start menu, type `PowerShell`, Enter.
2. **Git**: download it from [git-scm.com/download/win](https://git-scm.com/download/win) and install with the default options.
   Close and reopen PowerShell, then check: `git --version` → `git version 2.x`
3. **Python 3.12**: download "Windows installer (64-bit)" for 3.12 from [python.org/downloads/windows](https://www.python.org/downloads/windows/).
   On the installer's first screen, **tick "Add python.exe to PATH"**, then Install Now.
   Close and reopen PowerShell, then check: `python --version` → `Python 3.12.x`

**macOS**: needs **macOS 15 (Sequoia) or newer** (Apple menu → About This Mac). The OpenCV version used here doesn't install on older macOS.

1. Open **Terminal**: press Cmd + Space, type `Terminal`, Enter.
2. **Git**: type `git --version`. If macOS offers to install the "command line developer tools", click **Install**, wait, then run it again → `git version 2.x`
3. **Python 3.12**: download "macOS 64-bit universal2 installer" for 3.12 from [python.org/downloads/macos](https://www.python.org/downloads/macos/) and open it.
   When it finishes, open Finder → Applications → Python 3.12 → double-click **Install Certificates.command** (it lets Python download the face model).
   Check: `python3.12 --version` → `Python 3.12.x`
   (With Homebrew instead: `brew install python@3.12`.)

**Linux** (Ubuntu 24.04 / Debian 13): `sudo apt install git python3.12-venv`, then `python3.12 --version` → `Python 3.12.x`

Then go to [Run it](#run-it) (Windows) or [macOS / Linux](#macos--linux).

## Run it

**Choose your platform:** [Windows 11 (PowerShell)](#windows-11) · [macOS / Linux (Terminal)](#macos--linux)

New to Git or Python? First follow [First time? Install these first](#first-time-install-these-first) for your
computer. Then run the commands below from the `ai-reality-lab` folder (the one with this README).

### Windows 11

```powershell
git clone https://github.com/nexomalabs/ai-reality-lab
cd ai-reality-lab
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force   # lets this window run the .ps1 scripts
.\scripts\test-demo.ps1                              # first time: creates .venv, installs requirements, downloads the model, 9 checks → ALL CHECKS PASSED
.\.venv\Scripts\python.exe demos\track_crowd.py      # plays the experiment in a window and saves the results
```

You can also start with any other command below: the scripts set everything up on the first run, and `track_crowd.py`
downloads the face model itself if it's missing.

#### Windows commands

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

Use Terminal and the `.sh` scripts. You need Git and Python 3.12 or newer; see
[First time?](#first-time-install-these-first) if you haven't installed them yet.

```bash
git clone https://github.com/nexomalabs/ai-reality-lab
cd ai-reality-lab
./scripts/test-demo.sh                                  # first time: creates .venv, installs requirements, downloads the model, 9 checks → ALL CHECKS PASSED
.venv/bin/python demos/track_crowd.py                   # plays the experiment in a window and saves the results
./scripts/run-side-photo.sh                             # the sample photo, then: State changes: 82
./scripts/run-side-photo.sh --photo ~/Pictures/me.jpg   # your photo (add --no-window or --speed 0.5 if you like)
```

#### macOS / Linux commands

The equivalent of the Windows `.\.venv\Scripts\python.exe demos\track_crowd.py ...` command is
`.venv/bin/python demos/track_crowd.py ...`.

## Try it with your own photo

Any photo with **one clear face** works: a selfie, a team photo crop, a portrait.

1. **Pick a photo**: one face, looking at the camera, in good light, a close-up (`.jpg`, `.png`, `.webp` or `.bmp`).
   iPhone photos are often `.HEIC`: convert it first. On a Mac: open it in Preview → File → Export → Format **JPEG**.
   On Windows: open it in Photos → ⋯ → Save as → **.jpg**.
2. **Open the `ai-reality-lab` folder** in PowerShell (Windows) or Terminal (macOS / Linux), the same as in [Run it](#run-it).
3. **Type the command without the photo path**, then add the photo's path:

   | | Type this, then a space | Then add the photo's path |
   |---|---|---|
   | Windows | `.\scripts\run-side-photo.ps1 -Photo` | in File Explorer, right-click the photo → **Copy as path** → paste it |
   | macOS / Linux | `./scripts/run-side-photo.sh --photo` | drag the photo from Finder into the Terminal window |

   It looks like this:

   ```powershell
   .\scripts\run-side-photo.ps1 -Photo "C:\Users\you\Pictures\my-photo.jpg"
   ```

   ```bash
   ./scripts/run-side-photo.sh --photo /Users/you/Pictures/my-photo.jpg
   ```
4. **Press Enter and watch.** A window plays the run (space = pause, q = quit). The terminal prints each decision, then:
   `State changes: 6` = a clean run · far more than 6 = the face score sits on the 0.90 cut-off (read why below).
5. **See the results** in the `results` folder, named after your photo: `track-crowd-my-photo.png` (4 snapshots),
   `.md` (what happened + numbers) and `.mp4` (the whole run).

No window wanted? Add `-NoWindow` (Windows) or `--no-window` (macOS / Linux). Slow motion: `-Speed 0.5` / `--speed 0.5`.
The same run without the explanation at the end: `.\.venv\Scripts\python.exe demos\track_crowd.py --photo <path>`
(macOS / Linux: `.venv/bin/python demos/track_crowd.py --photo <path>`).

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
  then use `.\.venv\Scripts\python.exe` (macOS / Linux: `./scripts/setup.sh`, then `.venv/bin/python`).
- `python` or `python3.12`: **command not found** (or the Microsoft Store opens)? Python isn't installed yet, or PowerShell / Terminal
  was open during the install: do [First time?](#first-time-install-these-first) step 3, then open a new window.
- `.venv was made with Python 3.x, it needs 3.12 or newer`? Install Python 3.12, delete the `.venv` folder
  (macOS / Linux: `rm -rf .venv`), run the script again.
- macOS, `CERTIFICATE_VERIFY_FAILED` while downloading the face model? If you installed Python from python.org,
  open Finder → Applications → Python 3.12 → double-click **Install Certificates.command**, then run again.
  If you installed Python with Homebrew, run
  `export SSL_CERT_FILE="$(brew --prefix)/etc/ca-certificates/cert.pem"` in Terminal, then run the setup or test command again.
- macOS / Linux, `permission denied: ./scripts/...`? Run it through bash instead: `bash scripts/test-demo.sh`.
- Linux, `ImportError: libGL.so.1`? `sudo apt install libgl1` (minimal installs and WSL don't have it).
- Pressing **q** before the end keeps the last full run's `.png` and `.md` (only a full run saves them).
- Model: YuNet, OpenCV Zoo, MIT license.

## What's in the repo

| File | What |
|---|---|
| `demos/track_crowd.py` | the experiment: AI (YuNet) + tracking (Kalman filter) + rules |
| `demos/fetch_assets.py` | downloads the YuNet face model, checks SHA-256 (`track_crowd.py` calls it when the model is missing) |
| `demos/sample/me.png` + `LICENSE.md` | the sample photo (not MIT: demo use only) |
| `demos/assets/` | created on the first run: the face model + any photos you add (git-ignored) |
| `scripts/setup.ps1` · `setup.sh` | `.venv` + `requirements.txt` + the face model; the other scripts run it first |
| `scripts/test-demo.ps1` · `test-demo.sh` | the setup, then 9 checks |
| `scripts/run-side-photo.ps1` · `run-side-photo.sh` | runs any photo (default: the sample) and explains the result |
| `results/track-crowd.png` + `.md` | the sample photo's run (the image above) |

## License

- **Code:** [MIT](LICENSE) © 2026 Nexoma Labs LLC.
- **Sample photo** `demos/sample/me.png`: a stage photo of me, **not MIT**. You may use it only to run and demonstrate this code:
  see [`demos/sample/LICENSE.md`](demos/sample/LICENSE.md). Want your own face in it? Use `--photo`.
- **YuNet model:** not in this repo; `demos/fetch_assets.py` downloads it (MIT, OpenCV Zoo).
