#!/usr/bin/env python3
"""Sleepy owl barista pouring a crooked-heart latte.

Pure standard library: a tiny scanline rasterizer drawn at 2x and
box-downsampled, plus a hand-written PNG encoder (zlib + struct).
"""
import math
import os
import struct
import zlib

SS = 2
W = 1024
S = W * SS
canvas = bytearray(S * S * 3)


def C(hexstr):
    return bytes((int(hexstr[1:3], 16), int(hexstr[3:5], 16), int(hexstr[5:7], 16)))


def span(y, x0, x1, col):
    y = int(round(y * SS))
    if y < 0 or y >= S:
        return
    a = max(0, int(round(x0 * SS)))
    b = min(S - 1, int(round(x1 * SS)))
    if b < a:
        return
    i = (y * S + a) * 3
    canvas[i:i + (b - a + 1) * 3] = col * (b - a + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS)):
        yy = y / SS
        span(yy, x0, x1, col)


def ellipse(cx, cy, rx, ry, col):
    y0 = int((cy - ry) * SS)
    y1 = int((cy + ry) * SS)
    for yy in range(y0, y1 + 1):
        y = yy / SS
        t = (y - cy) / ry
        if abs(t) >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        span(y, cx - dx, cx + dx, col)


def polygon(points, col):
    ys = [p[1] for p in points]
    y0 = int(min(ys) * SS)
    y1 = int(max(ys) * SS)
    n = len(points)
    for yy in range(y0, y1 + 1):
        y = yy / SS
        nodes = []
        for i in range(n):
            x1, yy1 = points[i]
            x2, yy2 = points[(i + 1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                nodes.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], col)


def stamp(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def thick_line(points, r0, r1, col):
    """Polyline drawn by stamping discs, radius easing r0 -> r1."""
    total = 0.0
    segs = []
    for i in range(len(points) - 1):
        d = math.hypot(points[i + 1][0] - points[i][0],
                       points[i + 1][1] - points[i][1])
        segs.append(d)
        total += d
    done = 0.0
    for i, d in enumerate(segs):
        steps = max(2, int(d / 3))
        for k in range(steps + 1):
            t = k / steps
            x = points[i][0] + (points[i + 1][0] - points[i][0]) * t
            y = points[i][1] + (points[i + 1][1] - points[i][1]) * t
            frac = (done + d * t) / total if total else 0.0
            stamp(x, y, r0 + (r1 - r0) * frac, col)
        done += d


def bezier(p0, p1, p2, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return pts


def arc_points(cx, cy, rx, ry, a0, a1, n=36):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n),
             cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def arch(cx, top, half_w, bottom, col):
    pts = [(cx - half_w, bottom), (cx - half_w, top + half_w)]
    pts += arc_points(cx, top + half_w, half_w, half_w,
                      math.pi, 2 * math.pi, 28)
    pts.append((cx + half_w, bottom))
    polygon(pts, col)


def rounded_rect(x0, y0, x1, y1, r, col):
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, col)


# ---------------------------------------------------------------- palette
CREAM_BG = C("#f8e7c6")
PEACH_BG = C("#f2c794")
WALL_LINE = C("#e8b57e")
WINDOW_SKY = C("#fbe3ae")
SUN = C("#ffb36b")
HILL = C("#c9c48f")
FRAME = C("#9a6a42")
LAMP_GLOW = C("#fceabb")
LAMP = C("#e0a458")
LAMP_DARK = C("#b97c3a")
COUNTER_TOP = C("#b57e4e")
COUNTER = C("#96633a")
COUNTER_LINE = C("#7d512c")
SHADOW = C("#7d512c")
OWL = C("#8a5a36")
OWL_DARK = C("#6f4527")
OWL_DEEP = C("#57331c")
FACE = C("#f7e8c8")
FACE_SHADE = C("#ecd3a4")
BELLY = C("#e9cf9f")
WHITE = C("#fffdf6")
IRIS = C("#5a3a1e")
PUPIL = C("#241407")
BEAK = C("#e8973f")
BLUSH = C("#f0a58a")
APRON = C("#2e7d78")
APRON_DARK = C("#22625e")
APRON_LIGHT = C("#3f9791")
STEEL = C("#c9d4d8")
STEEL_DARK = C("#93a7ae")
STEEL_DEEP = C("#6e868f")
MILK = C("#fffaf0")
MILK_SHADE = C("#e6cba0")
MUG = C("#c65b4e")
MUG_DARK = C("#a34438")
MUG_LIGHT = C("#d97a68")
COFFEE = C("#4a2a16")
COFFEE_LIGHT = C("#6b4226")
STEAM = C("#fff6e2")


