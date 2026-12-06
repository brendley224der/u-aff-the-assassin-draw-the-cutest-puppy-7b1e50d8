#!/usr/bin/env python3
"""Draw the Cutest Puppy.

Pure-stdlib program: rasterizes a cartoon puppy (big head, floppy ears,
oversized glossy eyes, pink nose, tongue out, red bow) with a small
scanline renderer at 2x supersampling, then writes /output/entry.png
using a hand-rolled PNG encoder (zlib + struct only).

No network, no extra files, no third-party modules.
"""

import math
import os
import struct
import zlib

OUT = "/output/entry.png"
SIZE = 1024          # output image is SIZE x SIZE
SS = 2               # supersampling factor
W = SIZE * SS
H = SIZE * SS

buf = bytearray(W * H * 3)


def _clip(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def fill_row(y, x0, x1, rgb):
    """Fill pixels x0..x1 (inclusive, supersampled coords) on row y."""
    if y < 0 or y >= H:
        return
    x0 = _clip(x0, 0, W - 1)
    x1 = _clip(x1, 0, W - 1)
    if x1 < x0:
        return
    r, g, b = rgb
    row = bytearray((x1 - x0 + 1) * 3)
    row[0::3] = bytes([r]) * (x1 - x0 + 1)
    row[1::3] = bytes([g]) * (x1 - x0 + 1)
    row[2::3] = bytes([b]) * (x1 - x0 + 1)
    start = (y * W + x0) * 3
    buf[start:start + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    """Filled ellipse, centre/radii in 1024-space coords, optional rotation (deg)."""
    cx *= SS
    cy *= SS
    rx *= SS
    ry *= SS
    th = math.radians(rot)
    co, si = math.cos(th), math.sin(th)
    inv_rx2 = 1.0 / (rx * rx)
    inv_ry2 = 1.0 / (ry * ry)
    a = co * co * inv_rx2 + si * si * inv_ry2
    y0 = max(0, int(cy - ry - 1))
    y1 = min(H - 1, int(cy + ry + 1))
    for y in range(y0, y1 + 1):
        dy = y - cy
        b = 2.0 * co * si * dy * (inv_rx2 - inv_ry2)
        c = (si * dy) ** 2 * inv_rx2 + (co * dy) ** 2 * inv_ry2 - 1.0
        disc = b * b - 4.0 * a * c
        if disc < 0:
            continue
        sq = math.sqrt(disc)
        u0 = (-b - sq) / (2.0 * a)
        u1 = (-b + sq) / (2.0 * a)
        fill_row(y, int(cx + u0), int(cx + u1), rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def polygon(points, rgb):
    """Filled polygon, points in 1024-space coords."""
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y0 = max(0, int(min(ys)))
    y1 = min(H - 1, int(max(ys)))
    n = len(pts)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        if len(xs) < 2:
            continue
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            fill_row(y, int(xs[i]), int(xs[i + 1]), rgb)


def arc_dots(cx, cy, r, a0, a1, dot_r, rgb, step=4.0):
    """Draw a thick arc as a chain of small filled circles (angles in degrees)."""
    a = a0
    while a <= a1:
        t = math.radians(a)
        circle(cx + r * math.cos(t), cy + r * math.sin(t), dot_r, rgb)
        a += step


def line_dots(x0, y0, x1, y1, dot_r, rgb):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / (dot_r * 0.8)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, dot_r, rgb)


def heart(cx, cy, s, rgb):
    """Small heart centred at (cx, cy), size s (1024-space)."""
    circle(cx - s * 0.32, cy - s * 0.18, s * 0.36, rgb)
    circle(cx + s * 0.32, cy - s * 0.18, s * 0.36, rgb)
    polygon([(cx - s * 0.66, cy - s * 0.05), (cx + s * 0.66, cy - s * 0.05),
             (cx, cy + s * 0.72)], rgb)


def sparkle(cx, cy, s, rgb):
    polygon([(cx, cy - s), (cx + s * 0.22, cy - s * 0.22), (cx + s, cy),
             (cx + s * 0.22, cy + s * 0.22), (cx, cy + s),
             (cx - s * 0.22, cy + s * 0.22), (cx - s, cy),
             (cx - s * 0.22, cy - s * 0.22)], rgb)


def paw_print(cx, cy, s, rgb):
    ellipse(cx, cy + s * 0.28, s * 0.42, s * 0.32, rgb)
    for dx, dy in ((-0.42, -0.28), (0.0, -0.42), (0.42, -0.28)):
        ellipse(cx + dx * s, cy + dy * s, s * 0.16, s * 0.20, rgb)


def blend(fg, bg, alpha):
    return tuple(round(fg[i] * alpha + bg[i] * (1.0 - alpha)) for i in range(3))


# ---- palette -------------------------------------------------------------
SKY_TOP = (255, 214, 178)
SKY_BOT = (255, 243, 226)
CLOUD = (255, 255, 255)
GRASS = (178, 222, 158)
GRASS_DARK = (148, 205, 130)
FUR = (239, 178, 107)        # golden puppy fur
FUR_DARK = (201, 138, 75)    # floppy ears
FUR_LIGHT = (247, 203, 145)  # forehead tuft / highlights
INNER_EAR = (232, 168, 124)
CREAM = (255, 246, 232)      # muzzle, paws, belly
EYE = (43, 29, 18)
SHINE = (255, 255, 255)
NOSE = (201, 79, 99)
TONGUE = (247, 143, 160)
TONGUE_LINE = (214, 96, 118)
BOW = (232, 93, 107)
BOW_DARK = (198, 62, 78)
BLUSH = blend((242, 160, 168), FUR, 0.55)
MOUTH = (90, 52, 32)
SHADOW = blend((120, 82, 52), SKY_BOT, 0.25)
FLOWER_PINK = (244, 164, 190)
FLOWER_YELLOW = (252, 214, 112)


def draw():
    # ---- sky: vertical gradient -------------------------------------------
    for y in range(H):
        t = y / (H - 1)
        rgb = tuple(round(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                    for i in range(3))
        row = bytearray(W * 3)
        row[0::3] = bytes([rgb[0]]) * W
        row[1::3] = bytes([rgb[1]]) * W
        row[2::3] = bytes([rgb[2]]) * W
        buf[y * W * 3:(y + 1) * W * 3] = row

    # ---- soft clouds --------------------------------------------------------
    for cx, cy, s in ((170, 150, 90), (860, 120, 80), (920, 260, 55),
                      (110, 300, 55), (790, 210, 45)):
        ellipse(cx, cy, s, s * 0.42, CLOUD)
        ellipse(cx - s * 0.5, cy + s * 0.08, s * 0.5, s * 0.32, CLOUD)
        ellipse(cx + s * 0.5, cy + s * 0.08, s * 0.5, s * 0.32, CLOUD)

    # ---- floating hearts + sparkles ----------------------------------------
    heart(185, 420, 34, FLOWER_PINK)
    heart(845, 430, 28, FLOWER_PINK)
    sparkle(150, 620, 16, FLOWER_YELLOW)
    sparkle(880, 600, 14, FLOWER_YELLOW)
    sparkle(915, 170, 12, FLOWER_YELLOW)
    paw_print(140, 830, 34, blend((214, 164, 120), SKY_BOT, 0.45))
    paw_print(895, 850, 30, blend((214, 164, 120), SKY_BOT, 0.45))

    # ---- soft ground shadow --------------------------------------------------
    ellipse(512, 985, 310, 34, SHADOW)

    # ---- grass strip with scalloped top --------------------------------------
    for x in range(0, SIZE + 1, 46):
        circle(x, 918, 26, GRASS)
    for y in range(918 * SS, H):
        fill_row(y, 0, W - 1, GRASS)
    # grass blades
    for cx in (90, 210, 330, 700, 830, 950):
        polygon([(cx - 12, 1024), (cx, 968), (cx + 12, 1024)], GRASS_DARK)
    # tiny flowers on the grass
    for cx, cy, col in ((150, 965, FLOWER_PINK), (880, 960, FLOWER_PINK),
                        (70, 990, FLOWER_YELLOW), (960, 990, FLOWER_YELLOW)):
        for dx, dy in ((-9, 0), (9, 0), (0, -9), (0, 9)):
            circle(cx + dx, cy + dy, 7, col)
        circle(cx, cy, 6, (255, 255, 255))

    # ---- body -----------------------------------------------------------------
    ellipse(512, 905, 280, 185, FUR)
    ellipse(512, 940, 160, 100, CREAM)  # belly patch

    # ---- floppy ears (behind head) --------------------------------------------
    ellipse(296, 505, 88, 185, FUR_DARK, rot=24)
    ellipse(728, 505, 88, 185, FUR_DARK, rot=-24)
    ellipse(310, 520, 52, 130, INNER_EAR, rot=24)
    ellipse(714, 520, 52, 130, INNER_EAR, rot=-24)

    # ---- head -------------------------------------------------------------------
    circle(512, 470, 255, FUR)
    # forehead tuft
    ellipse(468, 232, 34, 52, FUR_LIGHT, rot=-18)
    ellipse(512, 218, 36, 58, FUR_LIGHT)
    ellipse(556, 232, 34, 52, FUR_LIGHT, rot=18)

    # ---- muzzle -------------------------------------------------------------------
    ellipse(512, 585, 168, 108, CREAM)

    # ---- tongue (peeking out under the mouth) --------------------------------------
    ellipse(512, 655, 46, 58, TONGUE)
    line_dots(512, 622, 512, 688, 4, TONGUE_LINE)

    # ---- nose -----------------------------------------------------------------------
    polygon([(462, 522), (562, 522), (548, 566), (512, 580), (476, 566)], NOSE)
    ellipse(512, 540, 50, 30, NOSE)
    ellipse(494, 530, 16, 9, SHINE)
    # philtrum + mouth
    line_dots(512, 580, 512, 606, 5, MOUTH)
    arc_dots(487, 606, 30, 15, 165, 5, MOUTH)
    arc_dots(537, 606, 30, 15, 165, 5, MOUTH)

    # ---- eyes: big, glossy, oversized ----------------------------------------------
    for ex in (415, 609):
        circle(ex, 430, 54, EYE)
        circle(ex - 16, 412, 19, SHINE)
        circle(ex + 14, 448, 8, SHINE)
        # upper lash fringe
        arc_dots(ex, 430, 56, 200, 340, 5, EYE)
    # eyebrows
    arc_dots(415, 372, 46, 205, 335, 6, FUR_DARK)
    arc_dots(609, 372, 46, 205, 335, 6, FUR_DARK)

    # ---- blush + whisker dots -------------------------------------------------------
    ellipse(332, 545, 44, 27, BLUSH)
    ellipse(692, 545, 44, 27, BLUSH)
    for wx in (392, 420, 448):
        circle(wx, 600, 4, (150, 100, 60))
    for wx in (576, 604, 632):
        circle(wx, 600, 4, (150, 100, 60))

    # ---- red bow where the right ear meets the head ------------------------------
    ellipse(713, 392, 32, 19, BOW, rot=-28)
    ellipse(777, 392, 32, 19, BOW, rot=28)
    circle(745, 392, 15, BOW_DARK)
    circle(739, 386, 5, SHINE)

    # ---- front paws (outlined so they read against the belly) ----------------------
    for px in (395, 629):
        ellipse(px, 922, 106, 70, (214, 164, 110))
        ellipse(px, 922, 98, 62, CREAM)
        line_dots(px - 26, 904, px - 26, 949, 4, (200, 160, 120))
        line_dots(px + 26, 904, px + 26, 949, 4, (200, 160, 120))


def downsample():
    """Average each 2x2 supersampled block into one output pixel."""
    out = bytearray(SIZE * SIZE * 3)
    for oy in range(SIZE):
        src0 = (oy * 2) * W * 3
        src1 = (oy * 2 + 1) * W * 3
        dst = oy * SIZE * 3
        for ox in range(SIZE):
            i0 = src0 + ox * 6
            i1 = src1 + ox * 6
            o = dst + ox * 3
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
    return out


def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(rgb, path):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)  # filter: None
        raw += rgb[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rgb = downsample()
    n = write_png(rgb, OUT)
    print(f"wrote {OUT} ({n} bytes, {SIZE}x{SIZE})")


if __name__ == "__main__":
    main()
