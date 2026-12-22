#!/usr/bin/env python3
"""Render the Corgi Ramen artwork locally with Pillow.

Drawn fresh for this entry at 2x supersampling, then downscaled to
1024x1024. The grader never runs this file; main.py ships entry.png.
Variant flag:  python3 render_art.py [hero|runner] [out.png]
"""
import math
import random
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
W = 1024
VARIANT = sys.argv[1] if len(sys.argv) > 1 else "hero"
OUT = sys.argv[2] if len(sys.argv) > 2 else "entry.png"
random.seed(20261223)

# palette
INK = (74, 42, 28)
ORANGE = (232, 145, 62)
ORANGE_D = (196, 105, 38)
CREAM = (255, 243, 222)
PINK = (244, 150, 150)
SUIT = (244, 248, 252)
SUIT_SH = (196, 214, 230)
TEAL = (24, 166, 168)
RED = (217, 58, 43)
GOLD = (255, 199, 84)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    w, h = size
    img = Image.new("RGB", (1, h))
    for y in range(h):
        img.putpixel((0, y), lerp(top, bottom, y / max(h - 1, 1)))
    return img.resize((w, h))


def grad_fill(base, mask, top, bottom):
    g = vgrad(base.size, top, bottom)
    base.paste(g, (0, 0), mask)


def smooth_pts(pts, closed=True, samples=14):
    """Catmull-Rom through pts (1024-space), returns scaled points."""
    p = list(pts)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((sc(x), sc(y)))
    if closed:
        out.append(out[0])
    else:
        out.append((sc(p[-1][0]), sc(p[-1][1])))
    return out


def shape_mask(draw_fn):
    m = Image.new("L", (W * S, W * S), 0)
    draw_fn(ImageDraw.Draw(m))
    return m


def poly(base, pts, fill, outline=None, width=5):
    d = ImageDraw.Draw(base)
    sp = smooth_pts(pts)
    d.polygon(sp, fill=fill)
    if outline:
        d.line(sp, fill=outline, width=sc(width), joint="curve")


def grad_poly(base, pts, top, bottom, outline=None, width=5):
    sp = smooth_pts(pts)
    m = shape_mask(lambda d: d.polygon(sp, fill=255))
    grad_fill(base, m, top, bottom)
    if outline:
        ImageDraw.Draw(base).line(sp, fill=outline, width=sc(width), joint="curve")


def ell(base, cx, cy, rx, ry, fill, outline=None, width=5):
    d = ImageDraw.Draw(base)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def grad_ell(base, cx, cy, rx, ry, top, bottom, outline=None, width=5):
    m = shape_mask(lambda d: d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=255))
    grad_fill(base, m, top, bottom)
    if outline:
        ImageDraw.Draw(base).ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                                     outline=outline, width=sc(width))


def path(base, pts, fill, width, closed=False):
    d = ImageDraw.Draw(base)
    sp = smooth_pts(pts, closed=closed, samples=18)
    d.line(sp, fill=fill, width=sc(width), joint="curve")
    for x, y in (sp[0], sp[-1]):
        r = sc(width) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def arc(base, cx, cy, rx, ry, a0, a1, fill, width):
    ImageDraw.Draw(base).arc(box(cx - rx, cy - ry, cx + rx, cy + ry),
                             a0, a1, fill=fill, width=sc(width))


