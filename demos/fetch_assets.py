"""Download the face detector model the demo needs, and check it is exactly the one used in the video.

    python demos/fetch_assets.py

- face_detection_yunet_2023mar.onnx: OpenCV's YuNet face detector (MIT license, opencv_zoo), 232 KB
(The sample photo is not downloaded: it ships with the repo, demos/sample/me.png.)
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


def download(url, path):
    """Download to a .part file first, so a broken connection never leaves half a model behind."""
    part = path.with_name(path.name + ".part")
    try:
        urllib.request.urlretrieve(url, part)
    except OSError as e:  # no internet, proxy, HTTP error
        part.unlink(missing_ok=True)
        print(f"BAD  {path.name}: download failed ({e}). Check your internet connection and run again.")
        if "CERTIFICATE_VERIFY_FAILED" in str(e):  # Python from python.org on macOS ships without certificates
            print("     macOS: open Finder > Applications > Python 3.12 > Install Certificates.command, then run again.")
        return False
    part.replace(path)
    return True


def main():
    ASSETS.mkdir(exist_ok=True)
    ok = True
    for name, (url, expected) in FILES.items():
        path = ASSETS / name
        if not path.exists():
            print(f"downloading {name} ...")
            if not download(url, path):
                ok = False
                continue
        good = sha256(path) == expected
        ok &= good
        print(f"{'OK  ' if good else 'BAD '} {name} ({path.stat().st_size:,} bytes)")
        if not good:
            path.unlink()
            print("     checksum differs: deleted it, run again to download a fresh copy")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
