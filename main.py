#!/usr/bin/env python3
"""Graded entry program for the make.fun bounty
"Sum up 5 December's world news in one image".

Copies the committed entry.png (1024x1024, built at build time with
Pillow + DejaVu fonts by render.py) to the output directory, byte
for byte. Python 3.13 standard library only: no network, no
randomness, no clock, no external files. Two runs write identical
bytes because the copy is verbatim.
"""
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC, out_dir / "entry.png")


if __name__ == "__main__":
    main()
