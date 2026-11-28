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
import struct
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


def _png_size(path):
    """Read width/height from a PNG file's IHDR chunk (stdlib only).

    A PNG starts with an 8-byte signature, then the IHDR chunk: 4-byte
    length, the 4-byte tag "IHDR", then width and height as big-endian
    uint32. No third-party imaging library is needed — the grader's
    bare sandbox has no Pillow, and importing it there crashed the
    entry (exit code 1), so the size check reads the header directly.
    """
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    if header[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk first: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def _report(path):
    """Build the delivery report for the written image."""
    width, height = _png_size(path)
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