def background():
    for yy in range(S):
        t = yy / S
        col = bytes(int(CREAM_BG[i] + (PEACH_BG[i] - CREAM_BG[i]) * t)
                    for i in range(3))
        i = yy * S * 3
        canvas[i:i + S * 3] = col * S
    # arched morning window, upper right, low contrast
    arch(748, 56, 196, 430, FRAME)
    arch(748, 72, 180, 430, WINDOW_SKY)
    ellipse(688, 238, 66, 66, SUN)
    ellipse(700, 458, 168, 78, HILL)
    ellipse(856, 472, 128, 66, C("#b7b87e"))
    for yy in range(430, 580):
        t = yy / W
        col = bytes(int(CREAM_BG[i] + (PEACH_BG[i] - CREAM_BG[i]) * t)
                    for i in range(3))
        rect(540, yy, 1024, yy + 1, col)
    for yy in range(398, 430):
        t = yy / W
        col = bytes(int(CREAM_BG[i] + (PEACH_BG[i] - CREAM_BG[i]) * t)
                    for i in range(3))
        rect(946, yy, 1024, yy + 1, col)
    rect(740, 92, 756, 430, FRAME)
    rect(570, 286, 926, 300, FRAME)
    thick_line(arc_points(748, 252, 188, 188, math.pi, 2 * math.pi),
               9, 9, FRAME)
    rect(552, 252, 568, 438, FRAME)
    rect(928, 252, 944, 438, FRAME)
    rect(552, 424, 944, 440, FRAME)
    # hanging lamp, upper left corner
    ellipse(138, 176, 96, 96, LAMP_GLOW)
    rect(134, 0, 142, 112, OWL_DEEP)
    polygon([(82, 184), (194, 184), (162, 108), (114, 108)], LAMP)
    polygon([(82, 184), (138, 184), (138, 108), (114, 108)], LAMP_DARK)
    ellipse(138, 190, 36, 17, C("#ffd98f"))
    # counter
    rect(0, 812, 1024, 1024, COUNTER)
    rect(0, 788, 1024, 824, COUNTER_TOP)
    rect(0, 788, 1024, 796, C("#c99a63"))
    for x in (128, 384, 640, 896):
        rect(x, 840, x + 6, 1024, COUNTER_LINE)
    ellipse(370, 826, 250, 30, SHADOW)


