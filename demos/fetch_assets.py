"""Download the face detector model the demo needs, and check it is exactly the one used in the video.

    python demos/fetch_assets.py

- face_detection_yunet_2023mar.onnx: OpenCV's YuNet face detector (MIT license, opencv_zoo), 232 KB
(The sample photo is not downloaded: it ships with the repo, demos/sample/me.jpg.)
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"
ZOO = "https://github.com/opencv/opencv_zoo/raw/f12e12798e8314f7c074a6656816c048dcc95b7a"  # pinned commit, not main
FILES = {
    "face_detection_yunet_2023mar.onnx": (
        f"{ZOO}/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
        "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"),
}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ASSETS.mkdir(exist_ok=True)
    ok = True
    for name, (url, expected) in FILES.items():
        path = ASSETS / name
        if not path.exists():
            print(f"downloading {name} ...")
            urllib.request.urlretrieve(url, path)
        good = sha256(path) == expected
        ok &= good
        print(f"{'OK  ' if good else 'BAD '} {name} ({path.stat().st_size:,} bytes)")
        if not good:
            print(f"     checksum differs: delete {path} and run again")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
