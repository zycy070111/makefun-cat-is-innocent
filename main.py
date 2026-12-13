#!/usr/bin/env python3
"""The Cat Is Innocent — one deterministic 1024x1024 frame, stdlib only.

A perfectly composed cat sits primly under a small halo, paws together,
eyes serenely closed. Beside it: a toppled fishbowl, a spreading puddle,
one very surprised goldfish, and a trail of wet pawprints that leads
straight back to the cat's own paw. A single leaf clings to its whisker.
No caption. The cat has nothing to say.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor for smooth edges
W = H = 1024
w, h = W * S, H * S
px = bytearray(w * h * 3)


def C(hexstr):
    return bytes(int(hexstr[i:i + 2], 16) for i in (0, 2, 4))


# palette — bold, high contrast, thumbnail-readable
WALL   = C("f6e7c8")   # warm cream
WALL2  = C("eed9ae")
FLOOR  = C("2e7d74")   # deep teal
FLOOR2 = C("256a62")
RUG    = C("e4572e")   # burnt orange
RUG2   = C("c7431f")
CAT    = C("f4f1ea")   # near-white cat (pops on teal + cream)
CAT_SH = C("ddd5c4")
INK    = C("232323")
PINK   = C("f2a0b5")
GOLD   = C("f7b731")
GLASS  = C("bfe6f2")
WATER  = C("4aa8d8")
WATER2 = C("7cc4e8")
FISH   = C("ff8c1a")
FISH2  = C("e56f00")
LEAF   = C("3f9e4d")
LEAF2  = C("2c7a38")
STRIPE = C("cbbfa5")


def span(y, x0, x1, col):
    if y < 0 or y >= h:
        return
    x0 = max(0, int(x0)); x1 = min(w - 1, int(x1))
    if x1 < x0:
        return
    i = (y * w + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * S), int(y1 * S)):
        span(y, x0 * S, x1 * S, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, col)


def ring(cx, cy, rx, ry, thick, col):
    """Ellipse outline: outer ellipse minus inner, drawn as spans."""
    cx, cy, rx, ry, thick = cx * S, cy * S, rx * S, ry * S, thick * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        ti = (y - cy) / max(1.0, ry - thick)
        if abs(ti) < 1:
            dxi = (rx - thick) * math.sqrt(1 - ti * ti)
            span(y, cx - dx, cx - dxi, col)
            span(y, cx + dxi, cx + dx, col)
        else:
            span(y, cx - dx, cx + dx, col)


def poly(points, col):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col)


def disc(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def line(x0, y0, x1, y1, thick, col):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for i in range(n + 1):
        t = i / n
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, col)


def arc(cx, cy, rx, ry, a0, a1, thick, col):
    n = 140
    prev = None
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, col)
        prev = p


def pawprint(cx, cy, scale, col, angle=0.0):
    ca, sa = math.cos(angle), math.sin(angle)
    def rot(dx, dy):
        return cx + (dx * ca - dy * sa) * scale, cy + (dx * sa + dy * ca) * scale
    x, y = rot(0, 6)
    ellipse(x, y, 13 * scale, 10 * scale, col)          # pad
    for dx, dy in ((-15, -6), (-5, -12), (5, -12), (15, -6)):
        x, y = rot(dx, dy)
        ellipse(x, y, 5.5 * scale, 7.5 * scale, col)    # toes


# ---------------------------------------------------------------- scene
rect(0, 0, W, 640, WALL)
rect(0, 640, W, H, FLOOR)
# floor boards
for i, y in enumerate(range(690, H, 64)):
    rect(0, y, W, y + 5, FLOOR2)
# skirting line
rect(0, 628, W, 644, WALL2)
# picture frame on wall, slightly crooked (more evidence)
poly([(742, 92), (946, 118), (928, 292), (724, 266)], C("8a5a33"))
poly([(762, 114), (924, 136), (910, 270), (744, 248)], C("a8d8ea"))
disc(872, 168, 26, GOLD)                                # sun in picture
poly([(744, 248), (820, 186), (880, 248)], LEAF)        # hills
poly([(820, 252), (884, 200), (910, 270)], LEAF2)

# rug
ellipse(512, 856, 470, 138, RUG)
ellipse(512, 856, 398, 108, RUG2)
ellipse(512, 856, 330, 82, RUG)

# soft shadows
ellipse(372, 898, 215, 40, C("1f5a52"))
ellipse(762, 884, 190, 36, C("1f5a52"))

# ------------------------------------------------- the evidence (right)
# puddle spilling from the bowl toward the cat
ellipse(716, 884, 215, 46, WATER)
ellipse(600, 902, 130, 34, WATER)
ellipse(790, 862, 120, 30, WATER2)
ellipse(648, 878, 60, 16, WATER2)
for bx, by, br in ((560, 928, 13), (880, 916, 17), (922, 886, 10), (520, 888, 9)):
    ellipse(bx, by, br, br * 0.45, WATER)

# toppled fishbowl lying on its side, mouth facing the cat
ellipse(790, 742, 148, 138, GLASS)                      # bowl body
ring(790, 742, 148, 138, 10, C("7fb8cc"))               # glass rim edge
ellipse(790, 790, 128, 84, WATER2)                       # remaining water
ellipse(790, 742, 148, 138, GLASS) if False else None
# redraw glass sheen over water, keep it simple: highlight arc
arc(790, 742, 118, 108, math.radians(150), math.radians(235), 13, C("ffffff"))
# bowl mouth (opening) on the left side, tilted toward viewer-cat
ellipse(664, 706, 34, 74, C("dff3fa"))
ring(664, 706, 34, 74, 9, C("7fb8cc"))
ellipse(664, 706, 22, 58, WATER)
# gravel dots inside bowl
for gx, gy in ((740, 838), (786, 850), (832, 840), (764, 822), (812, 826)):
    disc(gx, gy, 9, C("e8b04b"))

# (goldfish + pawprint trail are drawn later, in the foreground)

# ------------------------------------------------------------ the cat
CX = 360
# tail curling primly around the front (shaded outline so it reads)
arc(CX + 6, 812, 196, 92, math.radians(-8), math.radians(168), 54, CAT_SH)
arc(CX + 6, 812, 196, 92, math.radians(-8), math.radians(168), 44, CAT)
for a in (18, 44, 70):                                  # tail stripes
    r = math.radians(a)
    x, y = CX + 6 + 196 * math.cos(r), 812 + 92 * math.sin(r)
    line(x - 8, y - 18, x + 10, y + 18, 13, STRIPE)
# haunches + body (sitting pear)
ellipse(CX - 128, 790, 92, 118, CAT)
ellipse(CX + 128, 790, 92, 118, CAT)
ellipse(CX, 706, 168, 212, CAT)
ellipse(CX, 742, 118, 158, C("fbf8f1"))                 # chest
# back stripes peeking at the sides
for sx, sy in ((CX - 150, 640), (CX - 160, 706), (CX + 150, 640), (CX + 160, 706)):
    line(sx - 16, sy, sx + 16, sy + 12, 14, STRIPE)
# front legs straight down, paws neatly together — picture of innocence
rect(CX - 62, 720, CX - 8, 884, CAT)
rect(CX + 8, 720, CX + 62, 884, CAT)
line(CX - 62, 736, CX - 62, 878, 7, CAT_SH)
line(CX + 62, 736, CX + 62, 878, 7, CAT_SH)
line(CX, 740, CX, 880, 7, CAT_SH)
ellipse(CX - 36, 892, 40, 20, CAT)
ellipse(CX + 36, 892, 40, 20, CAT)
for tx in (-52, -36, -20, 20, 36, 52):                  # toe beans lines
    line(CX + tx, 880, CX + tx, 898, 5, CAT_SH)
# one front paw is still wet. (The trail ends here.)
ellipse(CX + 36, 896, 34, 15, WATER2)

# ears
poly([(CX - 138, 420), (CX - 158, 262), (CX - 40, 344)], CAT)
poly([(CX + 138, 420), (CX + 158, 262), (CX + 40, 344)], CAT)
poly([(CX - 122, 396), (CX - 134, 300), (CX - 62, 352)], PINK)
poly([(CX + 122, 396), (CX + 134, 300), (CX + 62, 352)], PINK)
# head
ellipse(CX, 452, 168, 148, CAT)
# forehead stripes
for dx in (-52, 0, 52):
    line(CX + dx, 318, CX + dx, 362, 15, STRIPE)
# cheeks
ellipse(CX - 108, 516, 34, 20, PINK)
ellipse(CX + 108, 516, 34, 20, PINK)
# serenely closed eyes — too calm, frankly
arc(CX - 66, 448, 34, 22, math.radians(15), math.radians(165), 10, INK)
arc(CX + 66, 448, 34, 22, math.radians(15), math.radians(165), 10, INK)
# nose + tiny composed mouth
poly([(CX - 14, 496), (CX + 14, 496), (CX, 514)], C("e56b8c"))
arc(CX - 15, 514, 15, 11, math.radians(0), math.radians(150), 6, INK)
arc(CX + 15, 514, 15, 11, math.radians(30), math.radians(180), 6, INK)
# whiskers
for sgn in (-1, 1):
    for dy, tilt in ((-16, -26), (2, -4), (20, 18)):
        line(CX + sgn * 78, 500 + dy, CX + sgn * 196, 500 + dy + tilt, 5, C("b9ac93"))
# a single leaf, clinging to the right whisker. Coincidence, surely.
ellipse(CX + 172, 478, 30, 15, LEAF)
poly([(CX + 146, 490), (CX + 200, 458), (CX + 172, 492)], LEAF)
line(CX + 150, 488, CX + 198, 460, 5, LEAF2)
# halo — worn with total confidence
ring(CX, 238, 104, 30, 15, GOLD)
ring(CX, 238, 104, 30, 6, C("ffd76e"))
for sx, sy in ((CX - 176, 300), (CX + 182, 286), (CX + 150, 176)):
    poly([(sx, sy - 20), (sx + 6, sy - 6), (sx + 20, sy), (sx + 6, sy + 6),
          (sx, sy + 20), (sx - 6, sy + 6), (sx - 20, sy), (sx - 6, sy - 6)], GOLD)

# ------------------------------------------- foreground evidence, again
# wet pawprint trail across the rug: puddle -> ... -> the cat's wet paw
for px_, py_, ang in ((668, 952, -0.9), (588, 972, -1.1),
                      (508, 958, -0.8), (452, 926, -0.6)):
    pawprint(px_, py_, 1.25, C("1d6f9e"), angle=ang)

# the goldfish, flopped out in front of the bowl, deeply unimpressed
ellipse(622, 866, 66, 36, FISH)                         # body
poly([(678, 866), (736, 826), (736, 906)], FISH2)        # tail
poly([(612, 836), (646, 802), (662, 842)], FISH2)        # dorsal fin
arc(596, 866, 28, 32, math.radians(-70), math.radians(70), 6, FISH2)  # gill
disc(582, 852, 12, C("ffffff"))                         # eye
disc(582, 852, 6.5, INK)
arc(560, 884, 13, 10, math.radians(200), math.radians(340), 5, INK)    # mouth
for bx, by, br in ((548, 812, 10), (528, 774, 14), (514, 730, 9)):
    ring(bx, by, br, br, 4, WATER2)                     # bubbles

# ---------------------------------------------------------------- output
def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = ((y * S) * w + x * S) * 3
            j = (y * W + x) * 3
            for ch in range(3):
                out[j + ch] = (px[i + ch] + px[i + 3 + ch] +
                               px[i + w * 3 + ch] + px[i + w * 3 + 3 + ch]) // 4
    return out


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def write_png(path, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample())


if __name__ == "__main__":
    main()
