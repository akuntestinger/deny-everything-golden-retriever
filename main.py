#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

A flat editorial cartoon drawn entirely in code with PIL. A golden
retriever sits enthroned, chest puffed and chin up, on the exploded
fluff of a sofa cushion -- crooked fluff crown, one clump stuck to its
nose, half-lidded side-eye, smug closed smirk -- pretending absolutely
nothing happened. The two torn halves of the mustard-striped cushion
have burst out to either side of the sofa; stuffing drifts through the
air and litters the floor. No text: the denial is all in the face.

Deterministic (fixed seed). Drawn at 4096x4096 and downscaled to a
1024x1024 PNG written to /output/entry.png. Pass an explicit output
path as argv[1] (or set $OUTPUT_PATH); if /output is not writable the
image falls back to ./entry.png. Only dependency: Pillow.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw

SS = 4          # supersampling factor; coordinates are in 1024-space
SIZE = 1024

# Limited punchy palette: teal wall, rust sofa, mustard cushion,
# golden fur, warm cream stuffing.
INK = (43, 26, 18)
WALL = (23, 94, 99)
WALL_PANEL = (18, 74, 78)
FLOOR = (92, 58, 38)
FLOOR_SEAM = (74, 45, 29)
SOFA = (166, 61, 47)
SOFA_DARK = (132, 48, 31)
SOFA_LIGHT = (186, 81, 61)
CUSHION = (217, 164, 65)
CUSHION_DARK = (186, 136, 45)
STRIPE = (242, 227, 194)
LINING = (248, 222, 184)      # pale inner lining along the tear
FUR = (227, 154, 59)
FUR_DARK = (198, 124, 40)
EAR = (185, 111, 34)
EAR_DARK = (154, 88, 25)
CREAM = (246, 227, 192)
FLUFF = (255, 246, 232)
FLUFF_SHADE = (233, 215, 188)
FIBER = (219, 197, 165)
NOSE = (36, 22, 17)
WHITE = (255, 255, 255)
METAL = (126, 126, 134)

rng = random.Random(20261215)
canvas = Image.new("RGB", (SIZE * SS, SIZE * SS), WALL)
pen = ImageDraw.Draw(canvas, "RGBA")


# ---------------------------------------------------------------- helpers
def scaled(points):
    return [(x * SS, y * SS) for x, y in points]


def smooth(points, closed=True, steps=12):
    """Catmull-Rom curve through `points`, returned as a dense polyline."""
    pts = list(points)
    if closed:
        ring = [pts[-1]] + pts + [pts[0], pts[1]]
        spans = len(pts)
    else:
        ring = [pts[0]] + pts + [pts[-1]]
        spans = len(pts) - 1
    out = []
    for i in range(spans):
        a, b, c, e = ring[i], ring[i + 1], ring[i + 2], ring[i + 3]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * (2 * b[k] + (-a[k] + c[k]) * t
                       + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t2
                       + (-a[k] + 3 * b[k] - 3 * c[k] + e[k]) * t3)
                for k in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def blob(points, fill, outline=INK, width=7, closed=True, curved=True):
    """Filled shape through control points, with a confident ink edge."""
    poly = smooth(points, closed=closed) if curved else list(points)
    if fill is not None:
        pen.polygon(scaled(poly), fill=fill)
    if outline is not None and width:
        ring = poly + [poly[0]] if closed else poly
        pen.line(scaled(ring), fill=outline, width=int(width * SS),
                 joint="curve")
    return poly


def stroke(points, colour=INK, width=5, curved=True):
    poly = smooth(points, closed=False) if curved else list(points)
    pen.line(scaled(poly), fill=colour, width=int(width * SS), joint="curve")
    for x, y in (poly[0], poly[-1]):          # round caps
        r = width * SS / 2
        pen.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r],
                    fill=colour)
    return poly


def disc(cx, cy, rx, ry, fill, outline=None, width=6):
    pen.ellipse([(cx - rx) * SS, (cy - ry) * SS,
                 (cx + rx) * SS, (cy + ry) * SS],
                fill=fill, outline=outline,
                width=int(width * SS) if outline else 1)


def rounded(x0, y0, x1, y1, radius, fill, outline=INK, width=7):
    pen.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS],
                          radius=radius * SS, fill=fill, outline=outline,
                          width=int(width * SS))


def rotated(points, cx, cy, degrees):
    a = math.radians(degrees)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a),
             cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a))
            for x, y in points]


