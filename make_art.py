#!/usr/bin/env python3
"""Generates crisp SF-Symbols-proportioned Cupertino icons, module icon, and banner."""

import math
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "module", "images")
os.makedirs(OUT, exist_ok=True)


def make_icon(name, fn, size=128):
    """Render at 4x supersampling with tight SF-Symbols visual bounds so icon-to-label spacing matches Apple Music 1:1."""
    ss = size * 4
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    fn(draw, ss)
    img = img.resize((size, size), Image.LANCZOS)
    img.save(os.path.join(OUT, name))


W = (255, 255, 255, 255)
T = (0, 0, 0, 0)


def draw_home(d, s):
    # a solid house with a soft roof and a door cut out of it
    rounded_polygon(d, [(s * 0.50, s * 0.06), (s * 0.97, s * 0.51), (s * 0.03, s * 0.51)], s * 0.045)
    d.rounded_rectangle([s * 0.17, s * 0.42, s * 0.83, s * 0.90], radius=s * 0.10, fill=W)
    d.rounded_rectangle([s * 0.41, s * 0.60, s * 0.59, s * 0.94], radius=s * 0.05, fill=T)


def draw_explore(d, s):
    # Crisp 2x2 rounded squares ("New" tab in IMG_9724)
    pad = s * 0.11
    gap = s * 0.09
    cell = (s - pad * 2 - gap) / 2
    r = s * 0.095
    for gx in range(2):
        for gy in range(2):
            x0 = pad + gx * (cell + gap)
            y0 = pad + gy * (cell + gap)
            d.rounded_rectangle([x0, y0, x0 + cell, y0 + cell], radius=r, fill=W)


def draw_radio(d, s):
    # Apple Music Radio concentric wave arcs + center dot (IMG_9724)
    cx, cy = s * 0.5, s * 0.52
    dot = s * 0.075
    d.ellipse([cx - dot, cy - dot, cx + dot, cy + dot], fill=W)
    lw = int(s * 0.072)
    for rad in (s * 0.19, s * 0.31, s * 0.43):
        # left arc & right arc
        d.arc([cx - rad, cy - rad, cx + rad, cy + rad], start=132, end=228, fill=W, width=lw)
        d.arc([cx - rad, cy - rad, cx + rad, cy + rad], start=-48, end=48, fill=W, width=lw)


def draw_library(d, s):
    # Stacked rounded cards + music note cutout ("Library" tab in IMG_9724)
    d.rounded_rectangle([s * 0.28, s * 0.09, s * 0.72, s * 0.17], radius=s * 0.04, fill=W)
    d.rounded_rectangle([s * 0.21, s * 0.21, s * 0.79, s * 0.30], radius=s * 0.045, fill=W)
    d.rounded_rectangle([s * 0.14, s * 0.34, s * 0.86, s * 0.90], radius=s * 0.11, fill=W)
    # music note cutout inside main card
    d.ellipse([s * 0.32, s * 0.68, s * 0.46, s * 0.80], fill=T)
    d.rectangle([s * 0.42, s * 0.47, s * 0.48, s * 0.74], fill=T)
    d.ellipse([s * 0.53, s * 0.63, s * 0.67, s * 0.75], fill=T)
    d.rectangle([s * 0.63, s * 0.44, s * 0.69, s * 0.70], fill=T)
    d.polygon([(s * 0.42, s * 0.47), (s * 0.69, s * 0.43), (s * 0.69, s * 0.51), (s * 0.42, s * 0.55)], fill=T)


def draw_settings(d, s):
    cx = cy = s * 0.5
    outer = s * 0.40
    inner = s * 0.31
    for i in range(8):
        ang = i * math.pi / 4
        x = cx + math.cos(ang) * outer * 0.92
        y = cy + math.sin(ang) * outer * 0.92
        r = s * 0.09
        d.ellipse([x - r, y - r, x + r, y + r], fill=W)
    d.ellipse([cx - inner, cy - inner, cx + inner, cy + inner], fill=W)
    hole = s * 0.15
    d.ellipse([cx - hole, cy - hole, cx + hole, cy + hole], fill=T)


def draw_search(d, s):
    # Clean SF-style magnifying glass (IMG_9724)
    lw = int(s * 0.085)
    d.ellipse([s * 0.11, s * 0.11, s * 0.68, s * 0.68], outline=W, width=lw)
    d.line([(s * 0.61, s * 0.61), (s * 0.88, s * 0.88)], fill=W, width=lw)
    r = lw / 2
    d.ellipse([s * 0.88 - r, s * 0.88 - r, s * 0.88 + r, s * 0.88 + r], fill=W)


