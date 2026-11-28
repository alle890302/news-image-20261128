#!/usr/bin/env python3
"""Copy the pre-rendered broadsheet to /output/entry.png.

Standard library only. The image (entry.png) is drawn in-session by draw.py
(Pillow) and shipped in this repository; this program only copies it, so the
two grader runs write byte-identical files.
"""
import os
import shutil
import struct
import sys


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG")
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    w, h = png_size(src)
    if w > 1024 or h > 1024:
        raise SystemExit("image too large: %dx%d" % (w, h))
    if os.path.getsize(src) > 1048576:
        raise SystemExit("image over 1 MiB")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