def owl():
    # ruffled side feathers behind the body
    for pts in (
        [(196, 344), (146, 292), (220, 272), (196, 218), (272, 240),
         (282, 176), (348, 224), (384, 162), (432, 226), (492, 182),
         (506, 258), (566, 238), (540, 322), (592, 356), (532, 408),
         (556, 486), (466, 478), (364, 516), (262, 478), (186, 500),
         (210, 414), (148, 396), (196, 360)],
    ):
        polygon(pts, OWL_DARK)
    # round body
    ellipse(364, 548, 238, 292, OWL)
    ellipse(364, 610, 196, 232, C("#96683f"))
    # stray ruffled tufts on top
    thick_line(bezier((326, 268), (296, 204), (240, 186)), 15, 6, OWL_DARK)
    thick_line(bezier((396, 252), (402, 178), (452, 142)), 15, 6, OWL_DARK)
    thick_line(bezier((456, 272), (502, 216), (548, 202)), 13, 6, OWL_DARK)
    # big facial disc: two overlapping lobes
    ellipse(300, 404, 122, 138, FACE)
    ellipse(434, 404, 122, 138, FACE)
    ellipse(367, 486, 150, 104, FACE)
    ellipse(367, 300, 128, 66, FACE_SHADE)
    ellipse(300, 404, 122, 138, FACE)
    ellipse(434, 404, 122, 138, FACE)
    ellipse(367, 486, 150, 104, FACE)
    # brow shading arcs
    thick_line(arc_points(300, 386, 88, 84, math.pi * 1.12, math.pi * 1.78),
               9, 9, FACE_SHADE)
    thick_line(arc_points(434, 386, 88, 84, math.pi * 1.22, math.pi * 1.88),
               9, 9, FACE_SHADE)
    # wide earnest eye (viewer left), pupil glancing down at the mug
    ellipse(298, 402, 57, 62, WHITE)
    ellipse(314, 420, 34, 38, IRIS)
    ellipse(318, 424, 19, 22, PUPIL)
    ellipse(306, 406, 9, 11, WHITE)
    ellipse(330, 440, 5, 6, WHITE)
    thick_line(arc_points(298, 398, 60, 64, math.pi * 1.02, math.pi * 1.96),
               8, 8, OWL_DEEP)
    # half-shut eye (viewer right): heavy drooping lid, peeking crescent
    ellipse(438, 404, 55, 58, WHITE)
    ellipse(452, 428, 30, 32, IRIS)
    ellipse(456, 434, 16, 18, PUPIL)
    ellipse(446, 420, 7, 8, WHITE)
    ellipse(438, 358, 66, 48, C("#e5c48d"))
    polygon([(372, 364), (504, 364), (496, 402), (452, 424),
             (404, 418), (380, 394)], C("#e5c48d"))
    thick_line(bezier((376, 396), (438, 430), (500, 392)), 10, 10, OWL_DEEP)
    for x0, y0, x1, y1 in ((400, 414, 392, 434), (442, 424, 440, 446),
                           (482, 410, 490, 430)):
        thick_line([(x0, y0), (x1, y1)], 6, 4, OWL_DEEP)
    # sleepy brow over the droopy eye, raised brow over the wide eye
    thick_line(bezier((248, 318), (300, 292), (352, 316)), 10, 10, OWL_DARK)
    thick_line(bezier((392, 344), (442, 330), (494, 348)), 10, 10, OWL_DARK)
    # beak + blush
    polygon([(367, 448), (398, 474), (367, 508), (336, 474)], BEAK)
    polygon([(367, 448), (398, 474), (367, 508)], C("#d17f2e"))
    ellipse(238, 486, 34, 20, BLUSH)
    ellipse(500, 486, 34, 20, BLUSH)
    # belly peeking either side of the apron
    ellipse(212, 700, 52, 110, BELLY)
    ellipse(522, 700, 52, 110, BELLY)
    for cx in (212, 522):
        for cy in (650, 706, 762):
            thick_line(arc_points(cx, cy, 30, 22, math.pi * 0.15,
                                  math.pi * 0.85), 6, 6, C("#d9b87e"))
    # apron: straps, bib, skirt, pocket
    thick_line([(286, 566), (252, 470)], 20, 20, APRON_DARK)
    thick_line([(452, 566), (486, 470)], 20, 20, APRON_DARK)
    polygon([(262, 566), (476, 566), (540, 836), (198, 836)], APRON)
    polygon([(262, 566), (330, 566), (286, 836), (198, 836)], APRON_LIGHT)
    rect(252, 556, 486, 584, APRON_DARK)
    ellipse(292, 570, 11, 11, C("#f2c14e"))
    ellipse(446, 570, 11, 11, C("#f2c14e"))
    rounded_rect(304, 688, 434, 792, 18, C("#f7e8c8"))
    rounded_rect(318, 702, 420, 778, 14, APRON_DARK)
    thick_line([(318, 726), (420, 726)], 6, 6, C("#f7e8c8"))
    ellipse(369, 752, 20, 14, C("#f2c14e"))
    # coral neckerchief tucked between the apron straps
    polygon([(316, 528), (418, 528), (367, 596)], MUG)
    ellipse(367, 532, 24, 15, MUG_DARK)
    # left wing resting at the side
    polygon([(222, 568), (168, 606), (140, 676), (138, 756),
             (164, 822), (214, 846), (244, 786), (248, 682),
             (240, 606)], OWL_DARK)
    polygon([(222, 584), (182, 620), (160, 686), (160, 752),
             (182, 808), (216, 826), (234, 770), (236, 682),
             (232, 616)], OWL)
    thick_line(bezier((196, 640), (176, 716), (188, 796)), 7, 7, OWL_DEEP)
    thick_line(bezier((220, 656), (206, 728), (212, 802)), 7, 7, OWL_DEEP)
    # feet on the counter
    for cx in (282, 452):
        for dx in (-26, 0, 26):
            ellipse(cx + dx, 846, 17, 12, BEAK)


