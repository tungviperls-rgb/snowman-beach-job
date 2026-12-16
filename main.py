#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

A deterministic, stdlib-only PNG rasterizer. The scene is drawn at 2x
(2048x2048) with hand-written shape primitives, box-downsampled to
1024x1024, and encoded as a PNG with zlib + struct. No randomness,
no clock, no network: two runs produce identical bytes.
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = 1024 * S
H = 1024 * S
buf = bytearray(W * H * 3)

# ---------------------------------------------------------------- palette
NAVY = (23, 52, 84)
WHITE = (255, 255, 255)
SNOW = (252, 254, 255)
SNOW_SHADE = (196, 228, 248)
SNOW_DEEP = (150, 200, 238)
RED = (238, 64, 78)
CORAL = (255, 122, 102)
PINK = (255, 150, 178)
CHEEK = (255, 170, 180)
ORANGE = (255, 140, 40)
YELLOW = (255, 205, 45)
CREAM = (255, 243, 214)
TEAL = (0, 168, 168)
TEAL_DARK = (0, 128, 140)
MINT = (140, 230, 190)
BROWN = (122, 74, 42)
WAFFLE = (222, 160, 90)
WAFFLE_DARK = (180, 118, 58)
WATER = (110, 205, 245)
SAND_SHADOW = (233, 178, 98)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ------------------------------------------------------------- primitives
def span(y, x0, x1, color):
    """Fill one horizontal run on row y (supersampled coords)."""
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x, y, w, h, color):
    x0, y0 = int(x * S), int(y * S)
    x1, y1 = int((x + w) * S) - 1, int((y + h) * S) - 1
    for yy in range(y0, y1 + 1):
        span(yy, x0, x1, color)


def gradient(y0, y1, c_top, c_bot, x0=0, x1=1024):
    steps = int(y1 - y0)
    for i in range(steps + 1):
        rect(x0, y0 + i, x1 - x0, 1.05, lerp(c_top, c_bot, i / max(1, steps)))


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    y_lo, y_hi = int(cy - ry), int(cy + ry)
    for y in range(y_lo, y_hi + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, int(cx - dx), int(cx + dx), color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def ellipse_o(cx, cy, rx, ry, color, w=6, outline=NAVY):
    ellipse(cx, cy, rx, ry, outline)
    ellipse(cx, cy, rx - w, ry - w, color)


def circle_o(cx, cy, r, color, w=6, outline=NAVY):
    ellipse_o(cx, cy, r, r, color, w, outline)


def polygon(points, color):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y_lo, y_hi = int(min(ys)), int(max(ys))
    n = len(pts)
    for y in range(y_lo, y_hi + 1):
        nodes = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(nodes[i]), int(nodes[i + 1]), color)


def line(x1, y1, x2, y2, w, color):
    """Thick capsule line."""
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * w / 2, dx / length * w / 2
    polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
              (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    circle(x1, y1, w / 2, color)
    circle(x2, y2, w / 2, color)


def polyline(points, w, color, closed=False):
    seq = list(points) + ([points[0]] if closed else [])
    for a, b in zip(seq, seq[1:]):
        line(a[0], a[1], b[0], b[1], w, color)


def arc_pts(cx, cy, rx, ry, a0, a1, steps=40):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
             cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
            for i in range(steps + 1)]


def arc(cx, cy, rx, ry, a0, a1, w, color):
    polyline(arc_pts(cx, cy, rx, ry, a0, a1), w, color)


def rounded_rect(x, y, w, h, r, color):
    rect(x + r, y, w - 2 * r, h, color)
    rect(x, y + r, w, h - 2 * r, color)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, color)


def rounded_rect_o(x, y, w, h, r, color, lw=6, outline=NAVY):
    rounded_rect(x, y, w, h, r, outline)
    rounded_rect(x + lw, y + lw, w - 2 * lw, h - 2 * lw, max(2, r - lw), color)


def teardrop(cx, cy, size, color, outline=None):
    """Water drop: point at top, round bottom, centred near (cx, cy)."""
    pts = []
    for i in range(33):
        t = i / 32 * 2 * math.pi
        # parametric drop curve
        px = math.sin(t) * (math.sin(t / 2) ** 3)
        py = -math.cos(t)
        pts.append((cx + px * size * 0.72, cy + py * size * 0.62))
    if outline:
        big = [(cx + (x - cx) * 1.22, cy + (y - cy) * 1.16) for x, y in pts]
        polygon(big, outline)
    polygon(pts, color)
    circle(cx - size * 0.18, cy + size * 0.22, size * 0.13, WHITE)