# ------------------------------------------------------------------ fluff
def clump(cx, cy, r):
    """One stuffing clump: a cluster of overlapping circles."""
    circles = [(cx, cy, r)]
    for _ in range(rng.randint(3, 5)):
        ang = rng.uniform(0, math.tau)
        dist = r * rng.uniform(0.45, 0.82)
        circles.append((cx + math.cos(ang) * dist,
                        cy + math.sin(ang) * dist * 0.8,
                        r * rng.uniform(0.5, 0.75)))
    return circles


def fluff_layer(clumps, outline=True):
    """Ink silhouette first so clump interiors merge, then a warm shade
    pass, then cream tops, then a few wispy fibres so it reads as
    cushion stuffing rather than foam or snow."""
    if outline:
        for circles in clumps:
            for cx, cy, r in circles:
                disc(cx, cy, r + 3.5, r + 3.5, INK)
    for circles in clumps:
        for cx, cy, r in circles:
            disc(cx, cy + r * 0.22, r, r * 0.92, FLUFF_SHADE)
    for circles in clumps:
        for cx, cy, r in circles:
            disc(cx, cy - r * 0.08, r * 0.94, r * 0.88, FLUFF)
    for circles in clumps:
        for cx, cy, r in circles:
            if r < 27:
                continue
            fibres = random.Random(int(cx * 11 + cy * 7))
            for _ in range(2):
                ang = fibres.uniform(0, math.tau)
                x0 = cx + math.cos(ang) * r * 0.35
                y0 = cy + math.sin(ang) * r * 0.3
                stroke([(x0, y0),
                        (x0 + fibres.uniform(-r * 0.5, r * 0.5),
                         y0 + fibres.uniform(-6, 10))], FIBER, 3)


# ------------------------------------------------------------------- room
pen.rectangle([0, 0, SIZE * SS, SIZE * SS], fill=WALL)
for panel_x in (170, 512, 854):
    rounded(panel_x - 140, 60, panel_x + 140, 470, 18, WALL,
            outline=WALL_PANEL, width=6)
pen.rectangle([0, 880 * SS, SIZE * SS, SIZE * SS], fill=FLOOR)
stroke([(0, 880), (1024, 880)], INK, 7, curved=False)
for board_x in range(60, 1024, 150):
    stroke([(board_x, 884), (board_x - 40, 1024)], FLOOR_SEAM, 5,
           curved=False)

# Picture frame knocked crooked by the blast (abstract landscape).
frame_cx, frame_cy = 165, 185
blob(rotated([(95, 115), (235, 115), (235, 255), (95, 255)],
             frame_cx, frame_cy, 7), (58, 36, 22), width=7, curved=False)
blob(rotated([(112, 132), (218, 132), (218, 238), (112, 238)],
             frame_cx, frame_cy, 7), CREAM, outline=None, curved=False)
sun_x, sun_y = rotated([(185, 165)], frame_cx, frame_cy, 7)[0]
disc(sun_x, sun_y, 20, 20, CUSHION)
blob(rotated([(112, 238), (150, 185), (185, 220), (218, 195), (218, 238)],
             frame_cx, frame_cy, 7), (70, 130, 110), outline=None,
     curved=False)

# ------------------------------------------------------------------- sofa
rounded(105, 838, 150, 892, 10, (58, 36, 22), width=6)      # legs
rounded(874, 838, 919, 892, 10, (58, 36, 22), width=6)
rounded(60, 495, 964, 775, 70, SOFA, width=8)               # backrest
rounded(105, 535, 492, 745, 45, SOFA_LIGHT, outline=SOFA_DARK, width=6)
rounded(532, 535, 919, 745, 45, SOFA_LIGHT, outline=SOFA_DARK, width=6)
rounded(60, 720, 964, 878, 40, SOFA, width=8)               # seat base
stroke([(70, 800), (954, 800)], SOFA_DARK, 6, curved=False)
rounded(48, 575, 198, 862, 62, SOFA, width=8)               # arms
rounded(826, 575, 976, 862, 62, SOFA, width=8)
disc(123, 640, 52, 40, SOFA_LIGHT, outline=SOFA_DARK, width=5)
disc(901, 640, 52, 40, SOFA_LIGHT, outline=SOFA_DARK, width=5)

# ------------------------------------------------- back mound of stuffing
# Behind the dog and the cushion shells, bursting up between them.
mound = []
for _ in range(42):
    ang = rng.uniform(0, math.tau)
    rad = math.sqrt(rng.uniform(0, 1))
    mound.append(clump(512 + math.cos(ang) * rad * 262,
                       748 + math.sin(ang) * rad * 112 - 34,
                       rng.uniform(30, 56)))