def soft(base, draw_fn, blur=14, alpha=110):
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(blur)))
    if alpha < 255:
        a = layer.split()[3].point(lambda v: v * alpha // 255)
        layer.putalpha(a)
    base.alpha_composite(layer)


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        try:
            return ImageFont.truetype(p, sc(size))
        except OSError:
            continue
    return ImageFont.load_default()


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((sc(cx + rr * math.cos(ang)), sc(cy + rr * math.sin(ang))))
    d.polygon(pts, fill=fill)


# ---------------------------------------------------------------- scene
img = vgrad((W * S, W * S), (16, 34, 66), (30, 74, 96)).convert("RGBA")
d = ImageDraw.Draw(img)

# cabin wall panels + rivets (quiet, behind everything)
for x in (70, 955):
    d.line([sc(x), 0, sc(x), sc(W)], fill=(255, 255, 255, 13), width=sc(3))
d.line([0, sc(905), sc(W), sc(880)], fill=(255, 255, 255, 12), width=sc(3))
for x, y in [(70, 120), (70, 520), (955, 180), (955, 640), (150, 940), (880, 930)]:
    ell(img, x, y, 7, 7, (140, 175, 200), (10, 26, 46), 2)
# warm glow behind corgi, cool glow at window
soft(img, lambda dd: dd.ellipse(box(360, 60, 1010, 760), fill=(255, 190, 110, 255)), 90, 52)
soft(img, lambda dd: dd.ellipse(box(-160, -60, 700, 760), fill=(90, 170, 255, 255)), 90, 46)

# ---- big round window with Earth -------------------------------------
WX, WY, WR = 322, 352, 306
soft(img, lambda dd: dd.ellipse(box(WX - WR - 6, WY - WR + 16, WX + WR + 6, WY + WR + 34),
                                fill=(4, 12, 28, 255)), 22, 130)
grad_ell(img, WX, WY, WR, WR, (196, 216, 232), (96, 128, 158), (16, 34, 58), 6)
grad_ell(img, WX, WY, WR - 26, WR - 26, (150, 178, 202), (70, 102, 134), (20, 42, 68), 4)
win_mask = shape_mask(lambda dd: dd.ellipse(
    box(WX - WR + 44, WY - WR + 44, WX + WR - 44, WY + WR - 44), fill=255))
space = vgrad(img.size, (4, 10, 34), (18, 52, 104)).convert("RGBA")
img.paste(space, (0, 0), win_mask)
d = ImageDraw.Draw(img)
for _ in range(150):  # stars inside window only
    x, y = random.uniform(60, 590), random.uniform(95, 620)
    if (x - WX) ** 2 + (y - WY) ** 2 < (WR - 56) ** 2:
        r = random.uniform(1.2, 3.4)
        ell(img, x, y, r, r, (255, 255, 255))
for x, y, r in [(150, 170, 13), (505, 150, 10), (120, 300, 9)]:
    star(ImageDraw.Draw(img), x, y, r, (255, 240, 190))

# Earth, clipped to the window glass
earth = Image.new("RGBA", img.size, (0, 0, 0, 0))
EX, EY, ER = 238, 492, 228
grad_ell(earth, EX, EY, ER, ER, (96, 196, 255), (18, 92, 196))
for pts in [  # continents, irregular coastlines
    [(84, 404), (128, 368), (176, 356), (222, 382), (206, 420), (232, 448),
     (178, 474), (140, 452), (104, 468), (88, 436)],
    [(148, 528), (196, 502), (244, 516), (262, 556), (224, 590), (238, 626),
     (182, 640), (154, 596), (132, 562)],
    [(314, 428), (362, 420), (394, 458), (372, 500), (388, 528), (326, 534),
     (298, 492), (316, 462)],
    [(296, 606), (340, 600), (362, 632), (330, 664), (298, 644)],
]:
    poly(earth, pts, (66, 186, 122))
    poly(earth, [(x - 7, y - 8) for x, y in pts], (96, 210, 142))
soft(earth, lambda dd: dd.ellipse(box(EX + 30, EY - ER, EX + ER + 60, EY + ER),
                                  fill=(10, 40, 110, 255)), 60, 90)  # terminator shade
for pts in [  # cloud swirls, thinner and broken up
    [(76, 452), (150, 436), (226, 448)],
    [(268, 442), (340, 430), (404, 444)],
    [(104, 570), (190, 550), (268, 564)],
    [(318, 556), (392, 544), (446, 556)],
    [(158, 358), (238, 344), (318, 356)],
    [(132, 662), (228, 642), (322, 658)],
    [(120, 500), (180, 490), (240, 500)],
]:
    path(earth, pts, (238, 250, 255), 8)
    path(earth, [(x, y - 6) for x, y in pts], (255, 255, 255), 5)
soft(earth, lambda dd: dd.ellipse(box(EX - ER, EY - ER, EX + ER, EY + ER),
                                  fill=(0, 0, 0, 0)), 4, 255)
arc(earth, EX, EY, ER - 4, ER - 4, 95, 300, (190, 235, 255), 7)   # atmosphere rim
arc(earth, EX, EY, ER - 16, ER - 16, 110, 285, (140, 215, 255), 5)
img.paste(earth, (0, 0), Image.composite(
    earth.split()[3], Image.new("L", img.size, 0), win_mask))
# window bolts + glass sheen
d = ImageDraw.Draw(img)
for i in range(12):
    a = i * math.pi / 6 + 0.26
    x, y = WX + (WR - 13) * math.cos(a), WY + (WR - 13) * math.sin(a)
    ell(img, x, y, 8, 8, (226, 238, 248), (52, 82, 110), 3)
soft(img, lambda dd: dd.polygon(smooth_pts(
    [(150, 150), (300, 108), (190, 330), (96, 320)]), fill=(255, 255, 255, 255)), 26, 40)
arc(img, WX, WY, WR - 44, WR - 44, 0, 360, (210, 235, 255), 4)

# ---- floating bits behind corgi: tether, escaped egg, narutomaki ------
path(img, [(516, 770), (420, 826), (300, 812), (218, 862), (150, 838)],
     (255, 214, 120), 7)
path(img, [(516, 770), (420, 826), (300, 812), (218, 862), (150, 838)],
     (214, 150, 52), 2)
ell(img, 142, 836, 13, 13, (226, 238, 248), INK, 4)  # tether wall anchor
# narutomaki slice drifting lower-left, clear of the backpack
ell(img, 138, 700, 40, 40, (255, 250, 240), INK, 5)
arc(img, 138, 700, 24, 24, 20, 330, (244, 120, 160), 9)
arc(img, 138, 700, 11, 11, 200, 560, (244, 120, 160), 7)
# spring onion rings
for x, y in [(918, 716), (856, 806), (214, 612)]:
    arc(img, x, y, 15, 15, 0, 360, (110, 220, 130), 7)

# ---- backpack ----------------------------------------------------------
grad_poly(img, [(806, 512), (902, 540), (916, 700), (838, 756), (782, 690), (782, 560)],
          (255, 176, 84), (222, 116, 44), INK, 6)
d = ImageDraw.Draw(img)
d.rounded_rectangle(box(818, 576, 888, 646), radius=sc(14),
                    fill=(255, 240, 214), outline=INK, width=sc(4))
for i, c in enumerate([RED, TEAL, GOLD]):
    ell(img, 836 + i * 24, 611, 8, 8, c, INK, 3)
path(img, [(872, 540), (906, 462), (946, 420)], (200, 220, 238), 6)
star(ImageDraw.Draw(img), 952, 412, 17, GOLD)
star(ImageDraw.Draw(img), 952, 412, 17, GOLD)

# ---- suit body (tilted, floating) --------------------------------------
soft(img, lambda dd: dd.ellipse(box(470, 820, 900, 930), fill=(4, 14, 32, 255)), 30, 90)
grad_poly(img, [(540, 540), (700, 512), (812, 566), (838, 716), (760, 826),
                (590, 842), (492, 760), (492, 622)],
          SUIT, SUIT_SH, INK, 6)
# belly shading + chest panel + patch
soft(img, lambda dd: dd.ellipse(box(540, 640, 820, 860), fill=(150, 180, 210, 255)), 40, 70)
d = ImageDraw.Draw(img)
d.rounded_rectangle(box(612, 612, 742, 706), radius=sc(20),
                    fill=(232, 242, 250), outline=(120, 150, 180), width=sc(4))
for i, c in enumerate([RED, GOLD, TEAL]):
    ell(img, 644 + i * 34, 644, 12, 12, c, INK, 3)
for i in range(4):  # gauge ticks, not a frown
    path(img, [(634 + i * 28, 688), (634 + i * 28, 672)], TEAL, 6)
ell(img, 788, 700, 27, 27, (28, 92, 168), (255, 255, 255), 5)   # mission patch on flank
ell(img, 788, 700, 13, 13, (96, 196, 255))
arc(img, 788, 700, 21, 9, 15, 200, GOLD, 5)
path(img, [(676, 540), (672, 612)], (150, 175, 200), 6)          # zipper
path(img, [(512, 752), (650, 782), (812, 748)], TEAL, 20)        # belt
ell(img, 662, 772, 24, 18, GOLD, INK, 4)
# suit seams / texture
for pts in [[(540, 580), (560, 700)], [(790, 600), (782, 710)]]:
    path(img, pts, (170, 195, 220), 4)

# hind legs kicking in zero-g (booties)
for pts, bx, by in [
        ([(566, 806), (516, 862), (528, 912), (596, 908), (616, 850)], 560, 902),
        ([(736, 812), (792, 856), (828, 838), (812, 778), (748, 762)], 806, 842)]:
    grad_poly(img, pts, SUIT, SUIT_SH, INK, 6)
    ell(img, bx, by, 40, 27, TEAL, INK, 5)
    arc(img, bx, by - 4, 30, 18, 15, 170, (190, 245, 245), 5)

# tail nub peeking out, wagging
grad_poly(img, [(500, 700), (438, 668), (420, 716), (472, 756), (512, 736)],
          (250, 190, 110), ORANGE_D, INK, 5)

# ---- head ---------------------------------------------------------------
HX, HY = 648, 356
# ears
for pts, inner in [
        ([(512, 300), (478, 128), (520, 92), (606, 168), (622, 286)],
         [(522, 268), (508, 150), (540, 140), (586, 200), (588, 272)]),
        ([(700, 286), (724, 150), (788, 96), (828, 150), (806, 316)],
         [(726, 262), (742, 168), (782, 138), (796, 196), (776, 282)])]:
    grad_poly(img, pts, (246, 168, 84), ORANGE_D, INK, 6)
    poly(img, inner, PINK)
    poly(img, [(x, y + 16) for x, y in inner[:3]] + inner[3:], (250, 190, 190))
# face base with gradient + cheek fluff
grad_ell(img, HX, HY, 178, 158, (250, 186, 104), (226, 132, 56), INK, 6)
for sx in (-1, 1):  # cheek shading only; spiky tufts read as fins
    soft(img, lambda dd, sx=sx: dd.ellipse(
        box(HX + sx * 118 - 44, HY + 40, HX + sx * 118 + 44, HY + 140),
        fill=(196, 112, 44, 255)), 26, 66)
# white blaze + muzzle
grad_poly(img, [(612, 214), (684, 214), (700, 330), (742, 430), (676, 506),
                (596, 502), (544, 424), (590, 322)],
          (255, 250, 238), (244, 226, 196))
soft(img, lambda dd: dd.ellipse(box(520, 430, 790, 540), fill=(196, 120, 60, 255)), 34, 60)
# fur strokes on forehead / cheeks
for pts in [[(560, 252), (590, 232)], [(612, 238), (636, 218)],
            [(706, 240), (736, 252)], [(520, 380), (548, 398)],
            [(756, 382), (782, 364)]]:
    path(img, pts, (196, 112, 44), 5)
# blush
soft(img, lambda dd: dd.ellipse(box(500, 398, 586, 452), fill=(255, 130, 130, 255)), 16, 120)
soft(img, lambda dd: dd.ellipse(box(716, 398, 802, 452), fill=(255, 130, 130, 255)), 16, 120)
# brows raised in delight (high arcs, not a worried slant)
path(img, [(534, 284), (566, 262), (598, 282)], INK, 9)
path(img, [(700, 282), (732, 262), (762, 284)], INK, 9)
# eyes: big, sparkly, pupils glancing up-right at the escaping egg
for ex in (566, 730):
    ell(img, ex, 340, 34, 42, (255, 255, 255), INK, 5)
    ell(img, ex + 9, 332, 21, 27, (62, 36, 24))
    ell(img, ex + 9, 332, 12, 16, (24, 14, 10))
    ell(img, ex + 16, 320, 7, 9, (255, 255, 255))
    ell(img, ex + 2, 346, 4, 5, (255, 255, 255))
    arc(img, ex, 336, 36, 44, 195, 345, INK, 8)  # upper lash line
# nose + open slurp mouth + tongue + fang
grad_ell(img, HX, 424, 30, 21, (96, 54, 44), (52, 28, 24), INK, 4)
ell(img, HX - 10, 416, 9, 6, (255, 220, 200))
grad_poly(img, [(596, 452), (652, 446), (682, 472), (664, 524), (612, 530), (582, 492)],
          (146, 52, 48), (96, 30, 34), INK, 5)
poly(img, [(606, 506), (652, 500), (646, 532), (612, 534)], (250, 140, 150), INK, 4)
poly(img, [(596, 456), (614, 454), (604, 482)], (255, 255, 255), INK, 3)
path(img, [(560, 448), (584, 466)], INK, 6)   # smile creases
path(img, [(700, 452), (722, 438)], INK, 6)

# ---- helmet bubble over head (noodle port added later) ------------------
soft(img, lambda dd: dd.ellipse(box(394, 70, 902, 574), fill=(170, 225, 255, 255)), 30, 30)
d = ImageDraw.Draw(img, "RGBA")
d.ellipse(box(398, 74, 898, 570), outline=(205, 240, 255, 235), width=sc(9))
d.ellipse(box(412, 88, 884, 556), outline=(140, 200, 240, 120), width=sc(4))
arc(img, HX, 322, 234, 232, 150, 262, (255, 255, 255), 13)      # glass highlight
arc(img, HX, 322, 210, 208, 168, 232, (255, 255, 255), 6)
arc(img, HX, 322, 234, 232, 28, 84, (190, 230, 255), 7)
# collar ring the bubble sits in
path(img, [(492, 522), (600, 562), (730, 556), (818, 508)], (150, 180, 205), 26)
path(img, [(492, 522), (600, 562), (730, 556), (818, 508)], INK, 3)
for x, y in [(540, 540), (652, 556), (764, 532)]:
    ell(img, x, y, 9, 9, GOLD, INK, 3)

# ---- ramen cup held low-left, chopsticks up-right -----------------------
CX, CY = 452, 724
soft(img, lambda dd: dd.ellipse(box(CX - 150, CY + 60, CX + 170, CY + 190),
                                fill=(4, 14, 32, 255)), 26, 100)
# left arm sleeve reaching to cup
grad_poly(img, [(528, 620), (452, 648), (404, 706), (452, 756), (528, 724), (560, 664)],
          SUIT, SUIT_SH, INK, 6)
path(img, [(452, 662), (420, 712)], TEAL, 14)
# cup body
grad_poly(img, [(CX - 118, CY - 62), (CX + 118, CY - 62), (CX + 92, CY + 118),
                (CX - 92, CY + 118)],
          (240, 84, 62), (178, 36, 30), INK, 6)
path(img, [(CX - 112, CY + 6), (CX, CY + 22), (CX + 112, CY + 6)], GOLD, 10)
# label band + word + noodle swirl icon
d = ImageDraw.Draw(img)
d.rounded_rectangle(box(CX - 84, CY + 34, CX + 84, CY + 96), radius=sc(16),
                    fill=(255, 246, 224), outline=INK, width=sc(4))
tw = d.textlength("RAMEN", font=font(37))
d.text((sc(CX) - tw / 2, sc(CY + 44)), "RAMEN", font=font(37), fill=RED)
# broth surface + noodle mound
grad_ell(img, CX, CY - 62, 118, 34, (255, 196, 96), (232, 140, 52), INK, 6)
for pts in [[(CX - 92, CY - 66), (CX - 40, CY - 88), (CX + 16, CY - 70), (CX + 78, CY - 84)],
            [(CX - 70, CY - 54), (CX - 6, CY - 74), (CX + 62, CY - 56)],
            [(CX - 44, CY - 80), (CX + 8, CY - 94), (CX + 52, CY - 78)]]:
    path(img, pts, (255, 224, 140), 10)
    path(img, [(x, y - 4) for x, y in pts], (255, 246, 196), 4)
for x, y in [(CX - 58, CY - 70), (CX + 34, CY - 82), (CX + 72, CY - 62)]:
    arc(img, x, y, 11, 11, 0, 360, (110, 220, 130), 6)
# paw gripping cup rim
grad_ell(img, CX - 104, CY + 26, 42, 34, (250, 186, 104), ORANGE_D, INK, 5)
for i in range(3):
    path(img, [(CX - 128 + i * 24, CY + 6), (CX - 124 + i * 24, CY + 34)], INK, 4)

# right arm raised, paw pinching chopsticks
grad_poly(img, [(768, 606), (842, 560), (886, 604), (838, 676), (764, 668), (738, 630)],
          SUIT, SUIT_SH, INK, 6)
path(img, [(820, 584), (852, 626)], TEAL, 14)
# chopsticks: tips at noodle bundle, tails past the paw
path(img, [(566, 540), (760, 612), (902, 668)], (146, 92, 48), 11)
path(img, [(580, 562), (772, 640), (910, 700)], (122, 72, 36), 11)
path(img, [(566, 540), (760, 612), (902, 668)], (196, 138, 80), 3)
grad_ell(img, 838, 628, 44, 36, (250, 186, 104), ORANGE_D, INK, 5)
for i in range(3):
    path(img, [(812 + i * 24, 606), (818 + i * 24, 640)], INK, 4)

# noodle bundle on chopsticks, strands draping to cup, slurp strand to mouth
for k in range(7):
    off = (k - 3) * 13
    path(img, [(566 + off, 538), (540 + off, 612), (500 + off, 664), (CX + 30 + off, CY - 78)],
         (255, 224, 140), 9)
    path(img, [(566 + off, 538), (540 + off, 612), (500 + off, 664), (CX + 30 + off, CY - 78)],
         (255, 246, 196), 3)
for pts in [[(540, 540), (586, 528), (618, 500), (632, 472)],
            [(556, 556), (600, 540), (626, 506), (640, 476)],
            [(528, 556), (576, 552), (610, 522), (624, 484)]]:
    path(img, pts, (255, 224, 140), 10)
    path(img, [(x, y - 4) for x, y in pts], (255, 246, 196), 4)
# helmet noodle-port: brass ring on the bubble where the slurp strand enters
ell(img, 539, 545, 26, 26, (255, 214, 120), INK, 6)
ell(img, 539, 545, 14, 14, (146, 92, 48), INK, 4)
for a in (0.4, 2.2, 4.0, 5.6):
    ell(img, 539 + 20 * math.cos(a), 545 + 20 * math.sin(a), 4, 4, INK)
path(img, [(522, 560), (548, 538), (586, 520), (618, 492)], (255, 224, 140), 9)
path(img, [(536, 566), (562, 542), (600, 522), (630, 490)], (255, 246, 196), 5)

# ---- the escaping egg + heart droplet (the small living moment) ---------
EX2, EY2 = 928, 208
soft(img, lambda dd: dd.ellipse(box(EX2 - 52, EY2 - 58, EX2 + 62, EY2 + 66),
                                fill=(4, 14, 32, 255)), 16, 80)
grad_ell(img, EX2, EY2, 52, 44, (255, 252, 244), (238, 226, 204), INK, 5)
grad_ell(img, EX2 - 4, EY2 - 2, 26, 23, (255, 196, 64), (240, 150, 32), INK, 4)
ell(img, EX2 - 13, EY2 - 12, 7, 5, (255, 246, 200))
for dx in (-10, 8):  # egg's own startled eyes
    ell(img, EX2 + dx, EY2 - 4, 4, 6, INK)
arc(img, EX2 - 1, EY2 + 8, 8, 7, 20, 160, INK, 4)
for x, y in [(EX2 - 78, EY2 + 34), (EX2 - 98, EY2 + 52), (EX2 - 112, EY2 + 74)]:
    ell(img, x, y, 5, 5, (190, 225, 255))  # drift trail: the egg is escaping
# heart-shaped broth droplet floating by the cup, against the dark wall
hx, hy, hr = 262, 764, 26
heart = [(hx, hy + hr), (hx - hr * 1.15, hy - hr * 0.25), (hx - hr * 0.55, hy - hr),
         (hx, hy - hr * 0.45), (hx + hr * 0.55, hy - hr), (hx + hr * 1.15, hy - hr * 0.25)]
poly(img, heart, (255, 170, 84), INK, 5)
ell(img, hx - 10, hy - 12, 6, 4, (255, 240, 200))
for x, y, r in [(268, 548, 7), (796, 428, 8), (612, 636, 7)]:  # broth orbs
    grad_ell(img, x, y, r, r, (255, 206, 120), (232, 150, 60), INK, 3)
    ell(img, x - r * 0.35, y - r * 0.35, r * 0.3, r * 0.3, (255, 250, 226))
# no steam: in zero-g it read as scribble over Earth; broth orbs carry it

# sparkles + vignette
for x, y, r in [(128, 128, 15), (940, 120, 13), (92, 880, 12), (952, 880, 14)]:
    star(ImageDraw.Draw(img), x, y, r, (255, 240, 190))
vig = Image.new("L", img.size, 0)
ImageDraw.Draw(vig).ellipse(box(-260, -260, W + 260, W + 260), fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(sc(120)))
dark = Image.new("RGBA", img.size, (6, 12, 30, 255))
img.paste(dark, (0, 0), vig.point(lambda v: (255 - v) * 90 // 255))

if VARIANT == "runner":
    # runner-up: cooler grade, egg removed, flatter light (pairwise foil)
    tint = Image.new("RGBA", img.size, (70, 110, 190, 46))
    img.alpha_composite(tint)
    d = ImageDraw.Draw(img)
    d.ellipse(box(EX2 - 60, EY2 - 56, EX2 + 60, EY2 + 56), fill=(24, 52, 92))

out = img.convert("RGB").resize((W, W), Image.LANCZOS)
out.save(OUT, optimize=True)
print(OUT, out.size)
