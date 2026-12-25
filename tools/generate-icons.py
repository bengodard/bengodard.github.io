#!/usr/bin/env python3
"""Generate home-screen icons: Ben's face with the photo's own background
only -- full square, no circle, no gradient (Ben, Dec 24 2026).

Source portrait is the hero image already in the repo as base64 text:
assets/asset-01-c6470857.jpg.b64.txt
Outputs (repo root): apple-touch-icon.png (180), icon-192.png,
icon-512.png, favicon-32.png, favicon-16.png.
Face is crop-only, never altered.
"""
import base64
import io
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "asset-01-c6470857.jpg.b64.txt"


def main():
    text = SRC.read_text().strip()
    if "," in text:  # strip data: URI prefix
        text = text.split(",", 1)[1]
    src = Image.open(io.BytesIO(base64.b64decode(text))).convert("RGB")

    # Square crop around the head: face + the photo's plain background,
    # filling the whole icon. No circle mask, no gradient behind it.
    icon = src.crop((430, 50, 1580, 1200))

    for name, size in [("apple-touch-icon.png", 180), ("icon-192.png", 192),
                       ("icon-512.png", 512), ("favicon-32.png", 32),
                       ("favicon-16.png", 16)]:
        icon.resize((size, size), Image.LANCZOS).save(ROOT / name)
        print("wrote", name, size)


if __name__ == "__main__":
    main()