for side in (-1, 1):                       # taller bursts at each tear
    for _ in range(8):
        mound.append(clump(512 + side * rng.uniform(95, 150),
                           rng.uniform(600, 725), rng.uniform(24, 42)))
fluff_layer(mound)


# ------------------------------------------- torn cushion halves (anti-halo)
def cushion_half(side, top_y, reach):
    """One half of the exploded cushion, flung low and outward.

    The outer edge is the cushion's original sewn seam -- long, nearly
    straight, with piping -- while the edge facing the dog is a jagged
    tear with a pale band of inner lining showing. That seam-versus-tear
    asymmetry is what sells "one cushion ripped in two" instead of two
    round cushions framing the dog like a halo. A clear gap of sofa and
    stuffing is left between each shell and the dog's body.
    """
    def X(off):
        return 512 + side * off

    # Sewn outer shell: flattened D, straightish top/bottom seams.
    seam = [(X(168), top_y), (X(reach - 128), top_y + 4),
            (X(reach - 44), top_y + 24), (X(reach), top_y + 90),
            (X(reach - 4), top_y + 192), (X(reach - 58), top_y + 244),
            (X(reach - 142), top_y + 260), (X(196), top_y + 262)]
    seam_curve = smooth(seam, closed=False)

    # Jagged torn edge facing the dog, teeth pointing inward.
    tear = []
    teeth = 11
    for i in range(teeth + 1):
        t = i / teeth
        y = (top_y + 262) + (top_y - (top_y + 262)) * t
        bow = 196 + 34 * math.sin(math.pi * t)
        off = bow + (38 if i % 2 else -24) if 0 < i < teeth else 168
        tear.append((X(off + rng.uniform(-4, 4)), y + rng.uniform(-4, 4)))

    shell = seam_curve + tear

    # Pale lining first, shifted toward the dog so a bright band of it
    # stays visible all along the tear, clear of the stuffing mound.
    lining_tear = [(x - side * 26, y) for x, y in tear]
    blob(seam_curve + lining_tear, LINING, width=6, curved=False)

    # Mustard shell with diagonal cream stripes, clipped to the shape.
    mask = Image.new("L", (SIZE * SS, SIZE * SS), 0)
    ImageDraw.Draw(mask).polygon(scaled(shell), fill=255)
    fabric = Image.new("RGB", (SIZE * SS, SIZE * SS), CUSHION)
    brush = ImageDraw.Draw(fabric)
    brush.rectangle([0, (top_y + 188) * SS, SIZE * SS, SIZE * SS],
                    fill=CUSHION_DARK)
    for k in range(-9, 10):
        x0 = 512 + side * 258 + k * 52
        brush.line([(x0 - 130) * SS, 470 * SS, (x0 + 130) * SS, 920 * SS],
                   fill=STRIPE, width=int(17 * SS))
        brush.line([(x0 - 130) * SS, (top_y + 188) * SS,
                    (x0 - 130 + (920 - top_y - 188) * 260 / 450) * SS,
                    920 * SS], fill=(224, 196, 152), width=int(17 * SS))
    canvas.paste(fabric, (0, 0), mask)
    pen.line(scaled(shell + [shell[0]]), fill=INK, width=int(7 * SS),
             joint="curve")
    # Ink the lining's torn edge too, so the pale band reads as a layer.
    pen.line(scaled(lining_tear), fill=INK, width=int(4.5 * SS),
             joint="curve")

    # Piping stitches along the sewn seam.
    for i in range(3, len(seam_curve) - 3, 7):
        x, y = seam_curve[i]
        inward = -side
        stroke([(x + inward * 4, y - 7), (x + inward * 16, y + 5)],
               STRIPE, 4, curved=False)
    return seam_curve


left_seam = cushion_half(-1, top_y=568, reach=372)    # slightly larger
right_seam = cushion_half(1, top_y=582, reach=356)    # ...and lower: no mirror

def fabric_strip(points, flip):
    """A torn ribbon of cushion fabric draped over the seat front."""
    blob(points, CUSHION, width=6)
    (x0, y0), (x1, y1) = points[1], points[-2]
    for t in (0.3, 0.62):
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t
        stroke([(x - 16 * flip, y - 14), (x + 14 * flip, y + 16)],
               STRIPE, 9, curved=False)


fabric_strip([(168, 838), (138, 876), (124, 918), (154, 932),
              (164, 904), (194, 924), (206, 888), (214, 846)], flip=1)
fabric_strip([(806, 822), (838, 866), (852, 902), (826, 912),
              (818, 888), (796, 900), (788, 862), (776, 830)], flip=-1)