def rounded_polygon(d, pts, r, fill=W):
    # a shape with every corner rounded by r: pull each edge in by r, then grow the smaller shape back out round its corners
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sign = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0
        length = math.hypot(ex, ey)
        nx, ny = -ey / length * sign, ex / length * sign
        lines.append(((x0 + nx * r, y0 + ny * r), (ex, ey)))
    inner = []
    for i in range(n):
        (px, py), (dx, dy) = lines[i - 1]
        (qx, qy), (ex, ey) = lines[i]
        den = dx * ey - dy * ex
        t = ((qx - px) * ey - (qy - py) * ex) / den
        inner.append((px + dx * t, py + dy * t))
    d.polygon(inner, fill=fill)
    for i in range(n):
        d.line([inner[i], inner[(i + 1) % n]], fill=fill, width=int(r * 2))
    for x, y in inner:
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def draw_play(d, s):
    # filling the whole height, so it reads as big as apple's at the same button size
    rounded_polygon(d, [(s * 0.12, s * 0.02), (s * 0.97, s * 0.50), (s * 0.12, s * 0.98)], s * 0.07)


def draw_pause(d, s):
    r = s * 0.07
    d.rounded_rectangle([s * 0.14, s * 0.02, s * 0.41, s * 0.98], radius=r, fill=W)
    d.rounded_rectangle([s * 0.59, s * 0.02, s * 0.86, s * 0.98], radius=r, fill=W)


def draw_next(d, s):
    # two touching triangles across the full width, like apple's forward button
    r = s * 0.035
    rounded_polygon(d, [(s * 0.01, s * 0.20), (s * 0.50, s * 0.50), (s * 0.01, s * 0.80)], r)
    rounded_polygon(d, [(s * 0.49, s * 0.20), (s * 0.99, s * 0.50), (s * 0.49, s * 0.80)], r)


def draw_previous(d, s):
    r = s * 0.035
    rounded_polygon(d, [(s * 0.99, s * 0.20), (s * 0.50, s * 0.50), (s * 0.99, s * 0.80)], r)
    rounded_polygon(d, [(s * 0.51, s * 0.20), (s * 0.01, s * 0.50), (s * 0.51, s * 0.80)], r)


def star_points(cx, cy, r_out, r_in):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    return pts


def draw_star(d, s):
    rounded_polygon(d, star_points(s * 0.5, s * 0.53, s * 0.44, s * 0.20), s * 0.04)
    rounded_polygon(d, star_points(s * 0.5, s * 0.53, s * 0.30, s * 0.135), s * 0.015, fill=T)


def draw_star_on(d, s):
    rounded_polygon(d, star_points(s * 0.5, s * 0.53, s * 0.44, s * 0.20), s * 0.04)


def draw_more(d, s):
    r = s * 0.085
    cy = s * 0.5
    for cx in (s * 0.20, s * 0.50, s * 0.80):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=W)


def draw_lyrics(d, s):
    # an outlined speech bubble with two quote marks in it
    lw = int(s * 0.085)
    d.polygon([(s * 0.26, s * 0.68), (s * 0.26, s * 0.92), (s * 0.50, s * 0.70)], fill=W)
    d.rounded_rectangle([s * 0.10, s * 0.13, s * 0.90, s * 0.74], radius=s * 0.17, fill=T, outline=W, width=lw)
    for qx in (s * 0.385, s * 0.605):
        d.ellipse([qx - s * 0.075, s * 0.31, qx + s * 0.075, s * 0.46], fill=W)
        d.polygon([(qx + s * 0.075, s * 0.385), (qx - s * 0.005, s * 0.575), (qx - s * 0.055, s * 0.545), (qx, s * 0.44)], fill=W)


def draw_queue(d, s):
    r = s * 0.045
    for y in (s * 0.23, s * 0.50, s * 0.77):
        d.ellipse([s * 0.12, y - s * 0.06, s * 0.24, y + s * 0.06], fill=W)
        d.rounded_rectangle([s * 0.33, y - s * 0.05, s * 0.88, y + s * 0.05], radius=r, fill=W)


def draw_shuffle(d, s):
    lw = int(s * 0.09)
    d.line([(s * 0.12, s * 0.30), (s * 0.35, s * 0.30), (s * 0.65, s * 0.70), (s * 0.82, s * 0.70)], fill=W, width=lw, joint="curve")
    d.line([(s * 0.12, s * 0.70), (s * 0.35, s * 0.70), (s * 0.65, s * 0.30), (s * 0.82, s * 0.30)], fill=W, width=lw, joint="curve")
    d.polygon([(s * 0.74, s * 0.19), (s * 0.90, s * 0.30), (s * 0.74, s * 0.41)], fill=W)
    d.polygon([(s * 0.74, s * 0.59), (s * 0.90, s * 0.70), (s * 0.74, s * 0.81)], fill=W)


