#!/usr/bin/env python3
"""A cat secretly running a Christmas bakery at midnight.

Deterministic editorial illustration, stdlib + Pillow only.
Rendered at 2048x2048 (supersample S=2 over a 1024 logical canvas)
and downscaled with LANCZOS to a 1024x1024 PNG. No text anywhere:
every label, the clock face and the flour sack stay blank.
"""
import glob
import io
import math
import os
import random
import sys

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:  # vendor fallback: unpack the bundled wheel first
    import tempfile
    import zipfile
    _here = os.path.dirname(os.path.abspath(__file__))
    for _whl in sorted(glob.glob(os.path.join(_here, "vendor", "pillow-*.whl"))):
        _dest = tempfile.mkdtemp(prefix="pillow-vendor-")
        with zipfile.ZipFile(_whl) as _zf:
            _zf.extractall(_dest)
        sys.path.insert(0, _dest)
    from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = 1024                   # logical canvas
PX = W * S                 # render canvas
RNG = random.Random(20261223)

# ---- palette: warm amber / red / green against blue night -------------
WALL_TOP = (74, 38, 34)
WALL_BOT = (122, 64, 40)
FLOOR_A = (96, 58, 36)
FLOOR_B = (78, 46, 30)
NIGHT_TOP = (18, 34, 74)
NIGHT_BOT = (44, 78, 128)
WOOD = (146, 92, 52)
WOOD_D = (104, 62, 36)
WOOD_L = (182, 124, 74)
CREAM = (250, 238, 214)
PAPER = (244, 226, 196)
RED = (178, 44, 44)
RED_D = (128, 30, 34)
GREEN = (46, 110, 66)
GREEN_D = (30, 78, 48)
GREEN_L = (84, 150, 92)
AMBER = (246, 176, 76)
GLOW = (255, 196, 96)
CAT = (148, 152, 164)
CAT_D = (104, 108, 124)
CAT_DD = (76, 80, 96)
CAT_L = (196, 200, 210)
BELLY = (224, 226, 232)
PINK = (238, 150, 158)
INK = (38, 30, 34)
WHITE = (255, 252, 246)
FLOUR = (252, 248, 238)
DOUGH = (240, 206, 150)
CRUST = (196, 124, 56)
GINGER = (168, 102, 52)
CHOCO = (92, 54, 36)
SILVER = (198, 204, 214)
SILVER_D = (140, 148, 164)


def sc(v):
    return v * S


def box(b):
    return [sc(b[0]), sc(b[1]), sc(b[2]), sc(b[3])]


def pts(p):
    return [(sc(x), sc(y)) for x, y in p]


