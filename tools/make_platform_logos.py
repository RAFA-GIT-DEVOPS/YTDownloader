"""Generate small platform badge logos for the YTDownloader header.

These are simple, self-made geometric badges (not official brand artwork),
rendered large and downscaled for crisp edges. Output: assets/platforms/*.png

Run:  python tools/make_platform_logos.py   (requires Pillow)
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont

OUTDIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "assets", "platforms"
)

S = 256          # master render size
OUT = 64         # final badge size
RADIUS = int(S * 0.26)
WHITE = (255, 255, 255, 255)

FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def font(px: int) -> ImageFont.FreeTypeFont:
    for p in FONT_PATHS:
        if os.path.isfile(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def rounded_mask(size: int, radius: int) -> Image.Image:
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius, fill=255)
    return m


def diagonal_gradient(stops) -> Image.Image:
    """Diagonal multi-stop gradient over an SxS image."""
    base = Image.new("RGB", (S, S))
    px = base.load()
    n = len(stops) - 1
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * (S - 1))
            seg = min(int(t * n), n - 1)
            lt = (t * n) - seg
            a, b = stops[seg], stops[seg + 1]
            px[x, y] = tuple(round(a[i] + (b[i] - a[i]) * lt) for i in range(3))
    return base


def badge(fill=None, gradient=None) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer = (
        diagonal_gradient(gradient).convert("RGBA")
        if gradient
        else Image.new("RGBA", (S, S), fill)
    )
    canvas.paste(layer, (0, 0), rounded_mask(S, RADIUS))
    return canvas, ImageDraw.Draw(canvas)


def save(img: Image.Image, name: str) -> None:
    os.makedirs(OUTDIR, exist_ok=True)
    img.resize((OUT, OUT), Image.LANCZOS).save(os.path.join(OUTDIR, name))


# --------------------------------------------------------------- platforms

def youtube():
    img, d = badge(fill=(255, 0, 0, 255))
    d.polygon([(104, 80), (104, 176), (184, 128)], fill=WHITE)
    save(img, "youtube.png")


def tiktok():
    img, d = badge(fill=(10, 10, 12, 255))

    def note(dx, dy, color):
        d.ellipse((96 + dx, 150 + dy, 148 + dx, 200 + dy), fill=color)   # head
        d.rounded_rectangle((136 + dx, 60 + dy, 152 + dx, 178 + dy), 8, fill=color)  # stem
        d.pieslice((150 + dx, 52 + dy, 210 + dx, 112 + dy), 90, 200, fill=color)     # flag

    note(-7, -7, (37, 244, 238, 255))   # cyan offset
    note(7, 7, (254, 44, 85, 255))      # red offset
    note(0, 0, WHITE)                   # white on top
    save(img, "tiktok.png")


def instagram():
    img, d = badge(gradient=[(64, 93, 230), (193, 53, 132), (245, 175, 25)])
    d.rounded_rectangle((76, 76, 180, 180), 30, outline=WHITE, width=14)
    d.ellipse((104, 104, 152, 152), outline=WHITE, width=14)
    d.ellipse((158, 92, 176, 110), fill=WHITE)
    save(img, "instagram.png")


def x_twitter():
    img, d = badge(fill=(0, 0, 0, 255))
    d.line((92, 88, 168, 172), fill=WHITE, width=18)
    d.line((168, 88, 92, 172), fill=WHITE, width=18)
    save(img, "x.png")


def vimeo():
    img, d = badge(fill=(26, 183, 234, 255))
    d.text((S / 2, S / 2 - 6), "V", font=font(150), fill=WHITE, anchor="mm")
    save(img, "vimeo.png")


def facebook():
    img, d = badge(fill=(24, 119, 242, 255))
    d.text((S / 2, S / 2), "f", font=font(180), fill=WHITE, anchor="mm")
    save(img, "facebook.png")


def twitch():
    img, d = badge(fill=(145, 70, 255, 255))
    # Simplified Twitch glyph: a tab with a bottom-left tail + two "eye" bars.
    d.polygon(
        [(86, 78), (178, 78), (178, 150), (150, 178), (122, 178),
         (104, 196), (104, 178), (86, 178)],
        fill=WHITE,
    )
    d.rectangle((118, 104, 130, 146), fill=(145, 70, 255, 255))
    d.rectangle((150, 104, 162, 146), fill=(145, 70, 255, 255))
    save(img, "twitch.png")


def soundcloud():
    img, d = badge(fill=(255, 85, 0, 255))
    # Cloud from overlapping circles + a flat base.
    d.ellipse((96, 104, 152, 160), fill=WHITE)
    d.ellipse((128, 96, 188, 156), fill=WHITE)
    d.ellipse((74, 118, 122, 166), fill=WHITE)
    d.rectangle((96, 138, 176, 168), fill=WHITE)
    save(img, "soundcloud.png")


def main():
    for fn in (youtube, tiktok, instagram, x_twitter, vimeo, facebook, twitch, soundcloud):
        fn()
    # Montage preview.
    names = ["youtube", "tiktok", "instagram", "x", "vimeo", "facebook", "twitch", "soundcloud"]
    gap = 8
    strip = Image.new("RGBA", (len(names) * (OUT + gap) - gap, OUT), (26, 29, 36, 255))
    for i, n in enumerate(names):
        strip.paste(Image.open(os.path.join(OUTDIR, f"{n}.png")), (i * (OUT + gap), 0))
    strip.save(os.path.join(OUTDIR, "_preview.png"))
    print("Wrote", len(names), "logos to", OUTDIR)


if __name__ == "__main__":
    main()
