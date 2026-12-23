#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Pure-stdlib renderer: draws one square picture (1024x1024 PNG) of an
orange tabby sitting calmly beside a freshly toppled coffee mug,
wearing an expression of total, wide-eyed innocence.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor for antialiasing
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = color
        else:
            buf[i] = int(buf[i] * (1 - alpha) + color[0] * alpha)
            buf[i + 1] = int(buf[i + 1] * (1 - alpha) + color[1] * alpha)
            buf[i + 2] = int(buf[i + 2] * (1 - alpha) + color[2] * alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def polygon(pts, color, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                blend(x, y, color, alpha)


def capsule(x1, y1, x2, y2, r, color, alpha=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS * 0.6))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color, alpha)


def polyline(pts, r, color, alpha=1.0):
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], r, color, alpha)


def bezier(p0, p1, p2, p3, r, color, alpha=1.0):
    pts = []
    for i in range(41):
        t = i / 40
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    polyline(pts, r, color, alpha)


def rect(x1, y1, x2, y2, color, alpha=1.0):
    polygon([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], color, alpha)


def rrect(x1, y1, x2, y2, r, color, alpha=1.0):
    rect(x1 + r, y1, x2 - r, y2, color, alpha)
    rect(x1, y1 + r, x2, y2 - r, color, alpha)
    for cx, cy in [(x1 + r, y1 + r), (x2 - r, y1 + r), (x1 + r, y2 - r), (x2 - r, y2 - r)]:
        circle(cx, cy, r, color, alpha)


# palette
CREAM = (255, 243, 222)
WALL_TOP = (253, 231, 196)
WALL_BOT = (246, 205, 158)
WOOD = (166, 106, 62)
WOOD_D = (133, 80, 44)
WOOD_L = (192, 132, 82)
FUR = (240, 150, 62)
FUR_D = (205, 108, 38)
FUR_L = (252, 183, 105)
BELLY = (255, 238, 214)
PINK = (244, 140, 150)
NOSE = (232, 105, 120)
INK = (58, 36, 26)
COFFEE = (74, 42, 24)
COFFEE_L = (112, 70, 40)
MUG = (198, 52, 52)
MUG_D = (158, 36, 40)
MUG_L = (226, 92, 84)
GREEN = (74, 160, 96)
WHITE = (255, 255, 255)


def background():
    for y in range(CH):
        t = y / CH
        c = tuple(int(WALL_TOP[i] * (1 - t) + WALL_BOT[i] * t) for i in range(3))
        row = bytes(c) * CW
        buf[y * CW * 3:(y + 1) * CW * 3] = row
    # window, upper left, morning light
    rrect(70, 64, 330, 380, 18, (255, 250, 235))
    rrect(90, 84, 310, 360, 12, (196, 226, 240))
    circle(150, 150, 34, (255, 214, 110))          # sun
    ellipse(240, 150, 52, 20, WHITE, 0.9)           # clouds
    ellipse(275, 138, 36, 16, WHITE, 0.9)
    ellipse(150, 300, 70, 26, (168, 205, 150))      # distant hill
    ellipse(270, 315, 80, 30, (146, 192, 132))
    rect(192, 84, 208, 360, (255, 250, 235))
    rect(90, 214, 310, 230, (255, 250, 235))
    # picture frame, upper right
    rrect(700, 70, 950, 280, 10, (120, 76, 44))
    rrect(718, 88, 932, 262, 6, (250, 240, 220))
    circle(825, 150, 34, (246, 196, 92))            # little fish portrait
    polygon([(855, 150), (895, 122), (895, 178)], (246, 196, 92))
    circle(812, 140, 5, INK)
    ellipse(825, 225, 60, 10, (180, 210, 225))
    # sunbeam
    polygon([(330, 120), (330, 380), (760, 720), (430, 720)], (255, 240, 190), 0.18)
    # table
    rect(0, 700, 1024, 1024, WOOD)
    rect(0, 700, 1024, 716, WOOD_L)
    for yy in (782, 862, 942):
        rect(0, yy, 1024, yy + 5, WOOD_D, 0.55)
    for i in range(26):  # grain
        y = 724 + i * 12
        x0 = (i * 173) % 900
        capsule(x0, y, x0 + 90 + (i * 37) % 80, y, 1.6, WOOD_D, 0.28)