def pitcher_and_pour():
    # right wing reaching up to the pitcher handle
    thick_line(bezier((516, 614), (596, 540), (640, 462)), 46, 34, OWL_DARK)
    thick_line(bezier((540, 646), (610, 572), (648, 500)), 12, 8, OWL_DEEP)
    # steel pitcher, tilted toward the mug
    thick_line(arc_points(648, 452, 52, 62, math.pi * 0.55, math.pi * 1.62),
               15, 15, STEEL_DEEP)
    polygon([(640, 372), (756, 404), (806, 452), (742, 470),
             (716, 566), (632, 540), (618, 446)], STEEL)
    polygon([(640, 372), (700, 388), (672, 552), (632, 540),
             (618, 446)], STEEL_DARK)
    polygon([(700, 388), (756, 404), (806, 452), (742, 470),
             (716, 566), (672, 552)], C("#dde7ea"))
    ellipse(700, 390, 66, 24, STEEL_DEEP)
    ellipse(700, 386, 54, 17, MILK)
    polygon([(748, 402), (820, 448), (752, 474)], STEEL)
    thick_line([(668, 430), (652, 516)], 10, 10, WHITE)
    # thick milk stream arcing down into the mug
    stream = bezier((806, 456), (858, 540), (812, 632), 48)
    thick_line([(x + 5, y + 4) for x, y in stream], 13, 9, MILK_SHADE)
    thick_line(stream, 12, 8, MILK)
    ellipse(812, 640, 30, 12, MILK)


def mug():
    # handle behind the body
    thick_line(arc_points(936, 758, 66, 92, -math.pi * 0.52, math.pi * 0.52),
               24, 24, MUG_DARK)
    thick_line(arc_points(936, 758, 66, 92, -math.pi * 0.52, math.pi * 0.52),
               15, 15, MUG)
    # oversized ceramic body
    polygon([(648, 634), (952, 634), (932, 856), (892, 894),
             (708, 894), (668, 856)], MUG)
    polygon([(648, 634), (724, 634), (712, 894), (668, 856)], MUG_LIGHT)
    polygon([(880, 634), (952, 634), (932, 856), (892, 894),
             (852, 894)], MUG_DARK)
    thick_line([(692, 690), (686, 820)], 12, 12, C("#e79a8a"))
    # saucer
    ellipse(800, 900, 178, 27, C("#f7e8c8"))
    ellipse(800, 895, 178, 25, WHITE)
    ellipse(800, 893, 112, 16, C("#ecd9b4"))
    # coffee surface
    ellipse(800, 634, 158, 56, MUG_DARK)
    ellipse(800, 630, 150, 51, COFFEE)
    ellipse(742, 618, 86, 30, COFFEE_LIGHT)
    ellipse(800, 630, 150, 51, COFFEE) if False else None
    crooked_heart()
    # steam curls
    for x0, sway, phase in ((876, 22, 0.0), (916, -14, 2.4)):
        pts = [(x0 + sway * math.sin(i / 4.6 + phase), 572 - i * 11)
               for i in range(11)]
        thick_line(pts, 7, 4, STEAM)


def crooked_heart():
    """Huge lopsided heart: one fat lobe, one squashed lobe, tilted."""
    cx, cy = 812, 630
    tilt = math.radians(-10)
    pts = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        # fatten the left lobe, squash the right one flat
        x = x * 1.22 if x < 0 else x * 0.70
        px = x * 5.9
        py = -y * 3.05
        rx = px * math.cos(tilt) - py * math.sin(tilt)
        ry = px * math.sin(tilt) + py * math.cos(tilt)
        pts.append((cx + rx, cy + ry))
    polygon(pts, MILK)
    # one drip escaping toward the rim, plus a stray dot
    polygon([(902, 650), (934, 664), (906, 672)], MILK)
    ellipse(908, 660, 17, 9, MILK)
    ellipse(946, 672, 8, 5, MILK)
    ellipse(688, 656, 9, 5, MILK)


def downsample():
    out = bytearray(W * W * 3)
    for y in range(W):
        row0 = (2 * y) * S * 3
        row1 = (2 * y + 1) * S * 3
        base = y * W * 3
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            o = base + 3 * x
            out[o] = (canvas[i0] + canvas[i0 + 3] + canvas[i1]
                      + canvas[i1 + 3]) >> 2
            out[o + 1] = (canvas[i0 + 1] + canvas[i0 + 4] + canvas[i1 + 1]
                          + canvas[i1 + 4]) >> 2
            out[o + 2] = (canvas[i0 + 2] + canvas[i0 + 5] + canvas[i1 + 2]
                          + canvas[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        raw += pixels[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    background()
    owl()
    mug()
    pitcher_and_pour()
    # redraw the coffee heart over the stream's landing splash
    ellipse(800, 630, 150, 51, COFFEE)
    ellipse(742, 618, 86, 30, COFFEE_LIGHT)
    crooked_heart()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample())


if __name__ == "__main__":
    main()