def star(cx, cy, r_out, r_in, color, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    polygon([(cx + (x - cx) * 1.14, cy + (y - cy) * 1.14) for x, y in pts], NAVY)
    polygon(pts, color)


def cloud(cx, cy, scale=1.0):
    for dx, dy, rx, ry in ((-70, 12, 62, 34), (0, -14, 78, 46),
                           (72, 10, 60, 32), (0, 16, 92, 32)):
        ellipse(cx + dx * scale, cy + dy * scale, rx * scale, ry * scale, WHITE)
    ellipse(cx, cy + 26 * scale, 88 * scale, 20 * scale, (214, 240, 252))


def flower(cx, cy, r, petal):
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        circle(cx + r * 0.75 * math.cos(a), cy + r * 0.75 * math.sin(a),
               r * 0.62, petal)
    circle(cx, cy, r * 0.45, YELLOW)


# ------------------------------------------------------------------ scene
def draw():
    # sky, sea, sand
    gradient(0, 445, (34, 166, 245), (186, 242, 255))
    gradient(430, 628, (0, 188, 205), (0, 128, 190))
    gradient(600, 1024, (255, 228, 164), (246, 193, 106))
    rect(0, 598, 1024, 34, (255, 238, 196))          # wet sand sheen
    for x in range(-20, 1060, 56):                    # foam scallops
        ellipse(x, 606, 34, 13, WHITE)
    rect(0, 596, 1024, 8, WHITE)

    # sun with a smug face, top-left, beating down
    for i in range(12):
        a = i * math.pi / 6 + 0.26
        line(128 + 108 * math.cos(a), 128 + 108 * math.sin(a),
             128 + 162 * math.cos(a), 128 + 162 * math.sin(a), 17, YELLOW)
    circle_o(128, 128, 94, (255, 214, 64), 6, (240, 170, 30))
    circle(104, 102, 58, (255, 228, 110))
    arc(96, 122, 17, 14, math.pi * 1.08, math.pi * 1.92, 7, NAVY)
    arc(162, 122, 17, 14, math.pi * 1.08, math.pi * 1.92, 7, NAVY)
    arc(129, 138, 26, 20, math.pi * 0.15, math.pi * 0.85, 7, NAVY)
    ellipse(78, 148, 15, 10, (255, 176, 92))
    ellipse(182, 148, 15, 10, (255, 176, 92))

    cloud(395, 105, 0.92)
    cloud(745, 78, 0.72)
    cloud(945, 185, 0.55)
    for bx, by in ((520, 175), (590, 140), (300, 205)):   # gulls
        arc(bx - 20, by, 20, 13, math.pi * 1.15, math.pi * 1.95, 5, NAVY)
        arc(bx + 20, by, 20, 13, math.pi * 1.05, math.pi * 1.85, 5, NAVY)

    # sea sparkle + wave arcs
    for i in range(26):
        x = (i * 173 + 60) % 1000 + 12
        y = 452 + (i * 67) % 150
        if 180 < x < 560 and y > 500:
            continue
        arc(x, y, 26, 10, math.pi * 1.1, math.pi * 1.9, 5, (190, 245, 255))
    for i in range(18):
        x = (i * 211 + 90) % 980 + 20
        y = 445 + (i * 53) % 160
        line(x - 9, y, x + 9, y, 4, WHITE)
        line(x, y - 9, x, y + 9, 4, WHITE)

    # little sailboat, far right on the sea
    line(872, 462, 872, 537, 6, BROWN)
    polygon([(878, 470), (878, 532), (928, 532)], WHITE)
    polyline([(878, 470), (878, 532), (928, 532)], 4, NAVY, closed=True)
    polygon([(866, 484), (866, 532), (826, 532)], CORAL)
    polyline([(866, 484), (866, 532), (826, 532)], 4, NAVY, closed=True)
    polygon([(818, 537), (938, 537), (916, 567), (840, 567)], RED)
    polyline([(818, 537), (938, 537), (916, 567), (840, 567)], 5, NAVY, closed=True)

    # sand speckles (deterministic scatter)
    for i in range(240):
        x = (i * 137 + 41) % 1024
        y = 640 + (i * 89 + 17) % 375
        ellipse(x, y, 5, 2.6, SAND_SHADOW if i % 3 else (255, 242, 205))

    # striped deck chair, far left
    polyline([(52, 700), (118, 640), (150, 712), (86, 772)], 9, BROWN)
    chair = [(60, 696), (120, 640), (146, 706), (90, 762)]
    polygon(chair, WHITE)
    for t in (0.18, 0.42, 0.66):
        p1 = (60 + 60 * t, 696 - 56 * t)
        p2 = (90 + 56 * t, 762 - 56 * t)
        line(p1[0], p1[1], p2[0], p2[1], 13, TEAL)
    polyline(chair, 5, NAVY, closed=True)
    line(66, 760, 52, 800, 8, BROWN)
    line(140, 712, 156, 752, 8, BROWN)

    # beach ball
    circle(148, 862, 52, NAVY)
    for i, col in enumerate((RED, WHITE, YELLOW, WHITE, TEAL, WHITE)):
        a0 = i * math.pi / 3 + 0.5
        pts = [(148, 862)] + arc_pts(148, 862, 47, 47, a0, a0 + math.pi / 3, 12)
        polygon(pts, col)
    circle(148, 862, 11, WHITE)
    arc(148, 862, 47, 47, 0, 2 * math.pi, 5, NAVY)

    # ---------------- cart umbrella (behind cart, right side)
    line(802, 372, 802, 660, 11, NAVY)
    for i in range(9):                                # scalloped rim
        x = 612 + i * 47.5
        circle_o(x, 402, 27, RED if i % 2 == 0 else WHITE, 5)
    dome = arc_pts(802, 402, 212, 128, math.pi, 2 * math.pi, 48)
    polygon(dome + [(1014, 402), (590, 402)], RED)
    for i in range(8):                                # white stripes
        if i % 2 == 1:
            a0 = math.pi + i * math.pi / 8
            pts = [(802, 402)] + arc_pts(802, 402, 212, 128, a0, a0 + math.pi / 8, 10)
            polygon(pts, WHITE)
    arc(802, 402, 212, 128, math.pi, 2 * math.pi, 7, NAVY)
    line(590, 402, 1014, 402, 6, NAVY)
    circle_o(802, 268, 15, YELLOW, 5)
    line(802, 283, 802, 300, 7, NAVY)

    # shadows + melt puddle
    ellipse(800, 912, 205, 32, SAND_SHADOW)
    ellipse(385, 952, 245, 46, SAND_SHADOW)
    ellipse(352, 944, 232, 47, WATER)
    ellipse(352, 938, 196, 36, (150, 222, 252))
    arc(280, 946, 62, 15, math.pi * 0.1, math.pi * 0.9, 5, WHITE)
    arc(440, 956, 48, 12, math.pi * 0.1, math.pi * 0.9, 5, WHITE)
    circle_o(150, 930, 20, SNOW, 5, SNOW_DEEP)
    circle_o(566, 952, 15, SNOW, 5, SNOW_DEEP)

    # ---------------- snowman arms (behind body edges)
    line(225, 665, 112, 528, 17, BROWN)               # left stick arm, up
    line(150, 578, 112, 548, 9, BROWN)
    line(578, 592, 505, 672, 17, BROWN)               # right arm, serving
    line(532, 632, 512, 590, 9, BROWN)

    # thumbs-up glove (left)
    line(104, 512, 104, 448, 40, NAVY)
    line(104, 512, 104, 448, 30, WHITE)
    circle_o(104, 516, 44, WHITE, 6)
    for dx in (-26, 0, 26):
        circle_o(104 + dx, 492, 17, WHITE, 5)
    arc(104, 516, 30, 30, math.pi * 0.2, math.pi * 0.8, 4, SNOW_DEEP)

    # ---------------- snowman body (slumping as he melts)
    ellipse(532, 884, 76, 54, NAVY)                   # slump blob, right
    ellipse(532, 878, 70, 48, SNOW)
    ellipse_o(352, 748, 198, 208, SNOW, 7)
    arc(352, 748, 168, 178, -0.9, 0.75, 16, SNOW_SHADE)   # right shading
    ellipse(272, 690, 92, 128, (255, 255, 255))
    teardrop(520, 800, 30, WATER, SNOW_DEEP)          # melt drips off body
    teardrop(196, 838, 24, WATER, SNOW_DEEP)
    teardrop(478, 905, 22, WATER, SNOW_DEEP)

    # vendor apron
    apron = [(258, 648), (448, 648), (482, 862), (224, 862)]
    polygon(apron, TEAL)
    for i in range(5):                                # apron bottom stripes
        x = 248 + i * 52
        line(x, 826, x + 8, 858, 15, TEAL_DARK)
    polyline(apron, 6, NAVY, closed=True)
    line(258, 648, 448, 648, 10, TEAL_DARK)
    rounded_rect_o(312, 742, 84, 66, 12, (0, 190, 190), 5)
    circle_o(353, 700, 30, CREAM, 5)                  # ice-cream badge
    polygon([(340, 702), (366, 702), (353, 728)], WAFFLE)
    circle(353, 694, 15, PINK)
    circle(353, 680, 4, RED)

    # ---------------- snowman head
    circle_o(352, 402, 152, SNOW, 7)
    arc(352, 402, 126, 126, -1.0, 0.65, 15, SNOW_SHADE)
    ellipse(288, 352, 78, 92, (255, 255, 255))
    # melting slump + drips on the head
    teardrop(492, 350, 34, SNOW, SNOW_DEEP)
    teardrop(258, 540, 26, WATER, SNOW_DEEP)
    teardrop(452, 528, 22, WATER, SNOW_DEEP)
    # sweat drops flying off
    teardrop(168, 318, 26, WATER, NAVY)
    teardrop(545, 292, 24, WATER, NAVY)
    teardrop(528, 448, 20, WATER, NAVY)
    line(196, 300, 222, 316, 5, WATER)
    line(520, 272, 500, 292, 5, WATER)

    # heat waves either side of him
    for hx in (158, 524):
        pts = [(hx + 13 * math.sin(i * 1.15), 300 + i * 26) for i in range(9)]
        polyline(pts, 7, (255, 150, 60))

    # striped vendor cap, tilted
    cap_cx, cap_cy, tilt = 338, 272, -0.16
    def rot(x, y):
        dx, dy = x - cap_cx, y - cap_cy
        return (cap_cx + dx * math.cos(tilt) - dy * math.sin(tilt),
                cap_cy + dx * math.sin(tilt) + dy * math.cos(tilt))
    cap_pts = [rot(x, y) for x, y in arc_pts(cap_cx, cap_cy, 112, 66, math.pi, 2 * math.pi, 40)]
    polygon(cap_pts + [rot(cap_cx + 112, cap_cy), rot(cap_cx - 112, cap_cy)], WHITE)
    for i in range(6):
        if i % 2 == 0:
            a0 = math.pi + i * math.pi / 6
            pts = [rot(cap_cx, cap_cy)] + [rot(x, y) for x, y in
                   arc_pts(cap_cx, cap_cy, 112, 66, a0, a0 + math.pi / 6, 8)]
            polygon(pts, RED)
    polyline(cap_pts, 6, NAVY)
    brim = [rot(x, y) for x, y in arc_pts(cap_cx, cap_cy + 4, 128, 26, 0, math.pi, 32)]
    polygon(brim, RED)
    polyline(brim + [brim[0]], 5, NAVY)
    bx, by = rot(cap_cx, cap_cy - 68)
    circle_o(bx, by, 13, YELLOW, 4)

    # face: brave, gritted, pretending he is fine
    arc(292, 372, 30, 20, math.pi * 1.1, math.pi * 1.9, 8, NAVY)   # brows up
    arc(416, 372, 30, 20, math.pi * 1.1, math.pi * 1.9, 8, NAVY)
    arc(292, 404, 24, 20, math.pi * 1.05, math.pi * 1.95, 10, NAVY)  # squeezed eyes
    arc(416, 404, 24, 20, math.pi * 1.05, math.pi * 1.95, 10, NAVY)
    ellipse(248, 462, 30, 19, CHEEK)
    ellipse(462, 462, 30, 19, CHEEK)
    # drooping carrot nose
    nose = [(348, 414), (356, 452), (478, 486)]
    polygon(nose, ORANGE)
    polyline(nose, 6, NAVY, closed=True)
    line(392, 428, 398, 456, 5, (214, 102, 24))
    line(430, 448, 434, 470, 5, (214, 102, 24))
    teardrop(478, 512, 17, WATER, SNOW_DEEP)          # drip off the carrot
    # gritted-teeth grin
    grin = arc_pts(330, 478, 82, 58, 0, math.pi, 36)
    polygon(grin + [(412, 478), (248, 478)], WHITE)
    polyline(grin, 7, NAVY)
    line(248, 478, 412, 478, 7, NAVY)
    arc(330, 478, 82, 30, 0.15, math.pi - 0.15, 4, SNOW_DEEP)
    for gx in (282, 316, 350, 384):
        line(gx, 482, gx, 522 - abs(gx - 330) // 6, 4, SNOW_DEEP)

    # flower lei around the neck
    for i in range(7):
        a = math.pi * (0.12 + 0.76 * i / 6)
        fx = 352 + 128 * math.cos(a)
        fy = 520 + 62 * math.sin(a)
        flower(fx, fy, 21, PINK if i % 2 == 0 else (255, 196, 64))

    # ---------------- the melting triple-scoop he is serving
    kx = 580                                          # cone centre x
    cone = [(kx - 37, 548), (kx + 37, 548), (kx, 664)]
    polygon(cone, WAFFLE)
    for t in (0.25, 0.5, 0.75):                       # waffle crosshatch
        y = 548 + 116 * t
        half = 37 * (1 - t)
        line(kx - half, y, kx + half, y, 4, WAFFLE_DARK)
    line(kx - 23, 552, kx - 3, 642, 4, WAFFLE_DARK)
    line(kx + 23, 552, kx + 3, 642, 4, WAFFLE_DARK)
    polyline(cone, 6, NAVY, closed=True)
    circle_o(kx, 512, 62, PINK, 6)                    # scoops
    teardrop(kx - 47, 566, 24, PINK, NAVY)
    teardrop(kx + 47, 560, 20, PINK, NAVY)
    circle_o(kx, 442, 52, CREAM, 6)
    teardrop(kx - 39, 492, 18, CREAM, NAVY)
    circle_o(kx, 384, 42, MINT, 6)
    for sx, sy, col in ((kx - 23, 368, RED), (kx + 13, 356, YELLOW),
                        (kx + 25, 392, TEAL), (kx - 29, 402, CORAL),
                        (kx + 5, 420, RED), (kx - 35, 500, YELLOW),
                        (kx + 33, 492, TEAL), (kx - 5, 530, WHITE),
                        (kx - 23, 442, PINK), (kx + 27, 452, CORAL)):
        line(sx - 7, sy, sx + 7, sy - 5, 6, col)      # sprinkles
    line(kx, 344, kx + 17, 318, 6, BROWN)             # cherry
    circle_o(kx, 348, 17, RED, 5)
    circle(kx - 6, 342, 5, WHITE)
    teardrop(kx, 702, 20, PINK, NAVY)                 # drip falling off cone
    circle_o(kx + 38, 606, 34, WHITE, 6)              # glove gripping cone side
    for dx in (-20, 2, 24):
        circle_o(kx + 38 + dx, 586, 14, WHITE, 5)

    # ---------------- ice-cream cart
    line(648, 700, 596, 652, 10, NAVY)                # push handle
    rounded_rect_o(648, 636, 312, 222, 20, CREAM, 7)
    for i in range(6):                                # pastel side stripes
        rect(676 + i * 48, 770, 24, 82, (255, 226, 232) if i % 2 else (214, 244, 244))
    rounded_rect_o(628, 606, 352, 44, 14, TEAL, 6)    # counter
    for i in range(8):                                # valance scallops
        circle_o(652 + i * 44, 656, 23, RED if i % 2 == 0 else WHITE, 5)
    rounded_rect_o(676, 688, 256, 84, 14, (196, 240, 252), 6)  # display glass
    for i, col in enumerate((PINK, MINT, YELLOW, CORAL, (190, 160, 255))):
        x = 712 + i * 48
        polygon([(x - 17, 748), (x + 17, 748), (x, 788)], WAFFLE)
        circle_o(x, 730, 24, col, 4)
    line(700, 700, 760, 762, 9, WHITE)                # glass shine
    line(790, 700, 828, 740, 7, WHITE)
    # big cone emblem on the cart front
    polygon([(778, 806), (826, 806), (802, 850)], WAFFLE)
    polyline([(778, 806), (826, 806), (802, 850)], 5, NAVY, closed=True)
    circle_o(802, 792, 27, PINK, 5)
    circle_o(802, 768, 6, RED, 3)
    circle_o(706, 880, 44, NAVY, 6, NAVY)             # wheels
    circle(706, 880, 30, (70, 100, 130))
    circle_o(706, 880, 13, YELLOW, 4)
    circle_o(902, 880, 44, NAVY, 6, NAVY)
    circle(902, 880, 30, (70, 100, 130))
    circle_o(902, 880, 13, YELLOW, 4)
    line(706, 880, 706, 852, 8, NAVY)
    line(902, 880, 902, 852, 8, NAVY)

    # ---------------- foreground beach bits
    star(112, 962, 46, 20, ORANGE)
    for dx, dy in ((-14, -8), (12, 4), (0, 18), (20, -16)):
        circle(112 + dx, 962 + dy, 4, (214, 102, 24))
    for sx, sy, col in ((612, 986, PINK), (668, 1000, WHITE), (250, 1002, CORAL)):
        ellipse_o(sx, sy, 26, 17, col, 4)             # shells
        arc(sx, sy + 8, 18, 12, math.pi * 1.1, math.pi * 1.9, 4, NAVY)
    # bucket + spade
    arc(612, 918, 34, 30, math.pi, 2 * math.pi, 6, NAVY)
    polygon([(578, 922), (646, 922), (636, 986), (588, 986)], TEAL)
    polyline([(578, 922), (646, 922), (636, 986), (588, 986)], 6, NAVY, closed=True)
    ellipse(612, 922, 34, 10, (255, 238, 196))
    line(652, 986, 688, 936, 9, BROWN)
    polygon([(688, 936), (716, 922), (724, 952), (696, 962)], RED)
    polyline([(688, 936), (716, 922), (724, 952), (696, 962)], 5, NAVY, closed=True)
    # cheerful crab, bottom right
    ccx, ccy = 940, 982
    for sgn in (-1, 1):
        for j in range(3):
            line(ccx + sgn * 34, ccy + j * 9, ccx + sgn * (62 + j * 5),
                 ccy + 16 + j * 9, 7, CORAL)
        line(ccx + sgn * 30, ccy - 14, ccx + sgn * 54, ccy - 44, 9, CORAL)
        circle_o(ccx + sgn * 60, ccy - 52, 20, RED, 5)
        polygon([(ccx + sgn * 60, ccy - 70), (ccx + sgn * 82, ccy - 82),
                 (ccx + sgn * 78, ccy - 58)], RED)
    ellipse_o(ccx, ccy, 47, 33, CORAL, 6)
    line(ccx - 16, ccy - 28, ccx - 20, ccy - 50, 6, NAVY)
    line(ccx + 16, ccy - 28, ccx + 20, ccy - 50, 6, NAVY)
    circle_o(ccx - 20, ccy - 56, 11, WHITE, 4)
    circle_o(ccx + 20, ccy - 56, 11, WHITE, 4)
    circle(ccx - 20, ccy - 54, 5, NAVY)
    circle(ccx + 20, ccy - 54, 5, NAVY)
    arc(ccx, ccy - 6, 16, 12, math.pi * 0.15, math.pi * 0.85, 5, NAVY)
    ellipse(ccx - 32, ccy, 10, 7, CHEEK)
    ellipse(ccx + 32, ccy, 10, 7, CHEEK)


# ------------------------------------------------------------------- output
def downsample():
    """Box-downsample the 2048x2048 buffer to 1024x1024 RGB rows."""
    rows = []
    for y in range(1024):
        row = bytearray(1024 * 3)
        top = (2 * y) * W * 3
        bot = (2 * y + 1) * W * 3
        for x in range(1024):
            i = 2 * x * 3
            o = x * 3
            row[o] = (buf[top + i] + buf[top + i + 3] +
                      buf[bot + i] + buf[bot + i + 3]) // 4
            row[o + 1] = (buf[top + i + 1] + buf[top + i + 4] +
                          buf[bot + i + 1] + buf[bot + i + 4]) // 4
            row[o + 2] = (buf[top + i + 2] + buf[top + i + 5] +
                          buf[bot + i + 2] + buf[bot + i + 5]) // 4
        rows.append(bytes(row))
    return rows


def write_png(path, rows):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + r for r in rows)
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample())


if __name__ == "__main__":
    main()
