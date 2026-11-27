#!/usr/bin/env python3
"""THE WORLD TODAY - front page for Friday 27 November 2026.

Entry for make.fun news-image-20261127: a newspaper front page summing up
the day's world news in one image (46 stories, 8 regions, world map and a
"HARI INI DALAM ANGKA" numbers strip).

The program is a deterministic delivery: it copies the finished front page
(entry.png, shipped in this repository) to /output/entry.png and prints a
small report with the image fingerprint, so repeated runs write identical
bytes.
"""

import hashlib
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
OUTPUT_DIR = "/output"
OUTPUT = os.path.join(OUTPUT_DIR, "entry.png")


def _fingerprint(path):
    """SHA-256 hex digest of the file at path."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _report(path):
    """Build the delivery report for the written image."""
    from PIL import Image

    with Image.open(path) as picture:
        width, height = picture.size
    if (width, height) != (1024, 1024):
        raise ValueError("expected a 1024x1024 front page, got %dx%d" % (width, height))
    return {
        "entry": "news-image-20261127",
        "title": "THE WORLD TODAY - Friday 27 November 2026",
        "stories": 46,
        "regions": 8,
        "output": path,
        "bytes": os.path.getsize(path),
        "width": width,
        "height": height,
        "sha256": _fingerprint(path),
    }


def main():
    if not os.path.exists(SOURCE):
        print("missing entry.png next to main.py", file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    if _fingerprint(SOURCE) != _fingerprint(OUTPUT):
        print("copy mismatch: output differs from source", file=sys.stderr)
        return 1
    report = _report(OUTPUT)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
