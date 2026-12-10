"""Follow one person through a crowded room: AI + motion tracking + software rules.

    python demos/track_crowd.py               # plays in a window (space = pause, q = quit) and saves results/
    python demos/track_crowd.py --no-window   # just compute and save (used by the test)
    python demos/track_crowd.py --photo my-photo.jpg   # your own photo instead of the sample (one clear face)

The person is the sample photo, demos/sample/me.png (or yours), walking across a simulated room.
The sample is a real stage photo (head down, small face), so it flickers near the 0.90 cut-off; a clear close-up runs clean.
Three parts, exactly like a real camera system:
  AI        YuNet face detector: finds the face and gives a SCORE, never a yes/no.
  TRACKING  a Kalman filter: from the person's speed, predicts where they will appear next.
  SOFTWARE  plain rules an engineer wrote: when to start, when to keep predicting, when to stop.
"""
import argparse
import re
import sys
import time
from pathlib import Path

try:
    import cv2
    import numpy as np
except ImportError as e:  # run with a Python that doesn't have the requirements yet
    sys.exit(f"Missing Python package: {e.name}. From the ai-reality-lab folder, run once:\n"
             "    .\\scripts\\setup.ps1     (Windows)    or    ./scripts/setup.sh     (macOS / Linux)\n"
             "then:\n"
             "    .\\.venv\\Scripts\\python.exe demos\\track_crowd.py    or    .venv/bin/python demos/track_crowd.py")

import fetch_assets  # same folder

HERE = Path(__file__).resolve().parent
MODEL = HERE / "assets" / "face_detection_yunet_2023mar.onnx"
PHOTO = HERE / "sample" / "me.png"   # ships with the repo: see demos/sample/LICENSE.md
RESULTS = HERE.parent / "results"

W, H, FPS, FRAMES = 1280, 720, 25, 345
CUTOFF = 0.90          # rule: a detection counts only above this score (YuNet's default)
START_FRAMES = 3       # rule: start tracking after 3 good frames in a row
MAX_PREDICT = 50       # rule: predict without the AI for at most 2 seconds, then stop
GATE = 120             # rule: a detection far from the prediction is someone else

cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)

# colors (BGR), matching the slides: cyan = AI, white = tracking, green/amber/red = the software's state
CYAN, WHITE, GREEN, AMBER, RED, GREY = (217, 184, 20), (240, 240, 240), (90, 200, 60), (40, 170, 255), (61, 77, 255), (150, 150, 150)
# the 4 snapshots for the slide: (name, from frame, to frame, state it must show). 25 frames = 1 s.
KEYFRAMES = [("1 Clear view: TRACKING", 20, 60, "TRACKING"), ("2 Someone in between: PREDICTING", 105, 140, "PREDICTING"),
             ("3 Lights down: LOST", 250, 280, "LOST"), ("4 Lights back: TRACKING", 315, 345, "TRACKING")]
STATE_COLOR = {"SEARCHING": GREY, "TRACKING": GREEN, "PREDICTING": AMBER, "LOST": RED}


# ---------------------------------------------------------------- the scene (no AI here, just drawing)

SPRITE_W, SPRITE_H, FACE_W = 220, 250, 90   # every photo is scaled so the face is 90 px wide