# ---------------------------------------------------------------- dog body
for side in (-1, 1):                                  # sitting haunches
    hx = 512 + side * 140
    blob([(hx - side * 64, 644), (hx + side * 80, 664),
          (hx + side * 98, 770), (hx + side * 62, 848),
          (hx - side * 56, 848), (hx - side * 84, 742)], FUR, width=7)
    for fy in (718, 764, 806):                        # feathering
        stroke([(hx + side * 30, fy), (hx + side * 74, fy + 22)],
               FUR_DARK, 6)

# Torso with a broad, puffed-out chest: proud, not merely unbothered.
blob([(392, 512), (632, 512), (660, 676), (634, 845), (390, 845),
       (364, 676)], FUR, width=7)
for px in (466, 558):                                 # polite front legs
    blob([(px - 29, 585), (px + 29, 585), (px + 31, 848), (px - 31, 848)],
         FUR, outline=None, curved=False)
    stroke([(px - 29, 620), (px - 31, 845)], INK, 6.5, curved=False)
    stroke([(px + 29, 620), (px + 31, 845)], INK, 6.5, curved=False)
    stroke([(px - 19, 690), (px - 18, 820)], FUR_DARK, 7)

chest = [(512, 464), (598, 500), (612, 596), (588, 660), (606, 652),
         (570, 734), (588, 728), (544, 802), (480, 802), (436, 728),
         (454, 734), (418, 652), (436, 660), (412, 596), (426, 500)]
blob(chest, CREAM, outline=None)
stroke(smooth(chest), INK, 4.5)                       # feathered edge

# Stuffing spilling in front of the haunches, around the legs.
spill = []
for _ in range(30):
    x = rng.uniform(252, 772)
    spill.append(clump(x, rng.uniform(824, 884) - abs(x - 512) * 0.05,
                       rng.uniform(20, 38)))
fluff_layer(spill)

# Big contrast zipper along the bottom seam of the left shell:
# pale tape, dark teeth, chunky slider -- readable at thumbnail size.
zip_a, zip_b = (330, 834), (196, 812)
stroke([zip_a, zip_b], LINING, 30, curved=False)
stroke([zip_a, zip_b], INK, 5, curved=False)
for i in range(9):
    t = i / 8
    x = zip_a[0] + (zip_b[0] - zip_a[0]) * t
    y = zip_a[1] + (zip_b[1] - zip_a[1]) * t
    stroke([(x - 4, y - 11), (x + 4, y + 11)], INK, 5, curved=False)
rounded(154, 784, 200, 836, 9, METAL, width=6)        # slider body
disc(177, 850, 14, 14, None, outline=INK, width=6)    # pull ring



# Feathered tail sweeping right across the seat, wagging with pride.
blob([(632, 806), (716, 780), (806, 786), (852, 818), (824, 838),
       (838, 856), (788, 856), (796, 876), (740, 864), (738, 882),
       (688, 858), (652, 866), (632, 838)], FUR, width=7)
blob([(700, 842), (776, 838), (800, 858), (744, 862), (706, 858)],
     CREAM, outline=None)
for fx, fy in [(742, 812), (790, 824), (700, 826)]:
    stroke([(fx - 30, fy), (fx + 16, fy + 9)], FUR_DARK, 6)
for i, (mx, my) in enumerate([(864, 772), (884, 808), (866, 846)]):
    stroke([(mx, my), (mx + 26, my + (10 if i != 1 else 0))], INK, 5)

for px in (466, 558):                                 # paws planted neatly
    blob([(px - 30, 824), (px + 30, 824), (px + 46, 852), (px + 34, 876),
          (px - 34, 876), (px - 46, 852)], FUR, width=7)
    for tx in (-15, 13):
        stroke([(px + tx, 850), (px + tx, 872)], INK, 4.5, curved=False)
fluff_layer([clump(428, 836, 16)])                    # telltale paw clump

# -------------------------------------------------------------------- ears
for side in (-1, 1):
    ex = 512 + side * 140
    blob([(ex - side * 30, 226), (ex + side * 64, 256),
          (ex + side * 80, 390), (ex + side * 54, 504),
          (ex + side * 12, 540), (ex - side * 28, 500),
          (ex - side * 46, 368)], EAR, width=7)
    for fy in (328, 388, 444):
        stroke([(ex - side * 2, fy), (ex + side * 36, fy + 26)], EAR_DARK, 7)
    for fy in (470, 500):
        stroke([(ex - side * 6, fy), (ex + side * 32, fy + 16)], EAR_DARK, 6)