def spill_and_mug():
    # soft shadows
    ellipse(790, 918, 250, 42, (90, 50, 26), 0.35)
    # coffee puddle: layered irregular blobs spreading toward viewer
    ellipse(760, 902, 238, 52, COFFEE)
    ellipse(640, 880, 120, 34, COFFEE)
    ellipse(895, 884, 110, 30, COFFEE)
    ellipse(735, 928, 170, 34, COFFEE)
    ellipse(560, 906, 62, 18, COFFEE)
    ellipse(950, 916, 56, 16, COFFEE)
    ellipse(760, 898, 190, 38, COFFEE_L, 0.55)
    ellipse(700, 890, 90, 16, (150, 102, 62), 0.5)   # sheen
    # drips running off toward the edge
    capsule(880, 930, 905, 972, 9, COFFEE)
    circle(907, 978, 11, COFFEE)
    capsule(620, 932, 606, 966, 7, COFFEE)
    circle(604, 972, 9, COFFEE)
    # droplets
    for cx, cy, r in [(512, 872, 9), (545, 838, 6), (985, 862, 8),
                      (1002, 900, 6), (488, 912, 7), (700, 962, 6)]:
        circle(cx, cy, r, COFFEE)
    # stream from mug mouth into puddle
    bezier((688, 812), (660, 845), (655, 862), (668, 888), 10, COFFEE)
    bezier((700, 820), (682, 850), (682, 868), (692, 890), 6, COFFEE_L)
    # splash crowns
    for dx, dy in [(-26, -22), (0, -32), (26, -22)]:
        capsule(678, 892, 678 + dx, 892 + dy, 4, COFFEE)
        circle(678 + dx, 890 + dy, 6, COFFEE)
    # ---- the mug, on its side, mouth facing the cat ----
    # handle (behind body, sticking up-right)
    bezier((862, 742), (946, 700), (972, 786), (898, 826), 17, MUG_D)
    bezier((862, 742), (946, 700), (972, 786), (898, 826), 11, MUG)
    # body: tapered cylinder lying down
    polygon([(690, 742), (888, 716), (906, 852), (700, 884)], MUG)
    polygon([(690, 742), (888, 716), (896, 772), (694, 800)], MUG_L, 0.65)
    polygon([(700, 852), (902, 824), (906, 852), (700, 884)], MUG_D, 0.7)
    # cream stripe with a tiny paw print
    polygon([(770, 731), (806, 727), (816, 866), (782, 870)], CREAM)
    ellipse(798, 806, 13, 16, MUG)
    for dx, dy in [(-16, -20), (-6, -27), (6, -27), (16, -20)]:
        ellipse(798 + dx, 806 + dy, 6, 8, MUG)
    # base rim (right end)
    ellipse(897, 784, 20, 69, MUG_D)
    ellipse(900, 784, 13, 58, (176, 44, 48))
    # mouth (left end): rim + dark coffee still inside
    ellipse(695, 813, 26, 72, CREAM)
    ellipse(693, 813, 19, 62, COFFEE)
    ellipse(690, 838, 13, 34, COFFEE_L, 0.8)
    ellipse(688, 782, 8, 20, (140, 92, 54), 0.7)
    # steam curls rising from the spill, clear of the mug body
    for x0, ph in [(598, 0), (648, 2)]:
        pts = [(x0 + 13 * math.sin((i / 30) * 4.2 + ph), 868 - i * 3.2)
               for i in range(31)]
        polyline(pts, 4.5, WHITE, 0.45)


