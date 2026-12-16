"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

Pure-stdlib procedural illustration (2048x2048 working canvas, saved as
1024x1024 PNG). No PIL, no network, deterministic.

Gag variants considered (scored on: reads in one glance / first-day /
melting / charm / detail density):
 1. DAY 1 badge + feet in an ice bucket            7/10 (previous version)
 2. Carrot nose drooping as it melts               8/10
 3. Seagulls stealing scoops                       6/10
 4. Head poking out of a glass ice-cream case      7/10
 5. Umbrella over the ice cream, he melts instead  8/10
 6. Scooping servings out of his own belly         6/10 (a bit gross)
 7. Crab + gull customers with coins, "I'M FINE!"  9/10
 8. Fan + ice packs everywhere, still melting      8/10
 9. Snowman as a giant waffle cone                 7/10
10. Sitting in an inflatable pool of ice cubes     8/10
11. Shop sign hung upside down on day one          6/10
12. Smug sun in sunglasses teasing him              8/10
13. Puddle footprints trailing from the freezer    7/10
14. Applying sunscreen very seriously              7/10
15. Name tag reading "MELVIN"                      7/10
Winner: 7 + 10 + 2 + 8 + 12 combined -- a big ice-cube pool, a huge
DAY 1 badge, an "I'M FINE!" speech bubble, a drooping carrot nose,
long melt drips, coin-holding crab/gull customers, a fan blowing
snowflakes at him and a smug sun, over a dense beach scene.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_draw as sd

W = 2048
NAVY = (38, 54, 92)
CORAL = (238, 92, 82)
CORAL_D = (205, 62, 58)
CREAM = (255, 248, 232)
SNOW_T = (255, 255, 255)
SNOW_B = (196, 222, 244)
SNOW_LINE = (140, 175, 212)
BROWN = (122, 82, 52)
BROWN_D = (92, 58, 36)
TEAL = (38, 172, 178)
TEAL_D = (24, 128, 140)
GOLD = (250, 196, 64)

SKY = [(0.0, (104, 186, 238)), (0.55, (168, 222, 248)),
       (1.0, (255, 240, 204))]
SEA = [(0.0, (64, 196, 205)), (0.5, (42, 168, 196)),
       (1.0, (96, 210, 205))]
SAND = [(0.0, (248, 226, 172)), (0.55, (244, 210, 150)),
        (1.0, (236, 192, 132))]

# 5x7 block font, only the glyphs this picture needs (plus spares).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    " ": ("00000",) * 7,
}


def text_w(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, text, cx, cy, scale, color, shadow=None):
    x = cx - text_w(text, scale) // 2
    y = cy - 7 * scale // 2
    for ch in text:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    px, py = x + col * scale, y + row * scale
                    if shadow is not None:
                        cv.rect(px + 3, py + 4, px + scale + 2,
                                py + scale + 3, shadow)
                    # full-cell fill: solid bold strokes that stay
                    # readable at thumbnail size (no dotted gaps)
                    cv.rect(px, py, px + scale, py + scale, color)
        x += 6 * scale