class Pen:
    """Thin logical-coordinate wrapper over an ImageDraw."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def ellipse(self, b, fill=None, outline=None, width=1):
        self.d.ellipse(box(b), fill=fill, outline=outline, width=sc(width))

    def rect(self, b, fill=None, outline=None, width=1):
        self.d.rectangle(box(b), fill=fill, outline=outline, width=sc(width))

    def rrect(self, b, r, fill=None, outline=None, width=1):
        self.d.rounded_rectangle(box(b), radius=sc(r), fill=fill,
                                 outline=outline, width=sc(width))

    def poly(self, p, fill=None, outline=None, width=1):
        self.d.polygon(pts(p), fill=fill, outline=outline)
        if outline and width > 1:
            self.line(p + [p[0]], outline, width)

    def line(self, p, fill, width=3, joint="curve"):
        self.d.line(pts(p), fill=fill, width=sc(width), joint=joint)

    def arc(self, b, a0, a1, fill, width=3):
        self.d.arc(box(b), a0, a1, fill=fill, width=sc(width))

    def pieslice(self, b, a0, a1, fill=None, outline=None, width=1):
        self.d.pieslice(box(b), a0, a1, fill=fill, outline=outline,
                        width=sc(width))

    def chord(self, b, a0, a1, fill=None):
        self.d.chord(box(b), a0, a1, fill=fill)

    def dot(self, cx, cy, r, fill):
        self.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill)


def vgradient(size, top, bottom):
    """Vertical gradient image of the given pixel size."""
    strip = Image.new("RGB", (1, size[1]))
    px = strip.load()
    for y in range(size[1]):
        t = y / max(1, size[1] - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                         for i in range(3))
    return strip.resize(size)


def layer():
    return Image.new("RGBA", (PX, PX), (0, 0, 0, 0))


def paste_rot(base, sprite, cx, cy, angle):
    """Paste a logical-size RGBA sprite centred at (cx, cy), rotated."""
    rot = sprite.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(rot, (int(sc(cx) - rot.width / 2),
                               int(sc(cy) - rot.height / 2)))


def soft_shadow(base, b, alpha=90, blur=14):
    sh = layer()
    Pen(sh).ellipse(b, fill=(20, 10, 8, alpha))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(sc(blur))))


def glow(base, cx, cy, r, color=GLOW, alpha=110):
    gl = layer()
    Pen(gl).dot(cx, cy, r, color + (alpha,))
    base.alpha_composite(gl.filter(ImageFilter.GaussianBlur(sc(r * 0.55))))


# ======================================================================
# Background: wall, floor, snowy window, shelves, oven, lights, clock
# ======================================================================
def draw_room(img):
    img.paste(vgradient((PX, PX), WALL_TOP, WALL_BOT), (0, 0))
    p = Pen(img)
    # wall panelling lines
    for x in range(64, W, 128):
        p.line([(x, 0), (x, 800)], (0, 0, 0, 46), 3)
    # floor with perspective planks
    p.rect((0, 806, W, W), fill=FLOOR_A)
    for i in range(9):
        y = 820 + i * 26
        p.line([(0, y), (W, y)], FLOOR_B, 3)
    for i in range(-4, 13):
        p.line([(512 + i * 90, 806), (512 + i * 150, W)], FLOOR_B, 3)
    p.rect((0, 796, W, 812), fill=WOOD_D)          # skirting shadow line
    # warm pool of light on the floor
    glow(img, 512, 900, 330, GLOW, 46)


def draw_window(img):
    p = Pen(img)
    glow(img, 185, 255, 210, (120, 170, 255), 40)
    # arched frame
    p.rrect((48, 62, 322, 448), 34, fill=WOOD_D)
    p.rrect((62, 76, 308, 434), 26, fill=WOOD)
    night = vgradient((sc(232), sc(344)), NIGHT_TOP, NIGHT_BOT)
    mask = Image.new("L", night.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, night.width, night.height], radius=sc(20), fill=255)
    img.paste(night, (sc(69), sc(83)), mask)
    q = Pen(img)
    # moon + halo
    glow(img, 248, 150, 52, (220, 232, 255), 90)
    q.dot(248, 150, 30, (244, 240, 220))
    q.dot(236, 142, 26, NIGHT_TOP + (255,))
    # rooftops + pine silhouettes
    q.poly([(69, 427), (69, 372), (130, 336), (196, 372), (196, 427)],
           fill=(24, 40, 76))
    q.poly([(180, 427), (180, 388), (242, 356), (301, 388), (301, 427)],
           fill=(18, 32, 64))
    for cx, base, h in ((104, 392, 74), (272, 404, 60)):
        for k in range(3):
            wdt = 30 - k * 7
            y0 = base - k * (h // 3)
            q.poly([(cx - wdt, y0), (cx + wdt, y0), (cx, y0 - h // 2)],
                   fill=(16, 44, 52))
    # falling snow, seeded
    for _ in range(150):
        x = RNG.uniform(76, 294)
        y = RNG.uniform(90, 420)
        r = RNG.uniform(1.6, 4.2)
        q.dot(x, y, r, (240, 246, 255, RNG.randint(120, 235)))
    # mullions + snowy sill
    q.rect((178, 83, 192, 427), fill=WOOD_D)
    q.rect((69, 246, 301, 260), fill=WOOD_D)
    q.rrect((40, 438, 330, 466), 12, fill=WOOD)
    q.rrect((48, 430, 322, 452), 11, fill=(238, 244, 252))
    for x in (92, 150, 222, 282):
        q.dot(x, 438, RNG.uniform(10, 17), (238, 244, 252))
    # tiny candle jar on the sill
    q.rrect((262, 398, 292, 434), 6, fill=(255, 214, 140, 200))
    glow(img, 277, 412, 34, GLOW, 120)
    q.dot(277, 412, 6, (255, 240, 200))


def draw_wreath_and_clock(img):
    p = Pen(img)
    # wreath on the wall left of the cat
    cx, cy = 372, 286
    for i in range(26):
        a = i / 26 * math.tau
        x, y = cx + 52 * math.cos(a), cy + 52 * math.sin(a)
        p.dot(x, y, 21, GREEN_D if i % 2 else GREEN)
        p.dot(x - 5, y - 6, 9, GREEN_L)
    for i in range(11):
        a = RNG.uniform(0, math.tau)
        p.dot(cx + 52 * math.cos(a), cy + 52 * math.sin(a), 6, RED)
    p.poly([(cx, cy + 62), (cx - 30, cy + 44), (cx - 26, cy + 80)],
           fill=RED)
    p.poly([(cx, cy + 62), (cx + 30, cy + 44), (cx + 26, cy + 80)],
           fill=RED_D)
    p.dot(cx, cy + 62, 9, RED_D)
    # wall clock, no numerals: both hands straight up = midnight
    cx, cy, r = 372, 118, 52
    soft_shadow(img, (cx - r, cy - r + 8, cx + r, cy + r + 8), 80, 8)
    p = Pen(img)
    p.dot(cx, cy, r, WOOD_D)
    p.dot(cx, cy, r - 8, CREAM)
    for i in range(12):                       # plain tick marks only
        a = i / 12 * math.tau
        p.line([(cx + (r - 18) * math.sin(a), cy - (r - 18) * math.cos(a)),
                (cx + (r - 13) * math.sin(a), cy - (r - 13) * math.cos(a))],
               WOOD_D, 3)
    p.line([(cx, cy), (cx, cy - 26)], INK, 7)          # hour hand
    p.line([(cx, cy), (cx + 3, cy - 38)], RED_D, 5)    # minute hand
    p.dot(cx, cy, 6, INK)


def cupcake(p, cx, cy, s, frosting):
    p.poly([(cx - 17 * s, cy), (cx + 17 * s, cy),
            (cx + 12 * s, cy + 26 * s), (cx - 12 * s, cy + 26 * s)],
           fill=RED if s > 0.9 else GREEN)
    for dx, dy, r in ((-11, -4, 11), (11, -4, 11), (0, -13, 13)):
        p.dot(cx + dx * s, cy + dy * s, r * s, frosting)
    p.dot(cx, cy - 27 * s, 6 * s, RED)                  # cherry


def draw_shelves(img):
    p = Pen(img)
    for sy in (196, 306):
        soft_shadow(img, (700, sy + 34, 986, sy + 58), 70, 8)
        p = Pen(img)
        p.rrect((698, sy + 26, 988, sy + 42), 6, fill=WOOD)
        p.rrect((698, sy + 26, 988, sy + 33), 6, fill=WOOD_L)
        for bx in (724, 950):
            p.poly([(bx, sy + 42), (bx + 22, sy + 42), (bx, sy + 66)],
                   fill=WOOD_D)
    # top shelf: layer cake, pie, jars with blank labels
    p.ellipse((716, 168, 806, 196), fill=SILVER)
    p.rect((752, 188, 770, 200), fill=SILVER_D)
    p.rrect((724, 118, 798, 172), 8, fill=(250, 226, 232))
    p.rrect((724, 118, 798, 140), 8, fill=RED)
    for x in (740, 761, 782):
        p.dot(x, 112, 8, RED)
        p.dot(x - 3, 109, 3, (255, 170, 170))
    p.ellipse((816, 150, 900, 196), fill=SILVER_D)
    p.ellipse((824, 148, 892, 188), fill=CRUST)
    for i in range(4):
        p.line([(836 + i * 14, 156), (848 + i * 14, 180)], GINGER, 6)
    for jx, fill in ((914, (232, 120, 90)), (952, (150, 190, 110))):
        p.rrect((jx, 128, jx + 30, 196), 7, fill=fill)
        p.rrect((jx - 2, 118, jx + 32, 132), 5, fill=WOOD_D)
        p.ellipse((jx + 5, 150, jx + 25, 176), fill=PAPER)   # blank label
    # lower shelf: cupcakes + stacked plates + small cake
    for i, fr in enumerate(((250, 226, 232), CREAM, (196, 226, 200),
                            (250, 214, 170))):
        cupcake(p, 736 + i * 52, 286, 1.0, fr)
    for i in range(4):
        p.ellipse((946, 306 - i * 9, 984, 320 - i * 9), fill=CREAM,
                  outline=SILVER_D, width=2)
    p.rrect((896, 262, 944, 308), 7, fill=CHOCO)
    p.rrect((896, 262, 944, 278), 7, fill=CREAM)
    p.dot(920, 256, 7, RED)


def draw_oven(img):
    p = Pen(img)
    soft_shadow(img, (726, 786, 992, 830), 90, 12)
    p = Pen(img)
    p.rrect((728, 438, 990, 806), 20, fill=(88, 52, 44))
    p.rrect((728, 438, 990, 478), 20, fill=(112, 66, 54))
    p.rect((728, 466, 990, 480), fill=(70, 40, 34))
    # stovetop kettle
    p.ellipse((788, 396, 876, 448), fill=SILVER_D)
    p.ellipse((788, 396, 876, 448), outline=INK, width=2)
    p.arc((806, 372, 858, 414), 180, 360, INK, 6)
    p.poly([(788, 420), (756, 398), (766, 388), (796, 406)], fill=SILVER_D)
    p.dot(832, 394, 8, INK)
    for _ in range(3):                                   # steam curls
        x = RNG.uniform(812, 852)
        p.arc((x, 336, x + 26, 372), 200, 340, (255, 255, 255, 130), 4)
    # knobs: plain dots, no markings
    for kx in (776, 832, 888, 944):
        p.dot(kx, 500, 13, INK)
        p.dot(kx - 4, 496, 4, SILVER)
    # glowing oven window with rising loaves inside
    glow(img, 859, 640, 190, (255, 140, 50), 96)
    p = Pen(img)
    p.rrect((756, 532, 962, 748), 22, fill=INK)
    fire = vgradient((sc(186), sc(196)), (255, 196, 92), (226, 96, 32))
    mask = Image.new("L", fire.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, fire.width, fire.height], radius=sc(16), fill=255)
    img.paste(fire, (sc(766), sc(542)), mask)
    q = Pen(img)
    for lx, ly, lw in ((786, 668, 74), (862, 660, 80)):
        q.chord((lx, ly - 40, lx + lw, ly + 34), 180, 360, fill=CRUST)
        q.rect((lx, ly - 3, lx + lw, ly + 16), fill=CRUST)
        for k in range(3):
            q.line([(lx + 14 + k * 22, ly - 30), (lx + 24 + k * 22, ly - 14)],
                   DOUGH, 5)
    q.rect((766, 690, 952, 700), fill=(120, 52, 24))
    for fx in range(782, 946, 26):                       # flame tongues
        q.poly([(fx, 738), (fx + 11, 738), (fx + 5, 712)],
               fill=(255, 214, 110, 210))
    q.rrect((756, 532, 962, 748), 22, outline=(52, 34, 30), width=6)
    q.line([(782, 560), (828, 640)], (255, 255, 255, 70), 12)   # glass glint
    # handle + hanging mitt
    p.rrect((764, 758, 954, 774), 8, fill=SILVER_D)
    p.poly([(716, 520), (746, 520), (750, 586), (712, 586)], fill=GREEN)
    p.dot(731, 592, 20, GREEN_D)
    p.line([(716, 544), (748, 544)], CREAM, 5)


def draw_string_lights(img):
    bulbs = []
    for (x0, y0, x1, y1, sag) in ((30, 26, 520, 14, 66),
                                  (520, 14, 994, 30, 60)):
        pts_line = []
        for i in range(41):
            t = i / 40
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            pts_line.append((x, y))
            if i % 4 == 2:
                bulbs.append((x, y))
        Pen(img).line(pts_line, (30, 22, 24, 220), 3)
    cols = [AMBER, RED, GREEN_L, (255, 226, 160)]
    for i, (x, y) in enumerate(bulbs):
        glow(img, x, y + 14, 30, cols[i % 4], 105)
    p = Pen(img)
    for i, (x, y) in enumerate(bulbs):
        p.rect((x - 4, y, x + 4, y + 9), fill=INK)
        p.dot(x, y + 17, 9, cols[i % 4])
        p.dot(x - 3, y + 14, 3, WHITE)


def draw_wall_extras(img):
    p = Pen(img)
    p.line([(84, 502), (308, 502)], WOOD_D, 8)           # utensil rail
    for cx, r in ((122, 34), (196, 27), (262, 31)):      # hanging pans
        p.line([(cx, 502), (cx, 502 + 26)], INK, 7)
        p.dot(cx, 502 + 26 + r, r, SILVER_D)
        p.dot(cx, 502 + 26 + r, r - 9, (104, 112, 128))
        p.dot(cx - r // 3, 502 + 18 + r, 7, (226, 232, 240, 160))
    for i in range(15):                                  # pine garland
        t = i / 14
        x = 70 + 250 * t
        y = 646 + 40 * 4 * t * (1 - t)
        p.dot(x, y, 14, GREEN if i % 2 else GREEN_D)
        if i % 3 == 1:
            p.dot(x, y + 8, 6, RED)
        if i % 4 == 2:
            p.dot(x, y - 4, 5, AMBER)


def draw_door_crack(img):
    """A door at the far right edge, ajar: thin warm light in the crack.

    Sits in the narrow wall strip beside the oven (x > 990), so it
    reads as the way in without touching the oven, shelves or counter.
    The cat's sideways glance points here.
    """
    glow(img, 1014, 580, 56, (255, 214, 140), 70)
    p = Pen(img)
    p.rect((994, 344, W, 806), fill=(66, 40, 30))        # door slab edge
    p.rect((994, 344, 1002, 806), fill=WOOD_D)           # lit door stile
    p.rrect((1004, 392, 1022, 560), 6, outline=(46, 28, 22), width=4)
    p.rrect((1004, 596, 1022, 756), 6, outline=(46, 28, 22), width=4)
    # the crack itself: a slim wedge of hallway light
    p.poly([(1013, 352), (1019, 358), (1019, 798), (1013, 804)],
           fill=(255, 228, 164))
    p.line([(1016, 360), (1016, 796)], (255, 244, 204), 3)
    p.dot(1000, 584, 7, AMBER)                           # knob
    p.dot(998, 582, 2.5, WHITE)


# ======================================================================
# The cat
# ======================================================================
def chef_hat_sprite():
    sp = Image.new("RGBA", (sc(340), sc(230)), (0, 0, 0, 0))
    p = Pen(sp)
    for cx, cy, r in ((95, 108, 62), (170, 76, 74), (248, 104, 64),
                      (132, 128, 58), (214, 128, 58)):
        p.dot(cx, cy, r, (232, 228, 222))                # shaded side
    for cx, cy, r in ((88, 98, 58), (164, 66, 70), (240, 94, 60),
                      (126, 118, 54), (208, 118, 54)):
        p.dot(cx, cy, r, WHITE)                          # lit side
    p.rrect((62, 140, 282, 196), 16, fill=(240, 236, 230))
    p.rrect((62, 140, 282, 160), 16, fill=WHITE)
    for x in (104, 146, 188, 230):
        p.line([(x, 162), (x, 190)], (206, 200, 192), 5)
    p.dot(120, 84, 16, FLOUR)                            # flour dusting
    p.dot(226, 70, 12, FLOUR)
    return sp


def draw_cat_body(img):
    p = Pen(img)
    # tail curling up the left side, striped
    tail = [(352, 820), (268, 806), (224, 726), (232, 628), (272, 566)]
    p.line(tail, CAT_D, 62)
    p.line(tail, CAT, 48)
    for t in (0.18, 0.42, 0.66, 0.88):
        i = t * (len(tail) - 1)
        x = tail[int(i)][0]
        y = tail[int(i)][1]
        p.line([(x - 24, y + 8), (x + 22, y - 10)], CAT_DD, 13)
    p.dot(274, 560, 30, CAT_L)                           # pale tail tip
    # chubby body
    soft_shadow(img, (330, 800, 706, 880), 80, 16)
    p = Pen(img)
    p.ellipse((316, 424, 716, 872), fill=CAT, outline=CAT_DD, width=6)
    p.ellipse((316, 424, 560, 872), fill=(160, 164, 176))   # lit left
    p.ellipse((400, 540, 640, 868), fill=BELLY)
    # apron: bib, skirt, straps, pocket, stitched trim, flour smudge
    p.poly([(428, 520), (606, 520), (652, 848), (384, 848)], fill=CREAM)
    p.poly([(428, 520), (520, 520), (512, 848), (384, 848)],
           fill=(255, 246, 228))
    p.line([(452, 524), (470, 452)], CREAM, 17)
    p.line([(582, 524), (564, 452)], CREAM, 17)
    p.line([(404, 646), (632, 646)], RED, 10)
    p.poly([(632, 646), (676, 620), (682, 664)], fill=RED)   # waist bow
    p.poly([(632, 646), (674, 678), (646, 700)], fill=RED_D)
    p.rrect((462, 712, 574, 806), 14, fill=PAPER, outline=RED, width=4)
    for x in range(476, 566, 18):                        # stitch dashes
        p.line([(x, 726), (x + 9, 726)], RED, 4)
    p.dot(518, 762, 26, FLOUR)                           # flour handprint
    for dx, dy in ((-24, -22), (-8, -30), (9, -30), (24, -20)):
        p.dot(518 + dx, 762 + dy, 9, FLOUR)
    for _ in range(26):                                  # flour dust on apron
        p.dot(RNG.uniform(410, 630), RNG.uniform(540, 830),
              RNG.uniform(3, 9), FLOUR + (170,))


def draw_cat_head(img):
    p = Pen(img)
    # ears (right one half-hidden under the tilted hat)
    p.poly([(348, 300), (330, 168), (452, 228)], fill=CAT_D)
    p.poly([(362, 282), (352, 202), (428, 240)], fill=PINK)
    p.poly([(676, 296), (700, 176), (584, 226)], fill=CAT_D)
    p.poly([(662, 278), (678, 206), (606, 240)], fill=PINK)
    # big round head: lit left, shaded right
    p.ellipse((302, 196, 724, 560), fill=CAT)
    p.ellipse((302, 196, 600, 560), fill=(162, 166, 178))
    p.ellipse((610, 250, 724, 520), fill=(128, 132, 146))
    p.ellipse((302, 196, 724, 560), outline=CAT_DD, width=6)
    p.arc((312, 206, 714, 550), 118, 196, (150, 190, 235, 190), 10)
    p.arc((312, 206, 714, 550), -52, 34, (255, 190, 110, 200), 10)
    # cheek fluff
    for cx, cy in ((318, 452), (330, 500), (706, 452), (694, 500)):
        p.dot(cx, cy, 34, CAT)
    p.ellipse((392, 404, 634, 556), fill=BELLY)          # muzzle area
    # forehead + cheek stripes
    for x in (462, 512, 562):
        p.line([(x, 238), (x, 282)], CAT_DD, 13)
    for sx, sy, ex, ey in ((330, 392, 386, 404), (334, 436, 388, 440),
                            (696, 392, 640, 404), (692, 436, 638, 440)):
        p.line([(sx, sy), (ex, ey)], CAT_DD, 11)
    # wide caught-in-the-act eyes, pupils glancing sideways (right)
    # toward the door crack, as if listening for whoever might come in
    for cx in (446, 580):
        p.ellipse((cx - 52, 318, cx + 52, 442), fill=WHITE)
        p.ellipse((cx - 52, 318, cx + 52, 442), outline=CAT_DD, width=5)
        p.dot(cx + 13, 384, 34, (222, 150, 52))          # amber iris
        p.dot(cx + 15, 384, 19, INK)                     # pupil, side glance
        p.dot(cx + 3, 368, 9, WHITE)
        p.dot(cx + 26, 398, 5, WHITE)
    # raised brows
    p.arc((392, 272, 502, 336), 200, 330, CAT_DD, 10)
    p.arc((526, 272, 636, 336), 210, 340, CAT_DD, 10)
    # nose, tiny shocked mouth, whiskers
    p.poly([(492, 452), (534, 452), (513, 478)], fill=PINK)
    p.dot(513, 512, 15, (120, 52, 58))
    p.dot(513, 518, 8, (196, 110, 116))
    for sx, sy, ex, ey in ((420, 462, 316, 442), (420, 486, 322, 492),
                           (606, 462, 710, 442), (606, 486, 704, 492)):
        p.line([(sx, sy), (ex, ey)], (240, 240, 244, 200), 4)
    # blush + flour on nose and cheek
    p.ellipse((356, 452, 428, 498), fill=PINK + (110,))
    p.ellipse((598, 452, 670, 498), fill=PINK + (110,))
    p.dot(500, 448, 17, FLOUR)
    p.dot(522, 442, 12, FLOUR)
    p.dot(640, 470, 20, FLOUR)
    for dx, dy in ((-18, -16), (0, -22), (17, -14)):
        p.dot(640 + dx, 470 + dy, 7, FLOUR)
    # tilted chef hat
    paste_rot(img, chef_hat_sprite(), 540, 168, 13)


def gingerbread(p, cx, cy, s, angle_col=GINGER):
    p.dot(cx, cy - 26 * s, 15 * s, angle_col)            # head
    p.rrect((cx - 13 * s, cy - 14 * s, cx + 13 * s, cy + 26 * s),
            10 * s, fill=angle_col)
    p.line([(cx - 26 * s, cy - 4 * s), (cx + 26 * s, cy - 4 * s)],
           angle_col, int(13 * s))
    p.line([(cx - 8 * s, cy + 22 * s), (cx - 15 * s, cy + 42 * s)],
           angle_col, int(13 * s))
    p.line([(cx + 8 * s, cy + 22 * s), (cx + 15 * s, cy + 42 * s)],
           angle_col, int(13 * s))
    p.dot(cx - 5 * s, cy - 29 * s, 2.6 * s, WHITE)       # icing eyes
    p.dot(cx + 5 * s, cy - 29 * s, 2.6 * s, WHITE)
    for dy in (0, 12):
        p.dot(cx, cy + dy * s, 3.4 * s, RED)             # icing buttons


def draw_arms_and_tray(img):
    p = Pen(img)
    # left arm reaching out, paw under a tray of gingerbread
    p.line([(372, 592), (292, 640), (238, 648)], CAT, 66)
    p.line([(372, 592), (292, 640), (238, 648)], (162, 166, 178), 44)
    for x, y in ((318, 618), (282, 636)):
        p.line([(x, y - 24), (x + 6, y + 24)], CAT_DD, 12)
    soft_shadow(img, (84, 640, 356, 700), 80, 10)
    p = Pen(img)
    p.ellipse((78, 596, 362, 668), fill=SILVER_D)
    p.ellipse((92, 590, 348, 652), fill=SILVER)
    p.ellipse((112, 598, 328, 644), fill=(222, 228, 238))
    gingerbread(p, 158, 596, 0.92)
    gingerbread(p, 224, 586, 1.0)
    gingerbread(p, 290, 598, 0.9)
    # Forearm redrawn IN FRONT of the tray's lower rim, running from the
    # upper arm (hidden behind the tray) down to the paw, so wrist and
    # paw read as one limb gripping the tray from underneath/front
    # instead of a pale paw floating below it.
    forearm = [(362, 616), (314, 660), (264, 670)]
    p.line(forearm, CAT_D, 50)
    p.line(forearm, CAT, 40)
    p.line([(356, 608), (312, 648), (268, 660)], (162, 166, 178), 22)
    p.line([(318, 640), (324, 678)], CAT_DD, 11)         # forearm stripe
    p.ellipse((212, 636, 268, 692), fill=CAT_L, outline=CAT_DD, width=4)
    for dx in (-16, 0, 16):                              # toes over the rim
        p.line([(240 + dx, 646), (240 + dx, 664)], CAT_DD, 4)
    # right arm raised with a piping bag over the cake
    p.line([(656, 588), (742, 560), (792, 584)], CAT, 66)
    p.line([(656, 588), (742, 560), (792, 584)], (162, 166, 178), 44)
    for x, y in ((706, 570), (742, 560)):
        p.line([(x, y - 24), (x + 8, y + 22)], CAT_DD, 12)
    # piping bag: twisted cone, metal tip, icing rope falling
    p.poly([(772, 520), (842, 548), (806, 646)], fill=(250, 226, 232))
    p.poly([(772, 520), (806, 646), (788, 540)], fill=(244, 200, 214))
    p.poly([(796, 630), (818, 634), (806, 662)], fill=SILVER_D)
    p.line([(772, 520), (752, 492)], (250, 226, 232), 20)
    # Forearm redrawn over the bag's near side, from the elbow (hidden
    # behind the bag) into the squeezing paw, so the paw is visibly the
    # end of the arm rather than a pale disc stuck on the bag.
    forearm = [(722, 564), (760, 588), (792, 594)]
    p.line(forearm, CAT_D, 50)
    p.line(forearm, CAT, 40)
    p.line([(724, 556), (758, 578), (788, 586)], (162, 166, 178), 22)
    p.line([(744, 562), (752, 598)], CAT_DD, 11)         # forearm stripe
    p.ellipse((776, 558, 836, 618), fill=CAT_L, outline=CAT_DD, width=4)
    for dx in (-15, 0, 15):                              # toes squeezing
        p.line([(806 + dx, 572), (806 + dx, 590)], CAT_DD, 4)
    # Icing stream: pink-sheathed white rope from the metal tip down
    # onto the middle rosette of the cake, thick enough to read
    # against both the dark oven and the pale cake top.
    stream = [(806, 656), (801, 680), (793, 700)]
    p.line(stream, (238, 158, 178), 15)
    p.line(stream, WHITE, 8)
    p.dot(800, 686, 6, WHITE)                            # falling bead


# ======================================================================
# Counter, stool, props, mouse helper
# ======================================================================
def pawprint(p, cx, cy, s, col):
    p.ellipse((cx - 13 * s, cy - 4 * s, cx + 13 * s, cy + 15 * s), fill=col)
    for dx, dy in ((-17, -12), (-6, -19), (6, -19), (17, -12)):
        p.ellipse((cx + (dx - 5) * s, cy + (dy - 7) * s,
                   cx + (dx + 5) * s, cy + (dy + 7) * s), fill=col)


def draw_counter(img):
    p = Pen(img)
    # side cabinets, open middle so the stool and feet stay visible
    for x0, x1 in ((36, 348), (676, 988)):
        p.rrect((x0, 838, x1, 986), 10, fill=WOOD_D)
        p.rrect((x0 + 22, 862, x1 - 22, 962), 8, fill=WOOD)
        p.rrect((x0 + 40, 880, x1 - 40, 944), 6, outline=WOOD_L, width=4)
        p.dot((x0 + x1) / 2, 912, 9, AMBER)
    # garland swag on each cabinet front
    for cx in (192, 832):
        for i in range(13):
            t = i / 12
            x = cx - 120 + 240 * t
            y = 856 + 34 * 4 * t * (1 - t)
            p.dot(x, y, 13, GREEN if i % 2 else GREEN_D)
            if i % 3 == 1:
                p.dot(x, y + 6, 6, RED)
    # counter top slab, flour-dusted
    soft_shadow(img, (24, 812, 1000, 862), 90, 12)
    p = Pen(img)
    p.rrect((24, 786, 1000, 844), 14, fill=WOOD)
    p.rrect((24, 786, 1000, 812), 14, fill=WOOD_L)
    for _ in range(90):
        p.dot(RNG.uniform(50, 974), RNG.uniform(790, 838),
              RNG.uniform(2.5, 8), FLOUR + (RNG.randint(90, 200),))
    pawprint(p, 430, 806, 0.9, FLOUR)
    pawprint(p, 596, 822, 0.8, FLOUR)


def draw_stool_and_feet(img):
    p = Pen(img)
    soft_shadow(img, (376, 962, 656, 1002), 90, 10)
    p = Pen(img)
    # stool the cat stands on, seen through the counter opening
    p.line([(424, 918), (398, 992)], WOOD_D, 20)
    p.line([(608, 918), (634, 992)], WOOD_D, 20)
    p.line([(410, 962), (622, 962)], WOOD, 14)           # rung
    p.rrect((388, 892, 646, 926), 12, fill=WOOD)
    p.rrect((388, 892, 646, 906), 12, fill=WOOD_L)
    # cat legs dropping through the counter opening to the stool
    for cx in (462, 574):
        p.rrect((cx - 38, 838, cx + 38, 892), 18, fill=CAT)
        p.line([(cx - 20, 862), (cx + 20, 862)], CAT_DD, 9)
    # cat feet planted on the seat
    for cx in (462, 574):
        p.ellipse((cx - 52, 856, cx + 52, 906), fill=CAT_L)
        for dx in (-28, 0, 28):
            p.line([(cx + dx, 884), (cx + dx, 898)], CAT_DD, 5)
    pawprint(p, 516, 896, 0.7, FLOUR)


def draw_props(img):
    p = Pen(img)
    # flattened dough + rolling pin, left of centre
    p.ellipse((128, 752, 330, 800), fill=DOUGH)
    p.ellipse((150, 744, 308, 788), fill=(246, 218, 168))
    pin = Image.new("RGBA", (sc(280), sc(70)), (0, 0, 0, 0))
    q = Pen(pin)
    q.rrect((52, 18, 228, 52), 16, fill=WOOD_L)
    q.rrect((52, 18, 228, 34), 16, fill=(206, 156, 98))
    q.rrect((8, 26, 56, 44), 9, fill=RED)
    q.rrect((224, 26, 272, 44), 9, fill=RED)
    paste_rot(img, pin, 232, 758, -7)
    # mixing bowl with dough and a spoon
    p = Pen(img)
    p.chord((356, 716, 486, 812), 0, 180, fill=RED)
    p.arc((356, 716, 486, 812), 0, 180, RED_D, 5)
    p.ellipse((356, 716, 486, 752), fill=RED_D)
    p.ellipse((368, 720, 474, 748), fill=DOUGH)
    p.dot(421, 728, 17, (246, 218, 168))
    p.line([(448, 730), (492, 676)], WOOD_L, 11)
    p.ellipse((482, 656, 508, 686), fill=WOOD_L)
    # small cake on a stand, being piped (right)
    p.ellipse((700, 776, 880, 806), fill=SILVER)
    p.rect((780, 788, 800, 806), fill=SILVER_D)
    p.rrect((718, 706, 862, 786), 12, fill=CHOCO)
    p.rrect((718, 706, 862, 734), 12, fill=CREAM)
    for x in range(736, 852, 28):                        # icing drips
        p.dot(x, 738, 10, CREAM)
    for x in (752, 790, 828):                            # piped rosettes
        p.dot(x, 706, 15, (250, 226, 232))
        p.dot(x, 700, 8, WHITE)
        p.dot(x, 694, 5, RED)
    for bx, by in ((404, 700), (446, 692), (762, 682), (818, 676)):
        p.arc((bx, by - 34, bx + 24, by), 190, 330,
              (255, 255, 255, 140), 5)                  # steam curls
    # scattered star cookies + candy canes in a jar
    for cx, cy in ((548, 786), (600, 768), (652, 790)):
        star = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = 21 if i % 2 == 0 else 10
            star.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        p.poly(star, fill=GINGER)
        p.dot(cx, cy, 5, WHITE)
    p.rrect((896, 716, 952, 800), 9, fill=(210, 228, 238, 190))
    for dx, ang in ((-14, -16), (2, 4), (16, 18)):
        cane = Image.new("RGBA", (sc(50), sc(120)), (0, 0, 0, 0))
        c = Pen(cane)
        c.line([(25, 116), (25, 34)], WHITE, 15)
        c.arc((8, 6, 42, 48), 180, 360, WHITE, 15)
        for y in range(40, 112, 18):
            c.line([(17, y), (33, y - 8)], RED, 8)
        paste_rot(img, cane, 924 + dx, 724, ang)
    p = Pen(img)
    p.ellipse((902, 752, 946, 782), fill=PAPER)          # blank jar label


def draw_mouse_and_sack(img):
    p = Pen(img)
    # spilled flour sack, bottom left, blank label
    soft_shadow(img, (52, 934, 268, 1000), 80, 10)
    p = Pen(img)
    p.poly([(84, 986), (92, 880), (128, 848), (196, 848), (226, 884),
            (232, 986)], fill=(206, 178, 138))
    p.poly([(92, 880), (128, 848), (160, 848), (150, 986), (84, 986)],
           fill=(222, 196, 156))
    p.rrect((104, 838, 214, 876), 12, fill=(188, 158, 116))
    p.ellipse((122, 858, 196, 886), fill=FLOUR)
    p.ellipse((126, 904, 196, 956), fill=PAPER)          # blank label
    p.ellipse((196, 962, 330, 1002), fill=FLOUR)         # spill
    p.ellipse((238, 950, 316, 986), fill=WHITE)
    pawprint(p, 356, 972, 0.95, FLOUR)
    pawprint(p, 700, 978, 0.9, FLOUR)
    # Tiny mouse helper, bottom right, front-facing so it reads at a
    # glance: round ears, smooth curling tail, and a red cherry held
    # in both paws in front of its chest (well below the chin).
    soft_shadow(img, (782, 958, 936, 998), 80, 9)
    p = Pen(img)
    # tail: one smooth pink curve sweeping out and curling up
    tail = [(868, 950), (906, 966), (938, 956), (954, 926),
            (950, 896), (932, 880)]
    p.line(tail, (196, 120, 130), 11)
    p.line(tail, PINK, 7)
    # body + green apron
    p.ellipse((798, 896, 886, 976), fill=(162, 156, 152), outline=CAT_DD,
              width=4)
    p.ellipse((798, 896, 850, 976), fill=(186, 180, 176))
    p.poly([(820, 920), (864, 920), (876, 970), (808, 970)], fill=GREEN)
    p.line([(820, 920), (864, 920)], GREEN_D, 6)
    p.ellipse((802, 958, 846, 978), fill=PINK)              # feet
    p.ellipse((840, 958, 884, 978), fill=PINK)
    # round ears with pink inners, either side of the head
    for ex in (810, 874):
        p.dot(ex, 850, 25, (162, 156, 152))
        p.dot(ex, 850, 14, PINK)
        p.dot(ex - 4, 844, 6, (248, 190, 196))
    # head: grey, pale muzzle, two eyes, pink nose, whiskers both sides
    p.ellipse((806, 844, 878, 916), fill=(186, 180, 176), outline=CAT_DD,
              width=4)
    p.ellipse((822, 878, 862, 914), fill=(226, 220, 214))
    for ex in (828, 856):
        p.dot(ex, 874, 7, INK)
        p.dot(ex + 2, 871, 2.5, WHITE)
    p.ellipse((834, 888, 850, 900), fill=PINK)              # nose
    p.arc((830, 896, 854, 914), 20, 160, CAT_DD, 4)         # small smile
    for sx, sy, ex, ey in ((824, 890, 788, 880), (824, 898, 790, 902),
                           (860, 890, 896, 880), (860, 898, 894, 902)):
        p.line([(sx, sy), (ex, ey)], (240, 240, 244, 190), 3)
    # arms reaching in from both shoulders to the cherry at its chest
    p.line([(812, 922), (820, 940)], (162, 156, 152), 16)
    p.line([(872, 922), (864, 940)], (162, 156, 152), 16)
    # the cherry, centred on the apron, stem + leaf tucked to one side
    glow(img, 842, 944, 36, (255, 120, 120), 60)
    p = Pen(img)
    p.line([(842, 926), (852, 912)], GREEN_D, 5)            # short stem
    p.ellipse((850, 902, 880, 920), fill=GREEN_L)           # leaf
    p.dot(842, 944, 22, RED)
    p.dot(834, 936, 7, (255, 180, 180))                     # highlight
    # paws gripping the cherry's sides, over its edge
    p.ellipse((810, 930, 834, 954), fill=(206, 200, 196), outline=CAT_DD,
              width=3)
    p.ellipse((850, 930, 874, 954), fill=(206, 200, 196), outline=CAT_DD,
              width=3)


# ======================================================================
# Finish: grain + vignette, size-capped save
# ======================================================================
def finish(img):
    img = img.resize((W, W), Image.LANCZOS).convert("RGB")
    # seeded film grain
    noise = Image.frombytes(
        "L", (W, W), bytes(RNG.getrandbits(8) for _ in range(W * W)))
    img = Image.blend(img, Image.merge("RGB", (noise, noise, noise)), 0.045)
    # soft vignette from a small radial falloff (no hard ring)
    small = 128
    vig = Image.new("L", (small, small), 0)
    px = vig.load()
    for y in range(small):
        for x in range(small):
            d = math.hypot(x - small / 2, y - small / 2) / (small / 2)
            px[x, y] = int(255 * max(0.0, min(1.0, (d - 0.55) / 0.75)) ** 1.6)
    vig = vig.resize((W, W), Image.BICUBIC).filter(
        ImageFilter.GaussianBlur(24))
    dark = Image.new("RGB", (W, W), (16, 10, 12))
    img = Image.composite(dark, img, vig.point(lambda v: int(v * 0.42)))
    return img


def save_capped(img, path):
    """Write PNG, quantizing only if needed to stay under 1 MiB."""
    limit = 1024 * 1024
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    data = buf.getvalue()
    colors = 256
    while len(data) > limit and colors >= 64:
        buf = io.BytesIO()
        img.quantize(colors=colors, method=Image.MEDIANCUT).save(
            buf, "PNG", optimize=True)
        data = buf.getvalue()
        colors -= 48
    with open(path, "wb") as fh:
        fh.write(data)


def main():
    img = Image.new("RGBA", (PX, PX), WALL_TOP + (255,))
    draw_room(img)
    draw_window(img)
    draw_wreath_and_clock(img)
    draw_shelves(img)
    draw_oven(img)
    draw_wall_extras(img)
    draw_door_crack(img)
    draw_cat_body(img)
    draw_cat_head(img)
    draw_arms_and_tray(img)
    draw_counter(img)
    draw_stool_and_feet(img)
    draw_props(img)
    draw_mouse_and_sack(img)
    draw_string_lights(img)
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    save_capped(finish(img), out)


if __name__ == "__main__":
    main()
