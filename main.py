import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_draw as sd
import math

# Snowman on his first beach job: waist-deep in an ice tub, giant DAY 1
# badge, thumbs up, triple scoop held high -- melting, pretending he's fine.
W = H = 2048
INK = (38, 52, 84)
WHITE = (255, 255, 255)
SNOW_TOP = (255, 255, 255)
SNOW_BOT = (196, 226, 248)
RED = (232, 64, 72)
RED_D = (178, 38, 52)
CREAM = (255, 244, 214)
YELLOW = (255, 196, 48)
ORANGE = (246, 130, 40)
PINK = (255, 138, 168)
TEAL = (24, 168, 178)
BROWN = (122, 78, 44)
BROWN_D = (84, 52, 30)

cv = sd.Canvas(W, H, (140, 216, 246))

# ---------- tiny 5x7 bitmap font (only letters we need) ----------
FONT = {
    'D': ["11110","10001","10001","10001","10001","10001","11110"],
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'I': ["11111","00100","00100","00100","00100","00100","11111"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    ' ': ["00000"]*7,
}
def text(cx, cy, s, scale, color):
    w = len(s) * 6 * scale - scale
    x0 = cx - w // 2
    y0 = cy - 7 * scale // 2
    for i, ch in enumerate(s):
        glyph = FONT[ch]
        for r in range(7):
            for c in range(5):
                if glyph[r][c] == '1':
                    x = x0 + i * 6 * scale + c * scale
                    y = y0 + r * scale
                    cv.rect(x, y, x + scale, y + scale, color)

def poly_outline(pts, fill, ow=12, ink=INK):
    cv.polygon(pts, fill)
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        cv.thick_line(a[0], a[1], b[0], b[1], ink, ow)

def drop(x, y, s, color=(150, 214, 250)):
    cv.polygon([(x, y - 2*s), (x + s, y + s), (x - s, y + s)], color)
    cv.ellipse(x, y + s, s, int(s*0.95), color, outline=INK, ow=5)
    cv.ellipse(x - s//3, y + s//2, max(3, s//4), max(4, s//3), WHITE)

def flower(x, y, s, petal):
    for k in range(5):
        a = -math.pi/2 + k * 2*math.pi/5
        cv.ellipse(int(x + s*math.cos(a)), int(y + s*math.sin(a)),
                   int(s*0.72), int(s*0.72), petal, outline=INK, ow=4)
    cv.ellipse(x, y, int(s*0.55), int(s*0.55), YELLOW, outline=INK, ow=4)

def sparkles(pts, color=WHITE):
    for x, y, s in pts:
        sd.sparkle(cv, x, y, s, color)

# ================= background: sky / sea / sand =================
sky = [(0.0, (84, 190, 242)), (0.55, (150, 222, 250)), (1.0, (255, 240, 196))]
sd.vgrad(cv, 0, 0, W, 760, sky)
sea = [(0.0, (28, 176, 196)), (0.6, (20, 148, 188)), (1.0, (64, 196, 206))]
sd.vgrad(cv, 0, 700, W, 1060, sea)
sand = [(0.0, (255, 228, 160)), (0.5, (252, 210, 128)), (1.0, (240, 182, 96))]
sd.vgrad(cv, 0, 1030, W, H, sand)

# sun with a grin (top-left), rays + glow
sd.radial_glow(cv, 300, 300, 430, 430, (255, 236, 150),
               lambda y: sd.vgrad_color(sky, y, 0, 760), inner=0.35)
for k in range(12):
    a = k * math.pi / 6
    x0, y0 = 300 + 205*math.cos(a), 300 + 205*math.sin(a)
    x1, y1 = 300 + (285 if k % 2 == 0 else 250)*math.cos(a), \
             300 + (285 if k % 2 == 0 else 250)*math.sin(a)
    cv.thick_line(x0, y0, x1, y1, ORANGE, 30)
cv.grad_ellipse(300, 300, 185, 185, (255, 224, 92), (255, 176, 52),
                outline=INK, ow=12)
cv.ellipse(238, 278, 22, 34, INK)
cv.ellipse(362, 278, 22, 34, INK)
cv.ellipse(246, 264, 8, 12, WHITE)
cv.ellipse(370, 264, 8, 12, WHITE)
cv.arc(300, 322, 78, 58, 15, 165, INK, 16)
cv.ellipse(196, 348, 42, 26, (255, 150, 110))
cv.ellipse(404, 348, 42, 26, (255, 150, 110))

sd.cloud(cv, 820, 210, 62, WHITE, (196, 226, 246))
sd.cloud(cv, 1560, 170, 74, WHITE, (196, 226, 246))
sd.cloud(cv, 1930, 360, 50, WHITE, (196, 226, 246))
# birds
for x, y, s in [(1080, 330, 46), (1210, 270, 36), (660, 420, 34)]:
    cv.arc(x - s, y, s, int(s*0.62), 200, 345, INK, 11)
    cv.arc(x + s, y, s, int(s*0.62), 195, 340, INK, 11)

# sea sparkle + wave crests
rng = sd.LCG(4242)
for _ in range(90):
    x = rng.randint(30, 2010); y = rng.randint(730, 1010)
    ln = rng.randint(26, 90)
    cv.thick_line(x, y, x + ln, y, (190, 240, 248), 7)
for row_y, amp in [(780, 20), (880, 24), (975, 26)]:
    pts = []
    for x in range(-40, 2100, 40):
        pts.append((x, row_y + int(amp * math.sin(x / 150.0 + row_y))))
    for i in range(len(pts) - 1):
        cv.thick_line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1],
                      (225, 250, 252), 13)

