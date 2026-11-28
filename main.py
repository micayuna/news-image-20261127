#!/usr/bin/env python3
"""THE WORLD TODAY — Friday 27 November 2026 edition.

Entry for the news-image bounty (news-image-20261127): a 46-story,
8-region front page. Copies the front-page image (entry.png, next to
this file) to /output/entry.png and prints a JSON report.
"""

import hashlib
import json
import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fingerprint(path):
    """Return the SHA-256 hex digest of the file at path."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def png_size(path):
    """Return (width, height) of a PNG by reading its IHDR header only.

    Reads the first 24 bytes: validates the 8-byte PNG signature and the
    4-byte IHDR tag (bytes 12-16), then unpacks width and height as two
    big-endian uint32 values from bytes 16-24.
    """
    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24:
        raise ValueError("file too short to be a PNG")
    if header[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def report(path):
    """Build the report dict for the front-page image at path."""
    width, height = png_size(path)
    if (width, height) != (1024, 1024):
        raise ValueError(
            "expected a 1024x1024 image, got %dx%d" % (width, height)
        )
    return {
        "entry": "news-image-20261127",
        "title": "THE WORLD TODAY - Friday 27 November 2026",
        "stories": 46,
        "regions": 8,
        "output": "/output/entry.png",
        "bytes": os.path.getsize(path),
        "width": width,
        "height": height,
        "sha256": fingerprint(path),
    }


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.exists(source):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1
    os.makedirs("/output", exist_ok=True)
    destination = "/output/entry.png"
    shutil.copyfile(source, destination)
    if fingerprint(source) != fingerprint(destination):
        print("error: copied file does not match source", file=sys.stderr)
        return 1
    info = report(destination)
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