def draw_repeat(d, s):
    lw = int(s * 0.09)
    d.rounded_rectangle([s * 0.14, s * 0.26, s * 0.86, s * 0.74], radius=s * 0.17, outline=W, width=lw)
    d.rectangle([s * 0.60, s * 0.16, s * 0.90, s * 0.39], fill=T)
    d.rectangle([s * 0.10, s * 0.61, s * 0.40, s * 0.84], fill=T)
    d.polygon([(s * 0.66, s * 0.15), (s * 0.86, s * 0.26), (s * 0.66, s * 0.37)], fill=W)
    d.polygon([(s * 0.34, s * 0.63), (s * 0.14, s * 0.74), (s * 0.34, s * 0.85)], fill=W)


def draw_output(d, s):
    lw = int(s * 0.08)
    cx, cy = s * 0.5, s * 0.45
    for rad in (s * 0.15, s * 0.28, s * 0.41):
        d.arc([cx - rad, cy - rad, cx + rad, cy + rad], start=145, end=395, fill=W, width=lw)
    d.polygon([(cx, s * 0.60), (s * 0.32, s * 0.87), (s * 0.68, s * 0.87)], fill=W)


def draw_lossless(d, s):
    # three short stacked waves, the little mark that sits before "Lossless" under the scrubber
    lw = int(s * 0.075)
    for row in range(3):
        y0 = s * (0.30 + row * 0.20)
        pts = []
        for i in range(25):
            t = i / 24
            x = s * (0.12 + t * 0.76)
            y = y0 + math.sin(t * math.pi * 2) * s * 0.07
            pts.append((x, y))
        d.line(pts, fill=W, width=lw, joint="curve")


def make_module_art():
    sz = 512
    icon = Image.new("RGBA", (sz, sz), (10, 10, 14, 255))
    for (cx, cy, rad, col) in [
        (150, 160, 220, (250, 45, 72, 235)),
        (370, 180, 210, (56, 163, 255, 225)),
        (260, 390, 220, (130, 90, 255, 200)),
    ]:
        blob = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
        bd = ImageDraw.Draw(blob)
        bd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
        blob = blob.filter(ImageFilter.GaussianBlur(72))
        icon = Image.alpha_composite(icon, blob)
    glass = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glass)
    gd.rounded_rectangle([86, 156, 426, 356], radius=100, fill=(255, 255, 255, 42), outline=(255, 255, 255, 145), width=4)
    # overflowing liquid drop bubble in icon
    gd.rounded_rectangle([120, 128, 286, 384], radius=82, fill=(255, 255, 255, 58), outline=(120, 210, 255, 190), width=4)
    gd.polygon([(310, 206), (382, 256), (310, 306)], fill=(255, 255, 255, 245))
    icon = Image.alpha_composite(icon, glass)
    icon.save(os.path.join(OUT, "icon.png"))

    bw, bh = 1280, 540
    banner = Image.new("RGBA", (bw, bh), (8, 8, 12, 255))
    for (cx, cy, rad, col) in [
        (280, 180, 320, (250, 45, 72, 210)),
        (680, 270, 340, (56, 163, 255, 205)),
        (1040, 190, 300, (140, 80, 255, 195)),
    ]:
        blob = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        bd = ImageDraw.Draw(blob)
        bd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)
        blob = blob.filter(ImageFilter.GaussianBlur(110))
        banner = Image.alpha_composite(banner, blob)
    fg = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    fd.rounded_rectangle([210, 320, 1070, 444], radius=62, fill=(255, 255, 255, 34), outline=(255, 255, 255, 130), width=3)
    # overflowing liquid lens droplet
    fd.rounded_rectangle([395, 294, 595, 470], radius=88, fill=(255, 255, 255, 54), outline=(120, 215, 255, 210), width=4)
    fd.rounded_rectangle([210, 196, 1070, 294], radius=49, fill=(255, 255, 255, 30), outline=(255, 255, 255, 115), width=3)
    fd.rounded_rectangle([234, 214, 296, 276], radius=14, fill=(255, 255, 255, 175))
    fd.rounded_rectangle([320, 226, 530, 244], radius=9, fill=(255, 255, 255, 215))
    fd.rounded_rectangle([320, 254, 440, 268], radius=7, fill=(255, 255, 255, 115))
    fd.polygon([(954, 226), (988, 245), (954, 264)], fill=(255, 255, 255, 235))
    fd.polygon([(1006, 228), (1032, 245), (1006, 262)], fill=(255, 255, 255, 200))
    banner = Image.alpha_composite(banner, fg)
    banner.save(os.path.join(OUT, "banner.png"))


