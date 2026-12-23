# Entry for make.fun "Corgi Astronaut Slurping Ramen in Zero Gravity".
# Draws one original 1024x1024 picture with the Python standard library
# only (own rasteriser + PNG encoder) and writes /output/entry.png.
# Locally: MAKEFUN_OUTPUT_DIR=out python3 main.py
import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0 or not (0 <= y < H):
        return
    i = (y * W + x0) * 3
    px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, wdt, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            d = math.hypot(x - cx, y - cy)
            if r - wdt <= d <= r:
                put(x, y, c)


def line(x0, y0, x1, y1, wdt, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if y0 != y1 and min(y0, y1) <= y < max(y0, y1):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(y, a, b, c)


def rrect(x0, y0, x1, y1, r, c):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, c)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        circle(cx, cy, r, c)
    # trim corners back to background is skipped: suit parts sit on space,
    # so draw order keeps corners hidden behind later shapes where needed.


# --- space backdrop -------------------------------------------------------
for y in range(H):
    t = y / H
    span(y, 0, W - 1, (int(10 + 18 * t), int(14 + 10 * t), int(38 + 30 * (1 - t))))
rng = random.Random(7)
for _ in range(420):
    x, y = rng.randrange(W), rng.randrange(H)
    b = rng.choice([120, 170, 220, 255])
    put(x, y, (b, b, min(255, b + 20)))
    if rng.random() < 0.12:
        put(x + 1, y, (b, b, b)); put(x, y + 1, (b, b, b))

# --- round window with Earth, upper right ---------------------------------
circle(790, 250, 215, (52, 58, 74))
circle(790, 250, 196, (16, 60, 120))
ellipse(730, 205, 95, 62, (46, 160, 90))     # continents
ellipse(845, 300, 80, 52, (52, 175, 95))
ellipse(700, 320, 52, 34, (70, 185, 105))
for cx, cy, rx in [(720, 180, 70), (830, 250, 84), (760, 345, 64), (665, 265, 44)]:
    ellipse(cx, cy, rx, 17, (235, 245, 255))  # clouds
ring(790, 250, 215, 16, (150, 160, 180))
ring(790, 250, 196, 5, (210, 220, 235))
for a in range(0, 360, 45):                   # rivets
    circle(790 + 206 * math.cos(math.radians(a)), 250 + 206 * math.sin(math.radians(a)), 7, (90, 98, 116))

# --- corgi astronaut, centre ----------------------------------------------
WHITE = (242, 244, 248); SHADE = (205, 212, 224); ORANGE = (232, 150, 62)
CREAM = (252, 238, 214); DARK = (38, 30, 26); PINK = (244, 140, 150)
rrect(215, 430, 330, 690, 40, SHADE)          # backpack
rrect(235, 460, 310, 560, 24, (170, 180, 198))
circle(272, 505, 17, (220, 70, 70)); circle(272, 550, 12, (70, 190, 120))
ellipse(450, 640, 165, 185, WHITE)            # suit body
ellipse(450, 700, 120, 130, (250, 250, 252))  # belly
rrect(385, 585, 515, 675, 22, SHADE)          # chest panel
circle(420, 618, 15, (220, 70, 70)); circle(462, 618, 15, (245, 190, 60)); circle(492, 618, 12, (70, 190, 120))
rrect(405, 645, 495, 662, 8, (90, 120, 170))
line(330, 600, 225, 720, 74, WHITE)           # left arm drifting
circle(218, 728, 40, WHITE); circle(218, 728, 40, WHITE)
line(565, 585, 690, 500, 74, WHITE)           # right arm toward bowl
circle(700, 492, 40, WHITE)
line(380, 800, 320, 905, 82, WHITE)           # legs
line(525, 800, 600, 900, 82, WHITE)
ellipse(310, 918, 58, 34, (220, 80, 80))      # boots
ellipse(612, 912, 58, 34, (220, 80, 80))
poly([(360, 455), (300, 300), (395, 330)], ORANGE)   # ears
poly([(540, 455), (605, 300), (505, 330)], ORANGE)
poly([(355, 425), (325, 340), (380, 360)], PINK)
poly([(545, 425), (578, 340), (520, 360)], PINK)
circle(450, 445, 138, ORANGE)                 # head
ellipse(450, 520, 86, 66, CREAM)              # muzzle blaze
ellipse(450, 408, 52, 74, CREAM)              # forehead blaze
circle(398, 452, 17, DARK); circle(502, 452, 17, DARK)      # eyes
circle(404, 446, 6, (255, 255, 255)); circle(508, 446, 6, (255, 255, 255))
ellipse(450, 505, 26, 19, DARK)               # nose
ellipse(450, 552, 30, 20, PINK)               # tongue out, slurping
ring(450, 445, 168, 13, (190, 205, 225))      # helmet rim
for a in range(200, 320, 6):                  # glass highlight arc
    circle(450 + 152 * math.cos(math.radians(a)), 445 + 152 * math.sin(math.radians(a)), 7, (225, 240, 255))

# --- floating ramen bowl, lower right of the corgi -------------------------
NOODLE = (250, 214, 130)
for i in range(9):                            # noodle strands to the mouth
    x0 = 655 + i * 13
    pts = [(x0 + 16 * math.sin((y - 560) / 46 + i), y) for y in range(560, 640, 8)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        line(ax, ay, bx, by, 7, NOODLE)
line(600, 560, 468, 548, 7, NOODLE)           # strand reaching the tongue
line(640, 585, 478, 560, 6, NOODLE)
ellipse(712, 648, 132, 30, (250, 226, 160))   # broth surface
ellipse(712, 642, 108, 22, NOODLE)
circle(660, 640, 24, (255, 250, 235)); circle(660, 640, 12, (250, 180, 60))  # egg
ellipse(770, 638, 30, 13, (90, 190, 110))     # greens
poly([(582, 652), (842, 652), (792, 770), (632, 770)], (200, 60, 70))  # bowl
ellipse(712, 770, 82, 20, (160, 44, 54))
rrect(668, 782, 756, 800, 8, (140, 38, 48))
line(700, 492, 790, 610, 11, (150, 100, 60))  # chopsticks in paw
line(716, 486, 822, 598, 11, (170, 115, 70))
for i in range(6):                            # lifted noodle bundle
    x0 = 782 + i * 8
    pts = [(x0 + 10 * math.sin((y - 596) / 30 + i * 1.7), y) for y in range(596, 652, 7)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        line(ax, ay, bx, by, 6, NOODLE)
ellipse(352, 512, 26, 15, (248, 170, 150))    # blush cheeks
ellipse(548, 512, 26, 15, (248, 170, 150))
for cx, cy in [(585, 700), (855, 560), (880, 690), (540, 330), (150, 250), (905, 820)]:
    circle(cx, cy, 9, (170, 215, 255))        # drifting broth droplets
    circle(cx - 3, cy - 3, 3, (255, 255, 255))
for cx, cy in [(140, 820), (920, 470), (120, 520)]:   # sparkles
    line(cx - 18, cy, cx + 18, cy, 6, (255, 230, 150))
    line(cx, cy - 18, cx, cy + 18, 6, (255, 230, 150))

# --- write PNG -------------------------------------------------------------
raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, "entry.png"), "wb") as f:
    f.write(png)
print("wrote entry.png", len(png), "bytes")
