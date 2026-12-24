#!/usr/bin/env python3
"""Generate home-screen icons: Ben's portrait in a circle, centered on a
purplish/reddish/bluish gradient square (matching the main page).

Source portrait is the hero image already in the repo as base64 text:
assets/asset-01-c6470857.jpg.b64.txt
Outputs (repo root): apple-touch-icon.png (180), icon-192.png,
icon-512.png, favicon-32.png, favicon-16.png.
Run by .github/workflows/generate-icons.yml because the icon PNGs are
binary and cannot be pushed through the text-only connector.
"""
import base64
import io
import pathlib

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "asset-01-c6470857.jpg.b64.txt"

S = 512
STOPS = [(0.0, (15, 12, 41)), (0.35, (74, 4, 78)),
         (0.65, (131, 24, 67)), (1.0, (12, 45, 94))]


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(size):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * (size - 1))
            for (t0, c0), (t1, c1) in zip(STOPS, STOPS[1:]):
                if t <= t1:
                    px[x, y] = lerp(c0, c1, (t - t0) / (t1 - t0))
                    break
            else:
                px[x, y] = STOPS[-1][1]
    return img


def main():
    text = SRC.read_text().strip()
    if "," in text:  # strip data: URI prefix
        text = text.split(",", 1)[1]
    src = Image.open(io.BytesIO(base64.b64decode(text))).convert("RGB")

    bg = gradient(S)
    # Crop square around the head so the face sits centered in the circle.
    crop = src.crop((430, 50, 1580, 1200))
    d = 400
    face = crop.resize((d, d), Image.LANCZOS)
    mask = Image.new("L", (d * 4, d * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    mask = mask.resize((d, d), Image.LANCZOS)
    bg.paste(face, ((S - d) // 2, (S - d) // 2), mask)
    r = d // 2
    ImageDraw.Draw(bg).ellipse(
        (S // 2 - r, S // 2 - r, S // 2 + r - 1, S // 2 + r - 1),
        outline=(196, 181, 253), width=8)

    for name, size in [("apple-touch-icon.png", 180), ("icon-192.png", 192),
                       ("icon-512.png", 512), ("favicon-32.png", 32),
                       ("favicon-16.png", 16)]:
        out = bg if size == S else bg.resize((size, size), Image.LANCZOS)
        out.save(ROOT / name)
        print("wrote", name, size)


if __name__ == "__main__":
    main()