def draw_chevron_down(d, s):
    lw = int(s * 0.10)
    d.line([(s * 0.14, s * 0.40), (s * 0.50, s * 0.60), (s * 0.86, s * 0.40)], fill=W, width=lw, joint="curve")
    for (x, y) in ((0.14, 0.40), (0.86, 0.40)):
        d.ellipse([s * x - lw / 2, s * y - lw / 2, s * x + lw / 2, s * y + lw / 2], fill=W)


def draw_chevron_back(d, s):
    lw = int(s * 0.11)
    d.line([(s * 0.62, s * 0.16), (s * 0.30, s * 0.50), (s * 0.62, s * 0.84)], fill=W, width=lw, joint="curve")
    for (x, y) in ((0.62, 0.16), (0.62, 0.84)):
        d.ellipse([s * x - lw / 2, s * y - lw / 2, s * x + lw / 2, s * y + lw / 2], fill=W)


def draw_plus(d, s):
    r = s * 0.05
    d.rounded_rectangle([s * 0.45, s * 0.14, s * 0.55, s * 0.86], radius=r, fill=W)
    d.rounded_rectangle([s * 0.14, s * 0.45, s * 0.86, s * 0.55], radius=r, fill=W)


def draw_share(d, s):
    # an open box with an arrow leaving through its top
    lw = int(s * 0.075)
    d.rounded_rectangle([s * 0.20, s * 0.38, s * 0.80, s * 0.92], radius=s * 0.10, outline=W, width=lw)
    d.rectangle([s * 0.38, s * 0.34, s * 0.62, s * 0.48], fill=T)
    d.line([(s * 0.50, s * 0.12), (s * 0.50, s * 0.64)], fill=W, width=lw)
    d.line([(s * 0.34, s * 0.25), (s * 0.50, s * 0.09), (s * 0.66, s * 0.25)], fill=W, width=lw, joint="curve")


def draw_globe(d, s):
    lw = int(s * 0.07)
    a, b = s * 0.12, s * 0.88
    d.ellipse([a, a, b, b], outline=W, width=lw)
    d.ellipse([s * 0.32, a, s * 0.68, b], outline=W, width=lw)
    d.line([(a, s * 0.50), (b, s * 0.50)], fill=W, width=lw)
    d.line([(s * 0.50, a), (s * 0.50, b)], fill=W, width=lw)


def draw_translate(d, s):
    # two speech cards, one over the other, a letter on each
    lw = int(s * 0.065)
    d.rounded_rectangle([s * 0.08, s * 0.12, s * 0.60, s * 0.62], radius=s * 0.11, outline=W, width=lw)
    d.line([(s * 0.23, s * 0.49), (s * 0.34, s * 0.24), (s * 0.45, s * 0.49)], fill=W, width=lw, joint="curve")
    d.line([(s * 0.27, s * 0.42), (s * 0.41, s * 0.42)], fill=W, width=lw)
    d.rounded_rectangle([s * 0.42, s * 0.40, s * 0.94, s * 0.90], radius=s * 0.11, fill=W)
    d.line([(s * 0.54, s * 0.56), (s * 0.82, s * 0.56)], fill=T, width=lw)
    d.line([(s * 0.68, s * 0.49), (s * 0.68, s * 0.56)], fill=T, width=lw)
    d.line([(s * 0.76, s * 0.57), (s * 0.57, s * 0.80)], fill=T, width=lw)
    d.line([(s * 0.60, s * 0.57), (s * 0.79, s * 0.80)], fill=T, width=lw)


icons = {
    "chevron-down.png": draw_chevron_down,
    "chevron-back.png": draw_chevron_back,
    "plus.png": draw_plus,
    "share.png": draw_share,
    "globe.png": draw_globe,
    "translate.png": draw_translate,
    "tab-home.png": draw_home,
    "tab-explore.png": draw_explore,
    "tab-radio.png": draw_radio,
    "tab-library.png": draw_library,
    "tab-settings.png": draw_settings,
    "tab-search.png": draw_search,
    "play.png": draw_play,
    "pause.png": draw_pause,
    "next.png": draw_next,
    "previous.png": draw_previous,
    "star.png": draw_star,
    "star-on.png": draw_star_on,
    "more.png": draw_more,
    "lyrics.png": draw_lyrics,
    "queue.png": draw_queue,
    "shuffle.png": draw_shuffle,
    "repeat.png": draw_repeat,
    "output.png": draw_output,
    "lossless.png": draw_lossless,
}

for fname, fn in icons.items():
    make_icon(fname, fn)
make_module_art()
print(f"Generated {len(icons) + 2} assets in {OUT}")