# -------------------------------------------------------------------- head
# Broad skull, fluffy cheeks, chin held high.
blob([(512, 182), (614, 202), (670, 288), (664, 394), (630, 474),
       (650, 466), (590, 536), (512, 554), (434, 536), (374, 466),
       (394, 474), (360, 394), (354, 288), (410, 202)], FUR, width=8)
blob([(512, 296), (552, 356), (556, 448), (512, 488), (468, 448),
      (472, 356)], CREAM, outline=None)               # forehead blaze
blob([(452, 384), (572, 384), (586, 452), (552, 520), (472, 520),
      (438, 452)], CREAM, width=6)                    # long muzzle
for side in (-1, 1):
    stroke([(512 + side * 120, 416), (512 + side * 106, 488)], FUR_DARK, 8)

blob([(478, 424), (546, 424), (553, 454), (528, 480), (496, 480),
      (471, 454)], NOSE, width=6)                     # big innocent nose
disc(495, 441, 11, 7, (122, 102, 94))
stroke([(512, 482), (512, 496)], INK, 5, curved=False)
stroke([(458, 500), (492, 512), (530, 508), (566, 486)], INK, 6)
stroke([(566, 486), (579, 471)], INK, 6)              # smug upturned corner
disc(512, 527, 26, 10, (232, 204, 168))               # chin shadow

# Eyes: lids lowered only ~35% (relaxed, not sleepy), pupils slid
# sideways at the viewer in classic side-eye denial, bright highlights.
for side in (-1, 1):
    ex, ey = 512 + side * 84, 348
    disc(ex, ey, 35, 29, WHITE, outline=INK, width=6)
    disc(ex - 13, ey + 6, 18, 20, (92, 52, 26))       # iris, slid left
    disc(ex - 14, ey + 6, 10, 11.5, NOSE)
    disc(ex - 20, ey - 1, 5.5, 5.5, WHITE)            # highlight
    lid = [(ex - 37, ey - 12), (ex - 18, ey - 29), (ex + 16, ey - 30),
           (ex + 37, ey - 14), (ex + 20, ey - 9), (ex - 6, ey - 14),
           (ex - 29, ey - 8)]
    blob(lid, FUR, outline=None)
    stroke([(ex - 36, ey - 10), (ex - 8, ey - 16), (ex + 22, ey - 12),
            (ex + 37, ey - 15)], INK, 7)              # lash line
stroke([(392, 286), (428, 265), (466, 277)], INK, 9)  # left brow raised
stroke([(562, 294), (600, 290), (634, 296)], INK, 9)  # right brow unbothered

# Crooked crown of stuffing, unnoticed; one clump stuck to the nose.
fluff_layer([clump(x, y, r) for x, y, r in
             [(434, 202, 22), (475, 178, 27), (516, 190, 21),
              (549, 214, 15)]])
fluff_layer([clump(466, 434, 15)])                    # on the nose
fluff_layer([clump(656, 448, 16)])                    # on the right ear
fluff_layer([clump(440, 584, 15)])                    # on the chest

# ----------------------------------------------------------- floating fluff
floaters, tries = [], 0
while len(floaters) < 27 and tries < 400:
    tries += 1
    x, y = rng.uniform(55, 969), rng.uniform(105, 625)
    if 330 < x < 700 and 130 < y < 575:               # keep the face clear
        continue
    if 60 < x < 290 and 90 < y < 290:                 # keep the frame clear
        continue
    floaters.append(clump(x, y, rng.uniform(11, 26)))
fluff_layer(floaters)
for circles in floaters[::6]:                         # motion ticks
    cx, cy, r = circles[0]
    stroke([(cx - r - 16, cy + 12), (cx - r - 4, cy + 4)], FLUFF_SHADE, 5)

# --------------------------------------------------------- foreground fluff
fluff_layer([clump(rng.uniform(40, 984), rng.uniform(905, 1005),
                   rng.uniform(18, 42)) for _ in range(17)])
blob([(118, 952), (196, 934), (224, 972), (168, 996), (112, 984)],
     CUSHION, width=6)                                # fabric scrap, floor
stroke([(132, 950), (180, 990)], STRIPE, 10, curved=False)
stroke([(168, 940), (208, 976)], STRIPE, 10, curved=False)

# ------------------------------------------------------------------ output
entry = canvas.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.environ.get(
        "OUTPUT_PATH", "/output/entry.png")
    try:
        os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
        entry.save(target, "PNG", optimize=True)
    except OSError:
        target = os.path.join(os.getcwd(), "entry.png")
        entry.save(target, "PNG", optimize=True)
    print("wrote %s (%d bytes)" % (target, os.path.getsize(target)))


if __name__ == "__main__":
    main()