def person_sprite(photo):
    """Head and shoulders cut from ANY photo with one clear face, with soft edges.
    The AI finds the face first, so you can swap the photo without touching the code."""
    img = cv2.imread(str(photo))
    if img is None:
        if photo.suffix.lower() in (".heic", ".heif"):  # iPhone photos: OpenCV can't open them
            sys.exit(f"Can't read {photo.name}: HEIC photos aren't supported. Save it as .jpg first "
                     "(Mac: Preview > File > Export > JPEG · Windows: Photos > Save as > .jpg), then run again with the .jpg.")
        sys.exit(f"Can't read {photo}" + ("  (it ships with the repo: git checkout demos/sample/me.png)" if photo == PHOTO else ""))
    if max(img.shape[:2]) > 1280:                    # big phone photos: shrink first, the face is still large enough
        f = 1280 / max(img.shape[:2])
        img = cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    det = cv2.FaceDetectorYN.create(str(MODEL), "", (img.shape[1], img.shape[0]), 0.5, 0.3, 5000)
    _, faces = det.detect(img)
    if faces is None:
        sys.exit(f"No clear face found in {photo}. Use a photo with one face, looking at the camera, in good light.")
    x, y, w, h = faces[faces[:, -1].argmax()][:4]
    if w < 60:  # enlarging a tiny face blurs it: its score sinks toward the 0.90 cut-off
        print(f"Note: the face is only {w:.0f} px wide in this photo, so it gets enlarged {FACE_W / w:.1f}x and blurry.\n"
              f"      Expect scores near the 0.90 cut-off. For a clean run use a close-up, face at least ~100 px wide.\n")
    s = FACE_W / w                                  # same head-and-shoulders frame around the face for every photo
    cw, ch = SPRITE_W / s, SPRITE_H / s
    x0, y0 = int(round(x + w / 2 - cw / 2)), int(round(y - 0.47 * h))
    pad = int(max(cw, ch))                           # the frame may go past the photo's edge: extend the edge pixels
    big = cv2.copyMakeBorder(img, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    crop = big[y0 + pad:y0 + pad + int(round(ch)), x0 + pad:x0 + pad + int(round(cw))]
    crop = cv2.resize(crop, (SPRITE_W, SPRITE_H), interpolation=cv2.INTER_AREA)
    mask = np.zeros(crop.shape[:2], np.float32)
    cv2.ellipse(mask, (110, 125), (100, 122), 0, 0, 360, 1.0, -1)
    mask = cv2.GaussianBlur(mask, (31, 31), 0)[..., None]
    return crop, mask


def person_position(f):
    """Ground truth: where the sprite's top-left corner is at frame f (walking left to right)."""
    return int(40 + 2.9 * f), int(210 + 8 * np.sin(f / 9))


def silhouette(img, cx, top, scale, color):
    """A person seen from behind: head + shoulders + body."""
    r = int(46 * scale)
    cv2.circle(img, (cx, top + r), r, color, -1, cv2.LINE_AA)
    body_top = top + 2 * r - int(6 * scale)
    cv2.ellipse(img, (cx, body_top + int(40 * scale)), (int(120 * scale), int(48 * scale)), 0, 180, 360, color, -1, cv2.LINE_AA)
    cv2.rectangle(img, (cx - int(120 * scale), body_top + int(40 * scale)), (cx + int(120 * scale), H), color, -1)


def light_level(f):
    """The room's light: full, then the lights go down (5%), then back on."""
    keys = [(0, 1.0), (180, 1.0), (195, 0.05), (265, 0.05), (280, 1.0), (FRAMES, 1.0)]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            return v0 + (v1 - v0) * (f - f0) / max(f1 - f0, 1)
    return 1.0


def event_text(f):
    if f < 60:
        return "Clear view"
    if f < 150:
        return "Someone walks in between"
    if f < 180:
        return "Clear view again"
    if f < 280:
        return "The lights go down"
    return "Lights back on"


def render_scene(f, sprite, mask):
    room = np.zeros((H, W, 3), np.float32)
    room[:] = np.linspace(70, 40, H)[:, None, None]            # back wall, a little lighter at the top
    room[520:] = 34                                             # floor
    for cx, speed, shade in ((300, 0.6, 58), (820, -0.8, 54), (1100, 0.4, 62)):   # the crowd in the back
        silhouette(room, int(cx + speed * f), 230, 0.75, (shade, shade, shade + 4))
    x, y = person_position(f)
    sh, sw = sprite.shape[:2]
    roi = room[y:y + sh, x:x + sw]
    roi[:] = roi * (1 - mask[: roi.shape[0], : roi.shape[1]]) + sprite[: roi.shape[0], : roi.shape[1]] * mask[: roi.shape[0], : roi.shape[1]]
    silhouette(room, int(980 - 5.0 * f), 174, 1.0, (28, 28, 32))  # someone walking between the person and the camera
    room *= light_level(f)
    return np.clip(room, 0, 255).astype(np.uint8)


def true_face_center(f):
    x, y = person_position(f)
    return x + SPRITE_W // 2, y + 53 + 56                        # face box inside the sprite, its center


# ---------------------------------------------------------------- the three parts of the system

class AI:
    """Part 1: recognize. YuNet face detector, returns the best (score, box) in the frame."""

    SCALE = 0.5  # look at a half-size frame: 4x less work, fast enough to play live

    def __init__(self):
        self.det = cv2.FaceDetectorYN.create(str(MODEL), "", (int(W * self.SCALE), int(H * self.SCALE)), 0.01, 0.3, 5000)

    def look(self, frame):
        _, faces = self.det.detect(cv2.resize(frame, None, fx=self.SCALE, fy=self.SCALE, interpolation=cv2.INTER_AREA))
        if faces is None:
            return 0.0, None
        row = faces[faces[:, -1].argmax()]
        return float(row[-1]), (row[:4] / self.SCALE).astype(int)


class Tracker:
    """Part 2: predict motion. A Kalman filter with position + speed: 'they were here, moving this fast, so next they'll be there'."""

    def __init__(self, box):
        k = cv2.KalmanFilter(4, 2)
        k.transitionMatrix = np.array([[1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]], np.float32)
        k.measurementMatrix = np.array([[1, 0, 0, 0], [0, 1, 0, 0]], np.float32)
        k.processNoiseCov = np.diag([1e-2, 1e-2, 5e-3, 5e-3]).astype(np.float32)
        k.measurementNoiseCov = np.eye(2, dtype=np.float32) * 4
        k.errorCovPost = np.eye(4, dtype=np.float32) * 10
        cx, cy = box[0] + box[2] / 2, box[1] + box[3] / 2
        k.statePost = np.array([[cx], [cy], [0], [0]], np.float32)
        self.k, self.size = k, (int(box[2]), int(box[3]))

    def predict(self):
        s = self.k.predict()
        return float(s[0, 0]), float(s[1, 0])

    def correct(self, box):
        self.size = (int(box[2]), int(box[3]))
        self.k.correct(np.array([[box[0] + box[2] / 2], [box[1] + box[3] / 2]], np.float32))

    def speed(self):
        return float(np.hypot(self.k.statePost[2, 0], self.k.statePost[3, 0]))


class Rules:
    """Part 3: decide. Plain software, written by an engineer. No AI in here."""

    def __init__(self):
        self.state, self.good, self.missed, self.tracker = "SEARCHING", 0, 0, None

    def step(self, score, box):
        """Returns (state, predicted center or None, reason for a state change or None)."""
        before = self.state
        pred = self.tracker.predict() if self.tracker else None
        ok = score >= CUTOFF and box is not None
        if ok and pred is not None:  # a detection far from where the person should be is someone else
            cx, cy = box[0] + box[2] / 2, box[1] + box[3] / 2
            ok = np.hypot(cx - pred[0], cy - pred[1]) <= GATE
        reason = None
        if self.state in ("SEARCHING", "LOST"):
            self.good = self.good + 1 if ok else 0
            if self.good >= START_FRAMES:
                self.tracker, self.state, self.missed = Tracker(box), "TRACKING", 0
                pred, reason = None, f"{START_FRAMES} frames above {CUTOFF:.2f}: start tracking"
        elif ok:
            self.tracker.correct(box)
            if self.state == "PREDICTING":
                reason = f"face found again where the tracker predicted (after {self.missed} frames)"
            self.state, self.missed = "TRACKING", 0
        else:
            self.missed += 1
            self.state = "PREDICTING"
            if before == "TRACKING":
                reason = f"no face above {CUTOFF:.2f}: keep following by prediction"
            if self.missed > MAX_PREDICT:
                self.state, self.tracker, self.good, pred = "LOST", None, 0, None
                reason = f"confidence too low for {MAX_PREDICT / FPS:.0f} s: stop, don't guess"
        return self.state, pred, reason


# ---------------------------------------------------------------- drawing the three parts on screen

def dashed_rect(img, p1, p2, color, thick=3, dash=14):
    (x1, y1), (x2, y2) = p1, p2
    for a, b, fixed, horizontal in ((x1, x2, y1, True), (x1, x2, y2, True), (y1, y2, x1, False), (y1, y2, x2, False)):
        for s in range(a, b, dash * 2):
            e = min(s + dash, b)
            cv2.line(img, (s, fixed) if horizontal else (fixed, s), (e, fixed) if horizontal else (fixed, e), color, thick, cv2.LINE_AA)


def text(img, s, org, scale, color, thick=2):
    cv2.putText(img, s, org, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thick, cv2.LINE_AA)


def overlay(frame, f, score, box, state, center, size, missed, speed):
    out = frame.copy()
    if box is not None and score >= 0.30:  # what the AI sees
        x, y, w, h = box
        cv2.rectangle(out, (x, y), (x + w, y + h), CYAN, 2, cv2.LINE_AA)
        text(out, f"AI {score:.2f}", (x, y - 10), 0.7, CYAN)
    if center is not None:  # what the system follows
        w, h = size
        p1, p2 = (int(center[0] - w / 2 - 14), int(center[1] - h / 2 - 14)), (int(center[0] + w / 2 + 14), int(center[1] + h / 2 + 14))
        if state == "TRACKING":
            cv2.rectangle(out, p1, p2, GREEN, 4, cv2.LINE_AA)
        else:
            dashed_rect(out, p1, p2, AMBER, 4)
    band = out[H - 150:].astype(np.float32)
    out[H - 150:] = (band * 0.25 + np.array([22, 18, 16]) * 0.75).astype(np.uint8)
    text(out, event_text(f), (28, 50), 1.1, WHITE, 2)
    text(out, f"{f / FPS:4.1f} s", (W - 130, 50), 0.9, GREY, 2)
    cols = [
        ("AI · RECOGNIZE", CYAN, f"face score {score:.2f}" if score >= 0.01 else "no face found",
         "above 0.90" if score >= CUTOFF else "below 0.90"),
        ("TRACKING · PREDICT", WHITE, f"speed {speed:.1f} px/frame" if center is not None else "-",
         "where they'll be next" if center is not None else "not following anyone"),
        ("SOFTWARE · DECIDE", STATE_COLOR[state], state,
         {"SEARCHING": f"need {START_FRAMES} good frames", "TRACKING": "AI and prediction agree",
          "PREDICTING": f"no AI for {missed}/{MAX_PREDICT} frames", "LOST": "stop. don't guess."}[state]),
    ]
    for i, (title, color, big, small) in enumerate(cols):
        x0 = 28 + i * 420
        text(out, title, (x0, H - 112), 0.62, GREY, 2)
        text(out, big, (x0, H - 66), 1.05, color, 2)
        text(out, small, (x0, H - 28), 0.7, WHITE, 1)
    return out


# ---------------------------------------------------------------- run it

def ensure_model():
    """The face model isn't in the repo: download it on the first run, checksum-verified."""
    _, expected = fetch_assets.FILES[MODEL.name]
    if MODEL.exists() and fetch_assets.sha256(MODEL) == expected:
        return
    print("First run: getting the face model (232 KB) ...")
    MODEL.unlink(missing_ok=True)  # a broken or partial copy
    if fetch_assets.main() != 0:
        sys.exit("Couldn't get the face model. Check your internet connection, then run again.")
    print()


def run(window, speed, photo):
    ensure_model()
    photo = Path(photo).resolve()  # so demos\sample\me.png typed by hand is still the sample photo
    sprite, mask = person_sprite(photo)
    ai, rules = AI(), Rules()
    RESULTS.mkdir(exist_ok=True)
    # the sample photo's run is track-crowd.*; any other photo gets its own files and never overwrites it
    out = "track-crowd" if photo == PHOTO else "track-crowd-" + (re.sub(r"[^A-Za-z0-9_-]+", "-", Path(photo).stem).strip("-") or "photo")
    credit = "the sample photo" if photo == PHOTO else Path(photo).name
    video = cv2.VideoWriter(str(RESULTS / f"{out}.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    states, log, keyframes, errors, low_scores = {}, [], {}, [], []
    print(f"Follow one person through a crowded room: AI + tracking + rules · photo: {credit}\n")
    stopped = None
    for f in range(FRAMES):
        t0 = time.perf_counter()
        frame = render_scene(f, sprite, mask)
        score, box = ai.look(frame)
        state, pred, reason = rules.step(score, box)
        center = None
        if state in ("TRACKING", "PREDICTING") and rules.tracker:
            center = pred if state == "PREDICTING" else (rules.tracker.k.statePost[0, 0], rules.tracker.k.statePost[1, 0])
        if state == "PREDICTING" and pred is not None:
            tx, ty = true_face_center(f)
            errors.append(np.hypot(pred[0] - tx, pred[1] - ty))
        if light_level(f) < 0.1:
            low_scores.append(score)
        states[state] = states.get(state, 0) + 1
        if reason:
            line = f"  {f / FPS:5.1f} s  {state:<10}  {reason}"
            log.append(line)
            print(line)
        shown = overlay(frame, f, score, box, state, center, rules.tracker.size if rules.tracker else (90, 113),
                      rules.missed, rules.tracker.speed() if rules.tracker else 0.0)
        for name, lo, hi, want in KEYFRAMES:  # first frame in the window that shows the wanted state
            if name not in keyframes and lo <= f < hi and state == want and (want != "TRACKING" or score >= CUTOFF):
                keyframes[name] = shown
            elif f == hi - 1 and name not in keyframes:  # never happened (odd photo): show what it looked like
                keyframes[name] = shown
        video.write(shown)
        if window:
            cv2.imshow("Nexoma Labs · follow one person (space = pause, q = quit)", shown)
            left = 1000 / FPS / speed - (time.perf_counter() - t0) * 1000  # wait only what's left of this frame
            k = cv2.waitKey(max(1, int(left))) & 0xFF
            if k == ord(" "):
                k = cv2.waitKey(0) & 0xFF
            if k in (ord("q"), 27):
                stopped = f
                break
    video.release()
    if window:
        cv2.destroyAllWindows()
    if stopped is not None:  # half a run must not replace the full result
        print(f"\nStopped at {stopped / FPS:.1f} s: kept the last full run in results/{out}.png and .md (the .mp4 has only what you watched).")
        return

    tiles = [cv2.resize(keyframes[k], (W // 2, H // 2)) for k in sorted(keyframes)]
    if len(tiles) == 4:
        cv2.imwrite(str(RESULTS / f"{out}.png"), np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])]))
    total = sum(states.values())
    summary = [
        f"Frames: {total} ({total / FPS:.1f} s at {FPS} fps) · " + " · ".join(f"{k} {v}" for k, v in sorted(states.items())),
        f"While predicting, the tracker was off by at most {max(errors):.0f} px (average {np.mean(errors):.0f} px)" if errors else "No prediction needed",
        f"In the dark the AI's best score was {max(low_scores):.2f} (cut-off {CUTOFF:.2f})" if low_scores else "",
    ]
    print("\n" + "\n".join(s for s in summary if s))
    md = ["# Follow one person through a crowded room", "",
          f"YuNet 2023mar (OpenCV {cv2.__version__}) + Kalman filter + rules · photo: {credit}", "",
          f"Rules: count a face only above {CUTOFF:.2f} · start after {START_FRAMES} good frames · predict at most "
          f"{MAX_PREDICT} frames ({MAX_PREDICT / FPS:.0f} s) · ignore detections more than {GATE} px from the prediction", "",
          "## What happened", "", "```", *[l.strip() for l in log], "```", "", "## Numbers", ""]
    md += [f"- {s}" for s in summary if s]
    (RESULTS / f"{out}.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")  # same bytes on Windows and macOS
    print(f"\nSaved results/{out}.mp4, results/{out}.png and results/{out}.md")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--no-window", action="store_true", help="don't play it, just compute and save")
    p.add_argument("--speed", type=float, default=1.0, help="playback speed in the window (0.5 = slow motion)")
    p.add_argument("--photo", type=Path, default=PHOTO, help="any photo with one clear face (default: the sample photo)")
    a = p.parse_args()
    run(not a.no_window, a.speed, a.photo)