# little sailboat, left horizon
cv.polygon([(45, 905), (275, 905), (228, 965), (95, 965)], RED)
cv.thick_line(45, 905, 275, 905, INK, 12)
cv.thick_line(162, 905, 162, 690, BROWN_D, 14)
poly_outline([(174, 705), (174, 885), (272, 885)], WHITE, 8)
poly_outline([(150, 730), (150, 885), (62, 885)], (255, 214, 92), 8)
cv.polygon([(162, 690), (228, 712), (162, 738)], RED)

# foam edge where sea meets sand
for x in range(-30, 2080, 95):
    cv.ellipse(x, 1042 + int(16*math.sin(x/210.0)), 72, 26, (240, 252, 250))
sd.speckle(cv, 0, 1060, W, H, 2600,
           [(255, 240, 190), (232, 176, 96), (250, 220, 150), (214, 156, 80)],
           seed=31, rmin=2, rmax=5)
sd.speckle(cv, 0, 0, W, 700, 500, [(255,255,255), (200,236,252)],
           seed=17, rmin=1, rmax=3)

# ================= ice-cream cart (right) =================
cart_sand = lambda y: sd.vgrad_color(sand, y, 1030, H)
sd.soft_shadow(cv, 1720, 1700, 330, 62, 30, 26, (150, 100, 40), 0.34, cart_sand)
# umbrella canopy: striped wedges
ux, uy, urx, ury = 1660, 800, 355, 215
for k in range(8):
    a0 = math.pi + k * math.pi / 8
    a1 = math.pi + (k + 1) * math.pi / 8
    pts = [(ux, uy)]
    for i in range(7):
        a = a0 + (a1 - a0) * i / 6
        pts.append((ux + urx*math.cos(a), uy + ury*math.sin(a)))
    cv.polygon(pts, RED if k % 2 == 0 else CREAM)