def drip(cv, x, y, length, w, color=(214, 238, 252)):
    """A melt drip: thin neck widening into a round drop."""
    cv.polygon([(x - w // 3, y), (x + w // 3, y),
                (x + w // 2, y + length - w // 2),
                (x - w // 2, y + length - w // 2)], color)
    cv.ellipse(x, y + length - w // 2, w // 2, int(w * 0.62), color)
    cv.ellipse(x - w // 6, y + length - int(w * 0.72), max(3, w // 7),
               max(4, w // 5), (255, 255, 255))


def puddle(cv, cx, cy, rx, ry):
    cv.ellipse(cx, cy, rx, ry, (150, 205, 238))
    cv.ellipse(cx, cy - ry // 5, int(rx * 0.82), int(ry * 0.72),
               (188, 228, 250))
    cv.ellipse(cx - rx // 3, cy - ry // 3, rx // 4, max(4, ry // 4),
               (255, 255, 255))


def ice_cube(cv, cx, cy, s, angle=0):
    cv.rotated_ellipse(cx, cy, s, int(s * 0.82), angle, (205, 236, 252),
                       outline=(150, 205, 238), ow=4)
    cv.ellipse(cx - s // 3, cy - s // 3, max(4, s // 4), max(3, s // 6),
               (255, 255, 255))


def cone(cv, cx, top_y, s, scoop, scoop2=None):
    """Ice-cream cone: waffle triangle + dripping scoops."""
    half = int(62 * s)
    tip_y = top_y + int(190 * s)
    cv.polygon([(cx - half, top_y), (cx + half, top_y), (cx, tip_y)],
               (222, 164, 96))
    for i in range(-2, 3):  # waffle cross-hatch, clipped by hand
        x0 = cx + i * int(26 * s)
        cv.thick_line(x0 - int(34 * s), top_y + int(8 * s),
                      x0 + int(10 * s), top_y + int(120 * s),
                      (186, 126, 66), max(3, int(7 * s)))
        cv.thick_line(x0 + int(34 * s), top_y + int(8 * s),
                      x0 - int(10 * s), top_y + int(120 * s),
                      (186, 126, 66), max(3, int(7 * s)))
    cv.ellipse(cx, top_y, half + int(6 * s), int(26 * s), (240, 190, 118))
    r = int(74 * s)
    cv.grad_ellipse(cx, top_y - int(52 * s), r, int(r * 0.92),
                    sd.tint(scoop, 0.25), scoop)
    for dx, ln in ((-0.72, 44), (-0.3, 66), (0.18, 52), (0.66, 38)):
        drip(cv, cx + int(dx * r), top_y - int(30 * s), int(ln * s),
             int(30 * s), scoop)
    if scoop2 is not None:
        r2 = int(54 * s)
        cv.grad_ellipse(cx + int(8 * s), top_y - int(138 * s), r2,
                        int(r2 * 0.92), sd.tint(scoop2, 0.25), scoop2)
        drip(cv, cx - int(30 * s), top_y - int(112 * s), int(48 * s),
             int(26 * s), scoop2)
        cv.ellipse(cx + int(10 * s), top_y - int(196 * s), int(17 * s),
                   int(17 * s), (214, 40, 56))  # cherry
        cv.ellipse(cx + int(4 * s), top_y - int(202 * s), int(6 * s),
                   int(6 * s), (255, 170, 170))


def starfish(cv, cx, cy, s, color=(248, 150, 92)):
    for k in range(5):
        a = math.radians(-90 + k * 72)
        cv.thick_line(cx, cy, cx + s * math.cos(a), cy + s * math.sin(a),
                      color, int(s * 0.52))
    cv.ellipse(cx, cy, int(s * 0.34), int(s * 0.34), sd.tint(color, 0.15))
    for k in range(5):
        a = math.radians(-90 + k * 72)
        cv.ellipse(int(cx + s * 0.62 * math.cos(a)),
                   int(cy + s * 0.62 * math.sin(a)), 5, 5, CREAM)


def shell(cv, cx, cy, s, color):
    cv.ellipse(cx, cy, s, int(s * 0.78), color, outline=sd.shade(color, 0.72),
               ow=3)
    for k in range(-2, 3):
        cv.arc(cx, cy + int(s * 0.55), int(s * (0.35 + 0.16 * abs(k))),
               int(s * 0.8), 200 + k * 18, 340 + k * 18,
               sd.shade(color, 0.78), 4)


def main():
    cv = sd.Canvas(W, W, (168, 222, 248))

    # ---------- sky, sun, clouds, birds ----------
    sd.vgrad(cv, 0, 0, W, 820, SKY)
    sd.radial_glow(cv, 305, 300, 430, 430, (255, 238, 170),
                   lambda y: sd.vgrad_color(SKY, y, 0, 820),
                   inner=0.32, outer=1.0)
    for k in range(12):  # sun rays
        a = math.radians(k * 30 + 8)
        x0, y0 = 305 + 205 * math.cos(a), 300 + 205 * math.sin(a)
        x1, y1 = 305 + 268 * math.cos(a), 300 + 268 * math.sin(a)
        cv.thick_line(x0, y0, x1, y1, (252, 196, 72), 30)
    cv.grad_ellipse(305, 300, 185, 185, (255, 226, 110), (252, 184, 64),
                    outline=(238, 156, 52), ow=7)
    # smug sunglasses + grin: the sun knows exactly what it is doing
    for ex in (238, 372):
        cv.rounded_rect(ex - 58, 252, ex + 58, 322, 26, NAVY)
        cv.thick_line(ex - 34, 312, ex + 6, 264, (150, 205, 245), 13)
    cv.thick_line(296, 278, 314, 278, NAVY, 14)
    cv.arc(305, 330, 78, 58, 25, 155, (168, 96, 32), 15)
    cv.ellipse(196, 352, 34, 20, (252, 168, 110))
    cv.ellipse(414, 352, 34, 20, (252, 168, 110))
    sd.cloud(cv, 880, 215, 62, (255, 255, 255), (205, 230, 248))
    sd.cloud(cv, 1420, 150, 46, (255, 255, 255), (205, 230, 248))
    sd.cloud(cv, 1960, 520, 52, (255, 252, 246), (212, 232, 246))
    for bx, by, bs in ((1080, 360, 34), (1210, 300, 26), (700, 470, 24),
                       (1760, 300, 28)):
        cv.arc(bx - bs, by, bs, int(bs * 0.62), 200, 335, NAVY, 8)
        cv.arc(bx + bs, by, bs, int(bs * 0.62), 205, 340, NAVY, 8)
    sd.speckle(cv, 0, 0, W, 800, 1400,
               [(255, 255, 255), (190, 228, 250), (255, 244, 205)],
               seed=11, rmin=1, rmax=3)

    # ---------- sea ----------
    sd.vgrad(cv, 0, 800, W, 1190, SEA)
    cv.rect(0, 796, W, 808, (255, 252, 238))
    rng = sd.LCG(4242)
    for row in range(6):
        y = 862 + row * 56
        for _ in range(9):
            x = rng.randint(40, W - 160)
            ln = rng.randint(46, 120)
            cv.arc(x, y + rng.randint(-8, 8), ln, 20, 15, 165,
                   (225, 250, 250), 7)
    # little sailboat, right distance
    cv.polygon([(1690, 1006), (1852, 1006), (1812, 1052), (1728, 1052)],
               CORAL_D)
    cv.thick_line(1770, 1006, 1770, 862, BROWN_D, 10)
    cv.polygon([(1782, 872), (1782, 996), (1866, 996)], CREAM)
    cv.polygon([(1758, 896), (1758, 996), (1696, 996)], (255, 214, 120))
    cv.polygon([(1770, 862), (1826, 878), (1770, 894)], CORAL)
    puddle(cv, 1770, 1078, 130, 20)
    sd.speckle(cv, 0, 810, W, 1180, 2600,
               [(255, 255, 255), (120, 220, 224), (30, 140, 178)],
               seed=23, rmin=1, rmax=3)

    # ---------- sand ----------
    sd.vgrad(cv, 0, 1160, W, W, SAND)
    for k in range(26):  # foam scallops on the shoreline
        cv.ellipse(40 + k * 80, 1172 + (k % 2) * 16, 58, 20,
                   (255, 252, 240))
    sd.speckle(cv, 0, 1180, W, W, 6500,
               [(255, 240, 200), (226, 188, 130), (205, 164, 104),
                (255, 255, 255)], seed=37, rmin=1, rmax=3)
    sand_fn = lambda y: sd.vgrad_color(SAND, y, 1160, W)  # noqa: E731
    sd.soft_shadow(cv, 465, 1660, 400, 74, 36, 26, (170, 124, 78), 0.34,
                   sand_fn)
    sd.soft_shadow(cv, 1260, 1760, 540, 96, 40, 30, (170, 124, 78), 0.36,
                   sand_fn)
    sd.soft_shadow(cv, 1740, 1940, 300, 52, 26, 18, (170, 124, 78), 0.3,
                   sand_fn)

    # puddle footprints: he walked here from the freezer, melting
    for fx, fy, fr in ((120, 1960, 62), (300, 1906, 56), (470, 1948, 60),
                       (640, 1890, 54), (800, 1928, 58)):
        puddle(cv, fx, fy, fr, int(fr * 0.34))

    # ---------- ice-cream cart (left) ----------
    for px in (196, 742):  # awning poles
        cv.thick_line(px, 600, px, 1040, BROWN_D, 20)
    # striped awning with scalloped edge
    cv.polygon([(96, 656), (842, 656), (770, 462), (168, 462)], CREAM)
    for i in range(7):
        if i % 2 == 0:
            continue
        t0, t1 = i / 7.0, (i + 1) / 7.0
        cv.polygon([(96 + 746 * t0, 656), (96 + 746 * t1, 656),
                    (168 + 602 * t1, 462), (168 + 602 * t0, 462)], CORAL)
    cv.thick_line(168, 462, 770, 462, CORAL_D, 14)
    for i in range(12):
        x = 128 + i * 62
        cv.ellipse(x, 660, 34, 30, CORAL if i % 2 else CREAM,
                   outline=sd.shade(CORAL if i % 2 else CREAM, 0.8), ow=3)
    # hanging sign
    cv.thick_line(330, 664, 330, 706, BROWN_D, 8)
    cv.thick_line(608, 664, 608, 706, BROWN_D, 8)
    cv.rounded_rect(196, 706, 742, 824, 30, CREAM, outline=CORAL_D, ow=9)
    draw_text(cv, "ICE CREAM", 469, 765, 10, NAVY, shadow=(250, 205, 170))
    # counter + tubs of flavours
    cv.rounded_rect(132, 972, 806, 1036, 16, (168, 112, 70),
                    outline=BROWN_D, ow=5)
    flavours = [((250, 138, 168), "pink"), ((150, 226, 190), "mint"),
                ((146, 96, 64), "choc"), ((255, 238, 196), "vanilla")]
    for i, (fc, _name) in enumerate(flavours):
        tx = 216 + i * 148
        cv.polygon([(tx - 62, 902), (tx + 62, 902), (tx + 50, 976),
                    (tx - 50, 976)], (196, 214, 228))
        cv.ellipse(tx, 902, 64, 20, (150, 178, 200))
        cv.grad_ellipse(tx, 884, 56, 38, sd.tint(fc, 0.3), fc)
        for sx, sy in ((-26, -12), (4, -22), (28, -6), (-8, 2), (18, -16)):
            cv.ellipse(tx + sx, 884 + sy, 6, 4,
                       (255, 255, 255) if i != 3 else CORAL)
    # stack of spare cones in a holder
    cv.rounded_rect(140, 900, 196, 978, 10, TEAL_D)
    for dx in (-14, 0, 14):
        cv.polygon([(168 + dx - 20, 902), (168 + dx + 20, 902),
                    (168 + dx, 806)], (222, 164, 96))
        cv.ellipse(168 + dx, 902, 21, 8, (240, 190, 118))
    # cart body, bunting, big cone picture, stripes
    cv.rounded_rect(150, 1036, 788, 1588, 26, (255, 244, 222),
                    outline=(214, 178, 128), ow=6)
    sd.bezier(cv, (186, 1086), (360, 1160), (580, 1160), (752, 1086),
              NAVY, 6)
    flag_cols = [CORAL, GOLD, TEAL, (250, 138, 168), (120, 200, 120)]
    for i in range(9):
        t = (i + 0.5) / 9.0
        fx = 186 + 566 * t
        fy = 1086 + 150 * t * (1 - t) * 1.55
        cv.polygon([(fx - 27, fy), (fx + 27, fy), (fx, fy + 56)],
                   flag_cols[i % len(flag_cols)])
    cone(cv, 469, 1330, 1.15, (250, 138, 168), scoop2=(150, 226, 190))
    for i in range(8):
        if i % 2 == 0:
            cv.rect(172 + i * 74, 1506, 172 + (i + 1) * 74 - 6, 1564, CORAL)
    # menu board with flavour dots
    cv.rounded_rect(700, 1108, 842, 1428, 16, (120, 82, 52),
                    outline=BROWN_D, ow=6)
    cv.rounded_rect(718, 1126, 824, 1410, 10, CREAM)
    for i, (fc, _n) in enumerate(flavours):
        my = 1176 + i * 62
        cv.ellipse(748, my, 20, 20, fc, outline=sd.shade(fc, 0.7), ow=3)
        cv.thick_line(782, my - 8, 816, my - 8, (170, 150, 120), 8)
        cv.thick_line(782, my + 10, 806, my + 10, (200, 182, 152), 8)
    # wheels + stand
    for wx in (268, 668):
        cv.ellipse(wx, 1628, 84, 84, NAVY)
        cv.ellipse(wx, 1628, 58, 58, (120, 140, 170))
        cv.ellipse(wx, 1628, 22, 22, GOLD)
        for k in range(4):
            a = math.radians(k * 45)
            cv.thick_line(wx - 52 * math.cos(a), 1628 - 52 * math.sin(a),
                          wx + 52 * math.cos(a), 1628 + 52 * math.sin(a),
                          (90, 112, 146), 9)
    cv.thick_line(469, 1588, 469, 1686, BROWN_D, 18)
    cv.thick_line(408, 1692, 530, 1692, BROWN_D, 16)

    # fan on the counter, blowing snowflakes at the boss
    cv.thick_line(856, 1036, 856, 936, NAVY, 16)
    cv.ellipse(856, 1036, 52, 16, NAVY)
    cv.ellipse(856, 852, 92, 92, (225, 240, 250), outline=NAVY, ow=8)
    for k in range(3):
        a = math.radians(30 + k * 120)
        cv.rotated_ellipse(int(856 + 42 * math.cos(a)),
                           int(852 + 42 * math.sin(a)), 46, 24,
                           math.degrees(a) + 55, TEAL)
    cv.ellipse(856, 852, 20, 20, GOLD, outline=NAVY, ow=4)
    for r in (128, 172, 216):
        cv.arc(856, 852, r, r, -38, 38, (120, 200, 240), 9)
    for sx, sy, ss in ((1046, 760, 13), (1118, 852, 16), (1030, 948, 12),
                       (1148, 700, 11), (1180, 958, 13)):
        sd.sparkle(cv, sx, sy, ss, (255, 255, 255))

    # ---------- snowman: pool back, arms behind body ----------
    cv.ellipse(1260, 1648, 528, 176, TEAL_D)
    cv.ellipse(1260, 1628, 528, 172, TEAL)
    cv.ellipse(1260, 1612, 472, 138, (150, 224, 238))
    # twig arms (drawn before torso so shoulders tuck in)
    cv.thick_line(1010, 1010, 838, 1218, BROWN, 34)   # left arm down
    cv.thick_line(838, 1218, 782, 1130, BROWN, 20)    # twig fingers
    cv.thick_line(838, 1218, 760, 1246, BROWN, 20)
    cv.thick_line(838, 1218, 806, 1318, BROWN, 20)
    cv.thick_line(1512, 990, 1746, 726, BROWN, 34)    # right arm up, waving
    cv.thick_line(1746, 726, 1806, 636, BROWN, 20)
    cv.thick_line(1746, 726, 1838, 700, BROWN, 20)
    cv.thick_line(1746, 726, 1788, 800, BROWN, 20)

    # torso + head, gradient snow with a soft blue outline
    cv.grad_ellipse(1260, 1196, 356, 398, SNOW_T, SNOW_B,
                    outline=SNOW_LINE, ow=7)
    sd.speckle(cv, 930, 830, 1590, 1560, 700,
               [(225, 242, 252), (255, 255, 255), (205, 230, 248)],
               seed=53, rmin=1, rmax=3)
    cv.grad_ellipse(1260, 612, 258, 248, SNOW_T, (214, 234, 250),
                    outline=SNOW_LINE, ow=7)
    # melting slump: a soft sag on one side of the head
    cv.ellipse(1046, 742, 74, 96, (232, 246, 254))
    drip(cv, 1018, 800, 150, 44)
    drip(cv, 1478, 806, 118, 38)

    # coral apron with pocket, hem stripes and straps
    cv.thick_line(1096, 902, 1048, 1006, CORAL_D, 26)
    cv.thick_line(1424, 902, 1472, 1006, CORAL_D, 26)
    cv.polygon([(1046, 1000), (1474, 1000), (1546, 1566), (974, 1566)],
               CORAL)
    cv.polygon([(1046, 1000), (1180, 1000), (1110, 1566), (974, 1566)],
               sd.tint(CORAL, 0.16))
    cv.thick_line(1046, 1000, 1474, 1000, CORAL_D, 16)
    for i in range(7):
        x0 = 992 + i * 78
        cv.polygon([(x0, 1496), (x0 + 40, 1496), (x0 + 46, 1560),
                    (x0 + 6, 1560)], CREAM)
    cv.rounded_rect(1128, 1306, 1332, 1452, 20, CREAM, outline=CORAL_D, ow=7)
    cv.thick_line(1128, 1352, 1332, 1352, CORAL, 10)
    cone(cv, 1230, 1418, 0.34, (150, 226, 190))  # pocket logo cone
    # coal buttons above the apron + bow tie
    cv.ellipse(1260, 920, 21, 21, NAVY)
    cv.polygon([(1260, 872), (1178, 830), (1178, 914)], TEAL_D)
    cv.polygon([(1260, 872), (1342, 830), (1342, 914)], TEAL_D)
    cv.ellipse(1260, 872, 26, 26, TEAL)
    # the huge DAY 1 badge
    cv.ellipse(1416, 1148, 158, 104, GOLD, outline=CORAL_D, ow=10)
    cv.ellipse(1416, 1148, 138, 86, (255, 222, 120))
    draw_text(cv, "DAY 1", 1416, 1148, 8, NAVY)

    # straw sun hat, tilted, dripping off the brim
    cv.rotated_ellipse(1252, 446, 338, 74, -7, (244, 205, 124),
                       outline=(206, 164, 84), ow=6)
    cv.grad_ellipse(1240, 398, 196, 128, (250, 222, 150), (238, 196, 112),
                    outline=(206, 164, 84), ow=6)
    cv.arc(1240, 438, 196, 96, 8, 172, CORAL, 40)
    for hx in range(-150, 151, 50):
        cv.arc(1240 + hx // 3, 398, 120 + abs(hx) // 2, 104, 190, 350,
               (226, 182, 100), 5)
    drip(cv, 1564, 492, 132, 40)
    drip(cv, 952, 470, 96, 34)

    # face: brave grin, raised brows, one squint, drooping carrot
    cv.arc(1166, 552, 56, 40, 195, 340, BROWN_D, 15)   # brows up high
    cv.arc(1362, 544, 56, 40, 200, 345, BROWN_D, 15)
    cv.ellipse(1166, 600, 30, 38, NAVY)               # wide eye
    cv.ellipse(1176, 586, 11, 14, (255, 255, 255))
    cv.arc(1362, 602, 40, 30, 15, 165, NAVY, 16)       # squinting eye
    cv.ellipse(1086, 692, 52, 32, (252, 176, 168))     # cheeks
    cv.ellipse(1440, 684, 52, 32, (252, 176, 168))
    # carrot nose, wilting downwards in the heat
    cv.polygon([(1246, 632), (1296, 646), (1408, 742), (1436, 786),
                (1388, 780), (1268, 700), (1240, 676)], (248, 132, 52))
    cv.thick_line(1306, 672, 1346, 700, (216, 96, 36), 9)
    cv.thick_line(1348, 712, 1382, 738, (216, 96, 36), 9)
    # big determined grin with tongue
    cv.arc(1252, 706, 104, 82, 18, 162, NAVY, 17)
    cv.ellipse(1252, 782, 44, 22, (248, 138, 152))
    drip(cv, 1180, 836, 168, 46)                       # chin drip
    for dx, dy in ((1064, 520), (1486, 540), (1518, 660), (1022, 640)):
        drip(cv, dx, dy, 74, 30)                       # flying melt drops

    # cone held high in the waving hand, melting fast
    cone(cv, 1832, 620, 1.02, (250, 138, 168), scoop2=(255, 238, 196))
    drip(cv, 1748, 640, 190, 40, (250, 170, 192))
    drip(cv, 1916, 628, 140, 34, (250, 170, 192))
    # scoop tool in the low hand + the long arm drip into a puddle
    cv.thick_line(806, 1296, 742, 1384, (150, 178, 200), 26)
    cv.ellipse(724, 1406, 52, 44, (196, 214, 228), outline=(130, 160, 190),
               ow=6)
    cv.grad_ellipse(724, 1384, 44, 36, (255, 190, 208), (250, 138, 168))
    drip(cv, 852, 1266, 300, 48)
    puddle(cv, 856, 1626, 118, 34)

    # pool front: he is sitting IN the ice, cubes all around
    cv.ellipse(1260, 1688, 528, 150, TEAL)
    cv.ellipse(1260, 1662, 478, 122, (150, 224, 238))
    cv.arc(1260, 1688, 528, 150, 12, 168, TEAL_D, 20)
    for i in range(9):  # inflatable-ring dots
        a = math.radians(24 + i * 16.5)
        cv.ellipse(int(1260 + 492 * math.cos(a)),
                   int(1688 + 132 * math.sin(a)), 24, 17, CREAM)
    for cx, cy, cs, ca in ((880, 1618, 52, -14), (990, 1688, 60, 10),
                           (1120, 1640, 46, 22), (1408, 1652, 56, -18),
                           (1548, 1696, 62, 12), (1648, 1622, 48, -8),
                           (1236, 1718, 54, 16), (1018, 1586, 40, 30),
                           (1506, 1590, 42, -26)):
        ice_cube(cv, cx, cy, cs, ca)
    drip(cv, 1086, 1548, 96, 40)  # apron hem dripping into the pool
    # stray melting cubes on the sand
    ice_cube(cv, 700, 1786, 44, 14)
    puddle(cv, 700, 1830, 84, 24)
    ice_cube(cv, 1868, 1568, 40, -12)
    puddle(cv, 1868, 1610, 76, 22)

    # speech bubble: the whole joke in two words
    cv.polygon([(1496, 428), (1588, 356), (1436, 330)], (255, 255, 255))
    cv.ellipse(1662, 300, 336, 142, (255, 255, 255), outline=CORAL_D, ow=10)
    draw_text(cv, "I'M FINE!", 1662, 300, 12, NAVY, shadow=(250, 214, 196))

    # ---------- customers: crab with a coin, gull with a coin ----------
    # crab, front right, claw raised with payment ready
    cv.thick_line(1568, 1906, 1478, 1786, CORAL_D, 30)
    cv.ellipse(1466, 1762, 56, 48, CORAL, outline=CORAL_D, ow=6)
    cv.arc(1466, 1740, 44, 36, 300, 60, CREAM, 14)
    cv.ellipse(1466, 1686, 46, 46, GOLD, outline=(214, 156, 40), ow=7)
    cv.ellipse(1466, 1686, 30, 30, (255, 222, 120))
    sd.sparkle(cv, 1466, 1686, 15, (214, 156, 40))
    cv.thick_line(1762, 1906, 1852, 1816, CORAL_D, 30)
    cv.ellipse(1872, 1796, 58, 50, CORAL, outline=CORAL_D, ow=6)
    cv.arc(1872, 1772, 46, 38, 300, 60, CREAM, 14)
    for lx, ly in ((1548, 1962), (1588, 1988), (1748, 1962), (1788, 1988)):
        cv.thick_line(1668, 1936, lx, ly, CORAL_D, 20)
    cv.grad_ellipse(1668, 1912, 128, 88, (252, 128, 104), CORAL,
                    outline=CORAL_D, ow=6)
    for ex in (1622, 1714):
        cv.thick_line(ex, 1852, ex, 1796, CORAL_D, 14)
        cv.ellipse(ex, 1784, 26, 26, (255, 255, 255), outline=CORAL_D, ow=5)
        cv.ellipse(ex, 1788, 12, 12, NAVY)
    cv.arc(1668, 1918, 44, 32, 20, 160, CORAL_D, 11)
    cv.ellipse(1596, 1932, 26, 16, (252, 176, 168))
    cv.ellipse(1740, 1932, 26, 16, (252, 176, 168))
    # seagull waiting politely behind the crab
    cv.thick_line(1968, 1706, 1960, 1788, (248, 160, 64), 12)
    cv.thick_line(2006, 1706, 2014, 1788, (248, 160, 64), 12)
    cv.thick_line(1932, 1792, 1988, 1792, (248, 160, 64), 10)
    cv.thick_line(1986, 1792, 2042, 1792, (248, 160, 64), 10)
    cv.grad_ellipse(1982, 1628, 104, 84, (255, 255, 255), (214, 230, 242),
                    outline=(160, 188, 212), ow=5)
    cv.rotated_ellipse(1996, 1636, 78, 40, 24, (188, 208, 226))
    cv.polygon([(1888, 1608), (1828, 1566), (1896, 1560)], (214, 230, 242))
    cv.ellipse(1906, 1528, 56, 54, (255, 255, 255), outline=(160, 188, 212),
               ow=5)
    cv.polygon([(1862, 1528), (1786, 1552), (1864, 1566)], (248, 160, 64))
    cv.ellipse(1896, 1516, 11, 13, NAVY)
    cv.ellipse(1900, 1510, 4, 5, (255, 255, 255))
    cv.ellipse(1832, 1588, 30, 30, GOLD, outline=(214, 156, 40), ow=6)
    cv.ellipse(1832, 1588, 18, 18, (255, 222, 120))

    # ---------- foreground beach props ----------
    # striped towel, bottom centre-left
    cv.polygon([(250, 2010), (760, 2010), (700, 1864), (320, 1864)], TEAL)
    for i in range(5):
        if i % 2:
            continue
        x0 = 286 + i * 92
        cv.polygon([(x0, 2010), (x0 + 46, 2010), (x0 + 22, 1864),
                    (x0 - 24, 1864)], CREAM)
    # bucket + spade
    cv.polygon([(150, 1760), (330, 1760), (302, 1924), (178, 1924)], CORAL)
    cv.ellipse(240, 1760, 92, 26, CORAL_D)
    cv.ellipse(240, 1752, 80, 20, (248, 226, 172))
    cv.arc(240, 1758, 88, 74, 180, 360, GOLD, 12)
    cv.ellipse(240, 1846, 34, 34, CREAM)
    sd.sparkle(cv, 240, 1846, 17, CORAL)
    cv.thick_line(392, 1928, 452, 1810, GOLD, 20)
    cv.polygon([(452, 1810), (512, 1768), (540, 1832), (478, 1864)], TEAL)
    # beach ball
    cv.ellipse(1086, 1928, 104, 104, CREAM, outline=(200, 170, 130), ow=5)
    cv.arc(1086, 1928, 104, 104, -70, 70, CORAL, 44)
    cv.arc(1086, 1928, 104, 104, 110, 250, TEAL, 44)
    cv.ellipse(1086, 1852, 26, 20, GOLD)
    cv.ellipse(1046, 1886, 22, 14, (255, 255, 255))
    # sunscreen bottle by the pool
    cv.rounded_rect(1818, 1378, 1896, 1528, 22, GOLD, outline=(214, 156, 40),
                    ow=6)
    cv.rounded_rect(1838, 1336, 1876, 1384, 10, CORAL_D)
    cv.ellipse(1857, 1452, 28, 28, CREAM)
    sd.sparkle(cv, 1857, 1452, 14, CORAL)
    # shells + starfish scattered on the sand
    starfish(cv, 560, 1748, 62)
    starfish(cv, 1968, 1968, 52, (250, 178, 110))
    shell(cv, 420, 1688, 44, (252, 196, 206))
    shell(cv, 1300, 1996, 40, (255, 226, 196))
    shell(cv, 90, 1560, 38, (214, 200, 248))
    for sx, sy, ss in ((620, 560, 12), (960, 128, 13), (1900, 760, 12),
                       (420, 1080, 11), (1600, 1080, 12)):
        sd.sparkle(cv, sx, sy, ss, (255, 255, 255))

    out = sd.output_path("entry.png")
    sd.save(cv, out, 1024, 1024)
    print("wrote", out)


if __name__ == "__main__":
    main()