def cat():
    ellipse(400, 896, 235, 40, (90, 50, 26), 0.35)   # shadow
    # tail curled around the right side, tip pointing at the spill
    bezier((560, 800), (680, 850), (660, 905), (545, 900), 34, FUR)
    bezier((560, 800), (680, 850), (660, 905), (545, 900), 34, FUR_D, 0.0)
    for t in (0.55, 0.72, 0.88):  # tail stripes
        x = 560 + (545 - 560) * t + 130 * math.sin(t * math.pi)
        y = 800 + 100 * t
        capsule(x - 8, y - 26, x + 10, y + 24, 9, FUR_D, 0.8)
    ellipse(548, 898, 30, 24, BELLY)                  # pale tail tip
    # haunches + body (sitting pear)
    ellipse(268, 790, 105, 120, FUR)
    ellipse(532, 790, 105, 120, FUR)
    ellipse(400, 660, 185, 225, FUR)
    ellipse(400, 700, 118, 168, BELLY)                # chest/belly
    # body stripes on the flanks
    for yy in (600, 660, 720):
        capsule(238, yy, 292, yy + 14, 10, FUR_D, 0.75)
        capsule(562, yy, 508, yy + 14, 10, FUR_D, 0.75)
    # front legs, neatly together — paws nowhere near the mug
    capsule(352, 740, 348, 856, 34, FUR)
    capsule(448, 740, 452, 856, 34, FUR)
    capsule(352, 740, 348, 856, 34, FUR_L, 0.25)
    ellipse(346, 872, 46, 26, BELLY)                  # paws
    ellipse(454, 872, 46, 26, BELLY)
    for px in (346, 454):
        for dx in (-16, 0, 16):
            capsule(px + dx, 856, px + dx, 880, 3, FUR_D, 0.7)
    # haunch paws peeking out
    ellipse(232, 884, 52, 24, FUR_L)
    ellipse(568, 884, 52, 24, FUR_L)
    # tail swept around the front, tip stopping just short of the spill
    bezier((596, 826), (676, 872), (672, 918), (584, 922), 27, FUR)
    for tx, ty in [(648, 884), (640, 908)]:
        capsule(tx - 16, ty - 14, tx + 14, ty + 12, 8, FUR_D, 0.8)
    ellipse(580, 922, 26, 20, BELLY)
    # ---- head ----
    # ears
    polygon([(262, 300), (252, 128), (392, 218)], FUR)
    polygon([(538, 300), (548, 128), (408, 218)], FUR)
    polygon([(282, 272), (276, 168), (364, 224)], PINK)
    polygon([(518, 272), (524, 168), (436, 224)], PINK)
    circle(400, 372, 178, FUR)
    ellipse(400, 300, 150, 110, FUR_L, 0.35)          # forehead light
    # forehead tabby stripes
    for dx, ln in [(-52, 44), (0, 56), (52, 44)]:
        capsule(400 + dx, 212, 400 + dx, 212 + ln, 9, FUR_D, 0.85)
    for s in (-1, 1):                                  # cheek stripes
        capsule(400 + s * 150, 400, 400 + s * 104, 412, 8, FUR_D, 0.7)
        capsule(400 + s * 146, 448, 400 + s * 102, 452, 8, FUR_D, 0.7)
    # muzzle
    ellipse(400, 468, 96, 62, BELLY)
    ellipse(352, 452, 52, 40, BELLY)
    ellipse(448, 452, 52, 40, BELLY)
    # blush
    ellipse(292, 452, 30, 16, PINK, 0.45)
    ellipse(508, 452, 30, 16, PINK, 0.45)
    # ---- the innocent eyes: huge, round, looking up at you ----
    for cx in (330, 470):
        circle(cx, 368, 47, WHITE)
        circle(cx, 362, 31, GREEN)
        circle(cx, 360, 17, INK)
        circle(cx - 11, 348, 9, WHITE)                # main sparkle
        circle(cx + 12, 374, 5, WHITE, 0.9)
        # upper lid line, raised in surprise
        pts = [(cx + 47 * math.cos(a), 368 + 47 * math.sin(a))
               for a in [math.radians(d) for d in range(195, 346, 6)]]
        polyline(pts, 5, INK, 0.85)
    # raised brows — who, me?
    bezier((282, 302), (312, 282), (352, 282), (378, 300), 6, FUR_D)
    bezier((518, 302), (488, 282), (448, 282), (422, 300), 6, FUR_D)
    # nose + tiny 'w' mouth
    polygon([(382, 438), (418, 438), (400, 460)], NOSE)
    bezier((400, 460), (392, 478), (372, 482), (358, 470), 5, INK)
    bezier((400, 460), (408, 478), (428, 482), (442, 470), 5, INK)
    # whiskers
    for s in (-1, 1):
        for dy, tilt in [(-14, -16), (2, 0), (18, 16)]:
            bezier((400 + s * 62, 452 + dy), (400 + s * 140, 448 + dy + tilt // 2),
                   (400 + s * 205, 446 + dy + tilt), (400 + s * 248, 444 + dy + tilt * 2),
                   3, WHITE, 0.85)
    # one single coffee droplet on the cheek — the only evidence
    circle(512, 486, 7, COFFEE)
    capsule(512, 486, 516, 502, 3.5, COFFEE)


FONT = {
    "I": ["111", "010", "010", "010", "111"],
    "W": ["10001", "10001", "10001", "10101", "01010"],
    "A": ["01110", "10001", "11111", "10001", "10001"],
    "S": ["01111", "10000", "01110", "00001", "11110"],
    "N": ["10001", "11001", "10101", "10011", "10001"],
    "O": ["01110", "10001", "10001", "10001", "01110"],
    "H": ["10001", "10001", "11111", "10001", "10001"],
    "E": ["11111", "10000", "11110", "10000", "11111"],
    "R": ["11110", "10001", "11110", "10100", "10010"],
    "T": ["11111", "00100", "00100", "00100", "00100"],
    ".": ["0", "0", "0", "0", "1"],
    " ": ["000", "000", "000", "000", "000"],
}


def caption():
    text = "I WAS NOWHERE NEAR IT."
    scale = 7
    widths = [len(FONT[ch][0]) * scale for ch in text]
    total = sum(widths) + (len(text) - 1) * scale
    # dark banner across the table front
    rect(0, 946, 1024, 1024, (62, 38, 24), 0.92)
    rect(0, 946, 1024, 952, (255, 214, 140), 0.8)
    x = (1024 - total) // 2
    y = 962
    for ch, w in zip(text, widths):
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    rect(x + c * scale, y + r * scale,
                         x + (c + 1) * scale - 1, y + (r + 1) * scale - 1,
                         (255, 236, 200))
        x += w + scale


def write_png(path):
    # box-downsample SS x SS -> 1024x1024
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    background()
    spill_and_mug()
    cat()
    caption()
    out_dir = "/output" if os.path.isdir("/output") else "."
    size = write_png(os.path.join(out_dir, "entry.png"))
    print(f"wrote entry.png ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