cv.arc(ux, uy, urx, ury, 180, 360, INK, 13)
for k in range(9):  # scalloped rim
    x = ux - urx + k * (2*urx//8)
    cv.ellipse(x, uy + 6, 46, 34, RED if k % 2 == 0 else CREAM,
               outline=INK, ow=7)
cv.thick_line(ux, uy - ury, ux, uy - ury - 70, BROWN_D, 16)
cv.ellipse(ux, uy - ury - 88, 30, 30, YELLOW, outline=INK, ow=8)
cv.thick_line(ux, uy, ux, 1280, BROWN_D, 20)
# cart body
cv.rounded_rect(1425, 1245, 2025, 1625, 42, CREAM, outline=INK, ow=13)
cv.rounded_rect(1425, 1245, 2025, 1370, 42, TEAL, outline=INK, ow=10)
text(1725, 1310, "ICE", 13, WHITE)
# flavour tubs visible in the window
for i, col in enumerate([(255,138,168), (150,230,170), (255,214,92),
                         (170,190,255)]):
    x = 1478 + i * 136
    cv.rounded_rect(x, 1425, x + 112, 1525, 20, col, outline=INK, ow=8)
    cv.ellipse(x + 56, 1428, 50, 20, sd.tint(col, 0.45))
    cv.ellipse(x + 38, 1462, 14, 10, WHITE)
# striped skirt + wheel + handle
for i in range(6):
    x = 1445 + i * 96
    cv.polygon([(x, 1560), (x + 96, 1560), (x + 80, 1650), (x + 16, 1650)],
               RED if i % 2 == 0 else WHITE)
cv.thick_line(1425, 1560, 2025, 1560, INK, 10)
cv.ellipse(1915, 1695, 84, 84, INK)
cv.ellipse(1915, 1695, 58, 58, (255, 214, 92), outline=INK, ow=8)
cv.ellipse(1915, 1695, 20, 20, RED, outline=INK, ow=6)
cv.thick_line(1462, 1625, 1462, 1745, BROWN_D, 22)
cv.thick_line(1425, 1400, 1335, 1330, BROWN_D, 20)
# OPEN sign hanging on the cart
cv.thick_line(1905, 1140, 1905, 1245, BROWN_D, 10)
cv.rounded_rect(1795, 1045, 2015, 1150, 22, YELLOW, outline=INK, ow=10)
text(1905, 1098, "OPEN", 9, RED_D)

# ================= the snowman =================
sd.soft_shadow(cv, 830, 1885, 470, 80, 36, 30, (150, 100, 40), 0.36, cart_sand)
# melt puddle spreading under / around the tub
for cx, cy, rx, ry in [(830, 1905, 560, 95), (430, 1860, 190, 52),
                       (1240, 1875, 210, 56), (830, 1965, 380, 62)]:
    cv.ellipse(cx, cy, rx, ry, (140, 208, 246), outline=INK, ow=8)
for cx, cy, rx, ry in [(700, 1890, 200, 34), (1010, 1935, 150, 26),
                       (480, 1848, 80, 18)]:
    cv.ellipse(cx, cy, rx, ry, (205, 238, 252))

# arms first (behind body): left thumbs-up, right holding the cone
def stick_arm(x0, y0, x1, y1):
    cv.thick_line(x0, y0, x1, y1, INK, 52)
    cv.thick_line(x0, y0, x1, y1, BROWN, 36)
    # twig fingers
    mx, my = (x0 + x1)//2, (y0 + y1)//2
    cv.thick_line(mx, my, mx - 55, my - 85, INK, 26)
    cv.thick_line(mx, my, mx - 55, my - 85, BROWN, 16)
stick_arm(540, 1080, 395, 905)     # left arm up
stick_arm(1115, 1045, 1290, 1035)   # right arm up with cone

# sagging body: wide slumped base + belly, gradient snow
cv.grad_ellipse(830, 1245, 445, 300, (244, 250, 255), SNOW_BOT,
                outline=INK, ow=15)
cv.grad_ellipse(830, 1090, 395, 360, SNOW_TOP, (214, 234, 250),
                outline=INK, ow=15)
# slump folds + shaded side
cv.arc(830, 1180, 330, 210, 25, 155, (168, 204, 238), 20)
cv.arc(830, 1300, 380, 215, 30, 150, (150, 194, 234), 18)
cv.rotated_ellipse(1135, 1140, 80, 235, 18, (206, 230, 250))
# coal buttons (one sliding down the slump!)
for x, y, r in [(962, 1035, 30), (978, 1165, 32), (1002, 1300, 30)]:
    cv.ellipse(x, y, r, r, INK)
    cv.ellipse(x - 9, y - 10, 9, 9, WHITE)
# melt drips running down the belly
for x, y, s in [(520, 1230, 30), (1160, 1210, 34), (1045, 1345, 26)]:
    drop(x, y, s)

# head
cv.grad_ellipse(830, 655, 305, 290, SNOW_TOP, (208, 232, 250),
                outline=INK, ow=15)
cv.rotated_ellipse(1075, 700, 62, 165, 14, (214, 236, 252))  # shade side
# vendor cap: red dome, white stripes, brim
cv.ellipse(830, 452, 305, 165, RED, outline=INK, ow=13)
for dx in (-200, -72, 72, 200):
    cv.rotated_ellipse(830 + dx, 445, 30, 118, dx // 16, CREAM)
cv.rotated_ellipse(830, 405, 95, 82, 0, (244, 92, 96))
cv.ellipse(830, 545, 345, 58, CREAM, outline=INK, ow=12)
cv.ellipse(830, 532, 345, 44, WHITE)
cv.ellipse(830, 300, 42, 42, YELLOW, outline=INK, ow=9)   # cap button
# a drip escaping under the brim
drop(565, 640, 26)
drop(1105, 655, 22)

# face: big eyes glancing at the cone, raised brows, huge grin
cv.arc(688, 612, 62, 40, 195, 335, INK, 17)    # brows
cv.arc(952, 600, 62, 40, 205, 345, INK, 17)
for ex in (700, 955):
    cv.ellipse(ex, 685, 52, 68, WHITE, outline=INK, ow=9)
    cv.ellipse(ex + 20, 678, 27, 38, INK)
    cv.ellipse(ex + 30, 660, 10, 14, WHITE)
# droopy carrot nose (melting, pointing down-right)
poly_outline([(838, 700), (1155, 822), (830, 812)], ORANGE, 11)
for t in (0.35, 0.6, 0.82):
    x = 838 + (1155 - 838) * t
    cv.thick_line(x, 700 + 122*t + 10, x - 14, 812 - 4*t, (198, 92, 24), 11)
# open grin with tongue
cv.ellipse(805, 855, 138, 82, (122, 44, 52), outline=INK, ow=11)
cv.ellipse(805, 895, 92, 42, PINK)
cv.arc(805, 838, 120, 66, 8, 172, WHITE, 30)   # teeth band
cv.ellipse(565, 800, 72, 44, (255, 168, 178))  # cheeks
cv.ellipse(1048, 862, 58, 36, (255, 168, 178))
# sweat / melt drops flying off
for x, y, s in [(455, 560, 30), (1215, 520, 34), (1250, 700, 26),
                (430, 740, 24)]:
    drop(x, y, s)
cv.arc(470, 650, 95, 130, 120, 235, (120, 196, 240), 13)   # motion arcs
cv.arc(1200, 640, 95, 130, -55, 60, (120, 196, 240), 13)

# flower lei around the neck
lei_cols = [PINK, YELLOW, (255, 120, 90), (190, 150, 255), (120, 220, 190)]
for i in range(11):
    a = math.radians(18 + i * 14.4)
    x = int(830 + 295 * math.cos(a)); y = int(905 + 120 * math.sin(a))
    flower(x, y, 40, lei_cols[i % len(lei_cols)])

# ---- THE GAG: giant DAY 1 badge pinned to his chest ----
bx, by, br = 618, 1168, 172
# proud rosette ribbon tails tucked under the badge
poly_outline([(bx - 95, by + 105), (bx - 18, by + 135), (bx - 48, by + 268),
              (bx - 92, by + 228), (bx - 138, by + 262)], RED, 10)
poly_outline([(bx + 95, by + 105), (bx + 18, by + 135), (bx + 48, by + 268),
              (bx + 92, by + 228), (bx + 138, by + 262)], (255, 120, 90), 10)
cv.ellipse(bx + 14, by + 18, br, br, (168, 204, 238))  # flat offset shadow
cv.ellipse(bx, by, br, br, YELLOW, outline=INK, ow=14)
cv.ellipse(bx, by, br - 34, br - 34, (255, 216, 92), outline=RED, ow=12)
text(bx, by - 62, "DAY", 13, RED_D)
text(bx, by + 56, "1", 25, RED_D)
cv.ellipse(bx - 58, by - 118, 30, 18, (255, 240, 190))  # badge shine

# left mitten: thumbs up ("I'm fine!")
cv.rotated_ellipse(432, 805, 46, 88, 10, WHITE, outline=INK, ow=11)
cv.ellipse(372, 885, 86, 86, WHITE, outline=INK, ow=12)
cv.arc(378, 885, 50, 54, 200, 335, (168, 204, 238), 12)
cv.arc(410, 845, 34, 30, 180, 320, (168, 204, 238), 10)

# right hand + triple-scoop cone held high (the product is perfect,
# the seller is not)
cone_x, cone_y = 1360, 875
poly_outline([(cone_x - 102, cone_y), (cone_x + 102, cone_y),
              (cone_x, cone_y + 300)], (222, 160, 84), 11)
for i in range(-2, 3):  # waffle cross-hatch, kept inside the cone
    cv.thick_line(cone_x + i*38, cone_y + 16,
                  cone_x + i*13 - 26, cone_y + 205, (176, 116, 52), 9)
    cv.thick_line(cone_x + i*38, cone_y + 16,
                  cone_x + i*13 + 26, cone_y + 205, (176, 116, 52), 9)
scoops = [(cone_x, cone_y - 78, 118, (255, 138, 168)),
          (cone_x - 10, cone_y - 238, 102, (150, 230, 170)),
          (cone_x + 6, cone_y - 378, 86, (255, 246, 230))]
for x, y, r, col in scoops:
    cv.grad_ellipse(x, y, r, int(r*0.92), sd.tint(col, 0.35), col,
                    outline=INK, ow=11)
    cv.ellipse(x - r//3, y - r//3, r//4, r//5, WHITE)
    for dx in (-r//2, r//2):   # soft drippy scoop edge
        cv.ellipse(x + dx, y + int(r*0.82), 22, 34, col)
cv.ellipse(cone_x + 6, cone_y - 482, 32, 32, RED, outline=INK, ow=8)  # cherry
sd.bezier(cv, (cone_x + 6, cone_y - 505), (cone_x + 48, cone_y - 572),
          (cone_x + 88, cone_y - 552), (cone_x + 96, cone_y - 598),
          BROWN_D, 10)
for dx, dy in [(-42, -392), (34, -338), (-24, -248), (46, -190), (-52, -105)]:
    cv.thick_line(cone_x + dx, cone_y + dy, cone_x + dx + 18,
                  cone_y + dy + 9, RED, 11)   # sprinkles
cv.ellipse(1282, 988, 62, 70, WHITE, outline=INK, ow=12)  # gripping mitten
cv.arc(1282, 994, 36, 42, 200, 335, (168, 204, 238), 11)

# ================= ice tub he's standing in =================
tub_top, tub_bot = 1405, 1865
poly_outline([(455, tub_top), (1205, tub_top), (1135, tub_bot),
              (525, tub_bot)], (64, 170, 216), 14)
# tub shading + vertical ribs
cv.polygon([(455, tub_top), (640, tub_top), (610, tub_bot), (525, tub_bot)],
           (110, 200, 238))
cv.polygon([(1010, tub_top), (1205, tub_top), (1135, tub_bot), (990, tub_bot)],
           (40, 140, 192))
for i in range(7):
    x = 560 + i * 92
    cv.thick_line(x, tub_top + 30, x - 14, tub_bot - 30, (36, 128, 178), 13)
# rim + ice surface
cv.ellipse(830, tub_top, 385, 82, (226, 246, 255), outline=INK, ow=13)
cv.ellipse(830, tub_top - 6, 340, 62, (196, 234, 252))
# ice cubes piled around his waist
rng2 = sd.LCG(99)
for _ in range(32):
    x = rng2.randint(500, 1160)
    y = tub_top + rng2.randint(-74, 42) - int(38 * (1 - abs(x - 830)/360.0))
    s = rng2.randint(30, 54)
    cv.rounded_rect(x - s, y - s//2, x + s, y + s//2, 14,
                    (238, 250, 255), outline=INK, ow=6)
    cv.thick_line(x - s + 12, y - s//2 + 12, x + s - 18, y - s//2 + 12,
                  (170, 216, 246), 8)
    cv.ellipse(x - s//3, y, 10, 7, WHITE)
# meltwater streaks spilling down the tub front
for x, ln in [(585, 300), (760, 390), (980, 330), (1090, 240)]:
    cv.rounded_rect(x - 17, tub_top + 55, x + 17, tub_top + 55 + ln, 17,
                    (168, 222, 250))
    cv.ellipse(x, tub_top + 62 + ln, 26, 34, (168, 222, 250),
               outline=INK, ow=6)
# big ICE label
cv.rounded_rect(672, 1585, 988, 1745, 34, WHITE, outline=INK, ow=12)
text(830, 1665, "ICE", 17, (24, 120, 190))
flower(655, 1605, 30, PINK)
flower(1005, 1605, 30, (255, 120, 90))

# ================= beach props =================
# beach ball, bottom-left
sd.soft_shadow(cv, 240, 1870, 150, 40, 18, 16, (150, 100, 40), 0.32, cart_sand)
cv.ellipse(240, 1755, 142, 142, WHITE, outline=INK, ow=12)
for col, a0 in [(RED, -90), (YELLOW, 30), (TEAL, 150)]:
    pts = [(240, 1755)]
    for i in range(9):
        a = math.radians(a0 + i * 15)
        pts.append((240 + 142*math.cos(a), 1755 + 142*math.sin(a)))
    cv.polygon(pts, col)
cv.ellipse(240, 1755, 142, 142, WHITE)  # reset then redraw clean wedges
for col, a0 in [(RED, -90), (YELLOW, 30), (TEAL, 150)]:
    pts = [(240, 1755)]
    for i in range(9):
        a = math.radians(a0 + i * 15)
        pts.append((240 + 138*math.cos(a), 1755 + 138*math.sin(a)))
    cv.polygon(pts, col)
cv.arc(240, 1755, 142, 142, 0, 360, INK, 12)
cv.ellipse(240, 1755, 34, 34, WHITE, outline=INK, ow=8)
cv.ellipse(185, 1685, 34, 22, WHITE)
# bucket + spade
poly_outline([(95, 1435), (285, 1435), (258, 1605), (122, 1605)], RED, 11)
cv.ellipse(190, 1435, 98, 26, (255, 214, 160), outline=INK, ow=9)
cv.arc(190, 1420, 92, 78, 180, 360, YELLOW, 15)
cv.thick_line(295, 1555, 385, 1645, TEAL, 28)
cv.rotated_ellipse(418, 1692, 40, 62, -38, TEAL, outline=INK, ow=10)
# starfish + shells scattered
def starfish(x, y, s, col):
    pts = []
    for k in range(10):
        a = -math.pi/2 + k * math.pi/5
        r = s if k % 2 == 0 else int(s*0.45)
        pts.append((x + r*math.cos(a), y + r*math.sin(a)))
    poly_outline(pts, col, 8)
    cv.ellipse(x, y, s//4, s//4, sd.tint(col, 0.4))
starfish(420, 1965, 78, ORANGE)
starfish(1470, 1960, 62, PINK)
for x, y, col in [(620, 2010, (255, 190, 200)), (1180, 2005, (255, 226, 170)),
                  (1700, 1880, (210, 190, 255)), (300, 1990, (255, 210, 180))]:
    cv.ellipse(x, y, 52, 38, col, outline=INK, ow=8)
    for dx in (-28, 0, 28):
        cv.thick_line(x + dx, y - 30, x + dx//2, y + 30, sd.shade(col, 0.78), 7)
# crab customer, front-right, waving a claw at the new seller
cx0, cy0 = 1420, 1815
for sgn in (-1, 1):
    for i in range(3):
        cv.thick_line(cx0 + sgn*70, cy0 + 25 + i*8,
                      cx0 + sgn*(150 + i*18), cy0 + 78 + i*22, RED_D, 20)
cv.grad_ellipse(cx0, cy0, 105, 72, (255, 120, 92), RED, outline=INK, ow=11)
cv.ellipse(cx0 - 38, cy0 - 88, 26, 30, WHITE, outline=INK, ow=8)
cv.ellipse(cx0 + 38, cy0 - 88, 26, 30, WHITE, outline=INK, ow=8)
cv.ellipse(cx0 - 38, cy0 - 84, 12, 15, INK)
cv.ellipse(cx0 + 38, cy0 - 84, 12, 15, INK)
cv.arc(cx0, cy0 + 8, 44, 30, 15, 165, INK, 11)
cv.ellipse(cx0 - 68, cy0 + 22, 26, 16, (255, 170, 150))
cv.ellipse(cx0 + 68, cy0 + 22, 26, 16, (255, 170, 150))
# raised claw
cv.thick_line(cx0 - 85, cy0 - 30, cx0 - 160, cy0 - 120, RED_D, 30)
cv.ellipse(cx0 - 178, cy0 - 150, 56, 66, (255, 120, 92), outline=INK, ow=10)
cv.polygon([(cx0 - 178, cy0 - 215), (cx0 - 128, cy0 - 168),
            (cx0 - 205, cy0 - 150)], (255, 244, 214))
cv.ellipse(cx0 + 165, cy0 + 55, 48, 56, (255, 120, 92), outline=INK, ow=10)
# tiny cone in the crab's other claw
poly_outline([(cx0 + 140, cy0 - 5), (cx0 + 195, cy0 - 5),
              (cx0 + 168, cy0 + 80)], (222, 160, 84), 7)
cv.ellipse(cx0 + 168, cy0 - 38, 40, 36, (150, 230, 170), outline=INK, ow=8)

sparkles([(520, 300, 26), (1330, 420, 30), (1800, 300, 24),
          (240, 1150, 24), (1960, 930, 22), (1150, 240, 20)])
# final grain over everything (light, keeps colours rich not dirty)
sd.speckle(cv, 0, 0, W, H, 1800,
           [(255, 255, 255), (210, 232, 250), (255, 238, 200)],
           seed=7, rmin=1, rmax=3)

sd.save(cv, sd.output_path("entry.png"), 1024, 1024)
