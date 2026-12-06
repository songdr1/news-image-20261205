#!/usr/bin/env python3
"""Graded entry program — "Sum up 5 December's world news in one image".

Publishes the committed entry.png (1024x1024, rendered at build time
by render.py with Pillow + DejaVu) to the output directory, byte for
byte. Standard library only: no network, no randomness, no clock,
no external files. Because the bytes are copied verbatim, two runs
always write identical output.
"""
import os
from pathlib import Path


def publish():
    here = Path(__file__).resolve().parent
    destination = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination.mkdir(parents=True, exist_ok=True)
    payload = (here / "entry.png").read_bytes()
    (destination / "entry.png").write_bytes(payload)


if __name__ == "__main__":
    publish()
