"""Generate assets/icon.ico for YTDownloader.

A white "download" glyph (arrow into a tray) on a rounded square with the
app's accent-blue gradient. Rendered large and downscaled for crisp edges.

Run:  python tools/make_icon.py
Requires Pillow (pip install Pillow).
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "icon.ico")

# App palette (matches the GUI accent).
TOP = (108, 123, 255)     # #6c7bff
BOTTOM = (77, 92, 224)     # #4d5ce0
WHITE = (255, 255, 255, 255)

S = 1024  # master render size; downscaled at the end.


def rounded_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def vertical_gradient(size: int, top, bottom) -> Image.Image:
    grad = Image.new("RGB", (1, size))
    for y in range(size):
        t = y / (size - 1)
        grad.putpixel(
            (0, y),
            (
                round(top[0] + (bottom[0] - top[0]) * t),
                round(top[1] + (bottom[1] - top[1]) * t),
                round(top[2] + (bottom[2] - top[2]) * t),
            ),
        )
    return grad.resize((size, size))


def make_master() -> Image.Image:
    # Background: gradient clipped to a rounded square.
    bg = vertical_gradient(S, TOP, BOTTOM).convert("RGBA")
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    canvas.paste(bg, (0, 0), rounded_mask(S, radius=int(S * 0.22)))

    d = ImageDraw.Draw(canvas)
    cx = S / 2

    # Download glyph: vertical shaft + arrowhead + tray baseline.
    shaft_w = S * 0.10
    shaft_top = S * 0.24
    shaft_bottom = S * 0.52
    d.rounded_rectangle(
        (cx - shaft_w / 2, shaft_top, cx + shaft_w / 2, shaft_bottom),
        radius=shaft_w / 2,
        fill=WHITE,
    )

    # Arrowhead (downward triangle).
    head_half = S * 0.16
    head_top = S * 0.46
    head_tip = S * 0.66
    d.polygon(
        [(cx - head_half, head_top), (cx + head_half, head_top), (cx, head_tip)],
        fill=WHITE,
    )

    # Tray / baseline (the "into" part of the download).
    tray_w = S * 0.40
    tray_h = S * 0.085
    tray_y = S * 0.74
    d.rounded_rectangle(
        (cx - tray_w / 2, tray_y, cx + tray_w / 2, tray_y + tray_h),
        radius=tray_h / 2,
        fill=WHITE,
    )
    return canvas


def main() -> None:
    master = make_master()
    sizes = [256, 128, 64, 48, 32, 16]
    icons = [master.resize((s, s), Image.LANCZOS) for s in sizes]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    icons[0].save(OUT, format="ICO", sizes=[(s, s) for s in sizes])
    # Also drop a PNG preview for quick viewing.
    master.resize((256, 256), Image.LANCZOS).save(
        os.path.join(os.path.dirname(OUT), "icon_preview.png")
    )
    print(f"Wrote {OUT} ({', '.join(f'{s}x{s}' for s in sizes)})")


if __name__ == "__main__":
    main()
