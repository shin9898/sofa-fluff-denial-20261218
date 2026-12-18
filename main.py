"""Sofa Fluff Denial: draws entry.png with the Python standard library only.

A proud golden retriever sits in front of a sofa whose cushion has exploded
into fluff, wearing a halo and asking "WHAT FLUFF?" while a tuft of stuffing
is still stuck to its nose.

Everything is drawn by a small software rasterizer below (polygons, circles,
strokes), supersampled 2x for anti-aliasing and written as a PNG with zlib.
No external images, fonts or packages are used.  The only randomness is a
seeded random.Random, so every run writes the same bytes.

Output: /output/entry.png when /output exists (the grader's layout),
otherwise entry.png next to this file.  A path given as the first argument
overrides both.
"""

import math
import os
import random
import struct
import sys
import zlib

SIZE = 1024
SS = 2  # supersampling factor
W = H = SIZE * SS

INK = (58, 38, 30)


class Canvas:
    def __init__(self, color):
        self.buf = bytearray(bytes(color) * (W * H))

    def span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W, x1)
        if x1 <= x0:
            return
        i = (y * W + x0) * 3
        self.buf[i:i + 3 * (x1 - x0)] = bytes(color) * (x1 - x0)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(round(y0 * SS)), int(round(y1 * SS))):
            self.span(y, int(round(x0 * SS)), int(round(x1 * SS)), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        if rx <= 0 or ry <= 0:
            return
        for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
            dy = (y + 0.5 - cy) / ry
            if dy * dy >= 1:
                continue
            hw = rx * math.sqrt(1 - dy * dy)
            self.span(y, int(math.ceil(cx - hw - 0.5)), int(math.ceil(cx + hw - 0.5)), color)

    def polygon(self, pts, color):
        p = [(x * SS, y * SS) for x, y in pts]
        n = len(p)
        if n < 3:
            return
        edges = []
        for i in range(n):
            x0, y0 = p[i]
            x1, y1 = p[(i + 1) % n]
            if y0 != y1:
                edges.append((x0, y0, x1, y1))
        ymin = int(math.floor(min(y for _, y in p)))
        ymax = int(math.ceil(max(y for _, y in p)))
        for y in range(max(0, ymin), min(H, ymax + 1)):
            sy = y + 0.5
            xs = []
            for x0, y0, x1, y1 in edges:
                if (y0 <= sy < y1) or (y1 <= sy < y0):
                    xs.append(x0 + (sy - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.span(y, int(math.ceil(xs[k] - 0.5)), int(math.ceil(xs[k + 1] - 0.5)), color)

    def line(self, a, b, width, color):
        (x0, y0), (x1, y1) = a, b
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        r = width / 2.0
        if length > 1e-9:
            nx, ny = -dy / length * r, dx / length * r
            self.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                          (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self.circle(x0, y0, r, color)
        self.circle(x1, y1, r, color)

    def stroke(self, pts, width, color, closed=False):
        seq = list(pts) + ([pts[0]] if closed else [])
        for a, b in zip(seq, seq[1:]):
            self.line(a, b, width, color)

    def shape(self, pts, fill, outline=INK, width=6):
        self.polygon(pts, fill)
        if outline is not None:
            self.stroke(pts, width, outline, closed=True)

    def to_png(self):
        rows = []
        buf = self.buf
        row_len = W * 3
        for oy in range(SIZE):
            r0 = buf[(2 * oy) * row_len:(2 * oy + 1) * row_len]
            r1 = buf[(2 * oy + 1) * row_len:(2 * oy + 2) * row_len]
            out = bytearray(SIZE * 3)
            for c in range(3):
                out[c::3] = bytes((a + b + d + e + 2) >> 2 for a, b, d, e in
                                  zip(r0[c::6], r0[c + 3::6], r1[c::6], r1[c + 3::6]))
            rows.append(b"\x00" + bytes(out))
        raw = b"".join(rows)

        def chunk(tag, data):
            body = tag + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

        ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- geometry

def ellipse_pts(cx, cy, rx, ry, angle=0.0, n=72):
    ca, sa = math.cos(angle), math.sin(angle)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts


def rounded_rect(x0, y0, x1, y1, r, n=8):
    pts = []
    corners = [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]
    for cx, cy, start in corners:
        for i in range(n + 1):
            a = math.radians(start + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def bezier(p0, p1, p2, p3, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return pts


def oval(cv, cx, cy, rx, ry, fill, angle=0.0, width=6):
    cv.shape(ellipse_pts(cx, cy, rx, ry, angle), fill, INK, width)


# ---------------------------------------------------------------- lettering

GLYPHS = {
    "W": [[(0, 0), (1, 6), (2, 2.6), (3, 6), (4, 0)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.8, 3.9), (3.2, 3.9)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 2.9), (3, 2.9)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "U": [[(0, 0), (0, 4.6), (0.6, 5.6), (1.6, 6), (2.4, 6), (3.4, 5.6), (4, 4.6), (4, 0)]],
    "?": [[(0, 1.4), (0.5, 0.4), (1.5, 0), (2.5, 0), (3.5, 0.4), (4, 1.4), (3.6, 2.4), (2.1, 3.3), (2, 4.4)]],
}


def text(cv, s, cx, top, scale, width, color):
    adv = 5.4 * scale
    x = cx - (len(s) * adv - 1.4 * scale) / 2
    for ch in s:
        for stroke in GLYPHS[ch]:
            cv.stroke([(x + gx * scale, top + gy * scale) for gx, gy in stroke], width, color)
        if ch == "?":
            cv.circle(x + 2 * scale, top + 5.9 * scale, width * 0.6, color)
        x += adv


# ---------------------------------------------------------------- scene parts

def room(cv):
    wall, stripe = (250, 234, 204), (243, 222, 186)
    cv.rect(0, 0, SIZE, 690, wall)
    for x in range(20, SIZE, 72):
        cv.rect(x, 0, x + 26, 690, stripe)
    # framed picture of a paw print
    cv.shape(rounded_rect(70, 70, 250, 230, 10), (150, 100, 60), INK, 6)
    cv.shape(rounded_rect(90, 90, 230, 210, 6), (205, 230, 240), INK, 4)
    paw = (120, 90, 70)
    cv.ellipse(160, 168, 30, 24, paw)
    for px, py in ((126, 130), (148, 114), (174, 114), (196, 130)):
        cv.ellipse(px, py, 11, 13, paw)
    # baseboard and floor
    cv.rect(0, 668, SIZE, 692, (214, 186, 146))
    cv.rect(0, 666, SIZE, 670, INK)
    cv.rect(0, 690, SIZE, SIZE, (203, 146, 92))
    for i, y in enumerate(range(690, SIZE, 66)):
        cv.rect(0, y, SIZE, y + 4, (168, 112, 66))
        off = 0 if i % 2 == 0 else 120
        for x in range(off, SIZE, 240):
            cv.rect(x, y, x + 4, y + 66, (168, 112, 66))
    # rug and the dog's shadow
    cv.shape(ellipse_pts(450, 905, 360, 86), (182, 74, 74), INK, 5)
    cv.stroke(ellipse_pts(450, 905, 320, 66), 6, (226, 168, 92), closed=True)
    cv.ellipse(430, 928, 250, 42, (146, 56, 58))


TEAL, TEAL_DARK, TEAL_LIGHT = (66, 142, 152), (44, 104, 114), (92, 170, 178)


def sofa(cv):
    cv.shape(rounded_rect(96, 290, 928, 560, 46), TEAL, INK, 7)
    # tufted buttons on the back
    for bx in (260, 420, 600, 760):
        cv.circle(bx, 410, 8, TEAL_DARK)
    cv.shape(rounded_rect(110, 600, 914, 748, 20), TEAL_DARK, INK, 7)
    for lx in (150, 860):
        cv.shape([(lx, 744), (lx + 26, 744), (lx + 20, 776), (lx + 6, 776)], (110, 70, 40), INK, 5)
    # seat cushions; the right one has burst
    cv.shape(rounded_rect(172, 500, 516, 652, 26), TEAL_LIGHT, INK, 7)
    cv.shape(rounded_rect(510, 500, 852, 652, 26), TEAL_LIGHT, INK, 7)
    hole = []
    for i in range(18):
        a = 2 * math.pi * i / 18
        r = 1.0 if i % 2 == 0 else 0.55
        hole.append((690 + 120 * r * math.cos(a), 560 + 56 * r * math.sin(a)))
    cv.shape(hole, (34, 62, 68), INK, 5)
    # arms
    cv.shape(rounded_rect(56, 420, 196, 748, 50), TEAL, INK, 7)
    cv.shape(rounded_rect(828, 420, 968, 748, 50), TEAL, INK, 7)
    # loose threads at the tear
    for a, b, c, d in (((604, 548), (590, 520), (575, 528), (566, 504)),
                       ((780, 552), (800, 520), (812, 534), (826, 508))):
        cv.stroke(bezier(a, b, c, d, 10), 4, (230, 230, 236))


def puff(cv, rng, cx, cy, r, shade=True):
    """One fluff cloud: a few overlapping circles with a soft outline."""
    blobs = [(cx, cy, r)]
    for _ in range(4 + int(r // 12)):
        a = rng.random() * 2 * math.pi
        d = r * (0.35 + 0.5 * rng.random())
        blobs.append((cx + d * math.cos(a), cy + d * 0.8 * math.sin(a), r * (0.45 + 0.35 * rng.random())))
    for x, y, rr in blobs:
        cv.circle(x, y, rr + 3, (150, 158, 182))
    for x, y, rr in blobs:
        cv.circle(x, y, rr, (226, 230, 242) if shade else (252, 252, 255))
    if shade:
        for x, y, rr in blobs:
            cv.circle(x - rr * 0.15, y - rr * 0.2, rr * 0.8, (253, 253, 255))


def eruption(cv, rng):
    # a column of fluff blasting out of the torn cushion
    for i in range(34):
        t = i / 33
        a = math.radians(-90 + (rng.random() - 0.5) * 120 * (0.4 + t))
        d = 30 + 260 * t * (0.6 + 0.4 * rng.random())
        x = 690 + d * math.cos(a) * 1.25
        y = 540 + d * math.sin(a)
        puff(cv, rng, x, y, 46 - 22 * t)
    for x, y, r in ((640, 520, 52), (740, 518, 50), (690, 500, 58)):
        puff(cv, rng, x, y, r)


def floor_fluff(cv, rng, front):
    spots = ([(560, 700, 34), (640, 690, 40), (880, 700, 30), (250, 690, 28), (110, 700, 26)]
             if not front else
             [(230, 960, 40), (600, 975, 34), (95, 870, 30), (965, 960, 30), (520, 1000, 26),
              (330, 1000, 22), (700, 905, 26), (40, 990, 24), (940, 830, 24)])
    for x, y, r in spots:
        puff(cv, rng, x, y, r)


def airborne_fluff(cv, rng):
    spots = [(560, 300), (885, 300), (960, 470), (590, 400), (40, 380), (210, 300), (300, 250),
             (965, 600), (25, 560), (520, 250), (870, 400), (340, 140)]
    for x, y in spots:
        puff(cv, rng, x, y, 12 + 10 * rng.random())


def floor_cushion(cv, rng):
    body = rounded_rect(700, 760, 985, 905, 46)
    ang = math.radians(-8)
    cx, cy = 840, 845
    rot = [(cx + (x - cx) * math.cos(ang) - (y - cy) * math.sin(ang),
            cy + (x - cx) * math.sin(ang) + (y - cy) * math.cos(ang)) for x, y in body]
    cv.shape(rot, TEAL_LIGHT, INK, 7)
    rip = [(714, 846), (740, 820), (764, 850), (790, 818), (812, 848), (828, 826), (836, 860),
           (804, 884), (776, 862), (748, 892), (722, 870)]
    cv.shape(rip, (34, 62, 68), INK, 5)
    for x, y, r in ((730, 860, 34), (690, 880, 30), (660, 905, 26)):
        puff(cv, rng, x, y, r)


GOLD, GOLD_DARK, GOLD_LIGHT, CREAM = (228, 164, 78), (188, 116, 46), (240, 192, 120), (250, 222, 168)


def dog(cv, rng):
    dx = 430
    # tail sweeping across the rug, mid-wag
    tail = bezier((dx - 110, 860), (dx - 200, 900), (dx - 280, 900), (dx - 330, 830), 20)
    cv.stroke(tail, 62, INK)
    cv.stroke(tail, 50, GOLD)
    for i in range(4, 20, 3):
        x, y = tail[i]
        cv.stroke([(x, y + 20), (x - 6, y + 40)], 10, GOLD_DARK)
    for k in range(3):
        cv.stroke(bezier((dx - 360 - 12 * k, 760 + 20 * k), (dx - 380 - 12 * k, 780 + 20 * k),
                         (dx - 385 - 12 * k, 800 + 20 * k), (dx - 380 - 12 * k, 820 + 20 * k), 8),
                  5, INK)
    # haunches, back paws, body
    oval(cv, dx - 125, 820, 110, 118, GOLD)
    oval(cv, dx + 125, 820, 110, 118, GOLD)
    oval(cv, dx - 180, 925, 62, 30, GOLD_LIGHT)
    oval(cv, dx + 180, 925, 62, 30, GOLD_LIGHT)
    oval(cv, dx, 700, 142, 205, GOLD)
    # puffed-out chest of pride
    bib = [(dx - 92, 600)]
    for i in range(9):
        x = dx - 92 + 184 * i / 8
        bib.append((x, 780 + (24 if i % 2 else 0)))
    bib.append((dx + 92, 600))
    cv.polygon(bib + [(dx, 540)], CREAM)
    for k in range(5):
        y = 620 + 32 * k
        cv.stroke([(dx - 30, y), (dx - 18, y + 14), (dx - 6, y)], 4, (220, 180, 120))
        cv.stroke([(dx + 10, y + 10), (dx + 22, y + 24), (dx + 34, y + 10)], 4, (220, 180, 120))
    # front legs and paws
    cv.shape(rounded_rect(dx - 82, 690, dx - 22, 925, 26), GOLD, INK, 6)
    cv.shape(rounded_rect(dx + 22, 690, dx + 82, 925, 26), GOLD, INK, 6)
    for px in (dx - 54, dx + 54):
        oval(cv, px, 922, 48, 28, GOLD_LIGHT)
        for t in (-14, 0, 14):
            cv.stroke([(px + t, 906), (px + t, 918)], 4, INK)
    # collar with a bone tag
    collar = bezier((dx - 118, 528), (dx - 60, 566), (dx + 60, 566), (dx + 118, 528), 20)
    cv.stroke(collar, 32, INK)
    cv.stroke(collar, 22, (210, 52, 52))
    cv.circle(dx, 584, 24, INK)
    cv.circle(dx, 584, 19, (250, 206, 70))
    heart = (210, 52, 52)
    cv.circle(dx - 5, 581, 6, heart)
    cv.circle(dx + 5, 581, 6, heart)
    cv.polygon([(dx - 11, 583), (dx + 11, 583), (dx, 595)], heart)
    # ears behind the head
    oval(cv, dx - 118, 455, 52, 108, GOLD_DARK, math.radians(16))
    oval(cv, dx + 118, 455, 52, 108, GOLD_DARK, math.radians(-16))
    # head, cheek fur, muzzle
    oval(cv, dx, 418, 132, 120, GOLD)
    cv.polygon([(dx - 128, 440), (dx - 142, 480), (dx - 112, 470), (dx - 120, 500), (dx - 90, 480)], GOLD)
    cv.polygon([(dx + 128, 440), (dx + 142, 480), (dx + 112, 470), (dx + 120, 500), (dx + 90, 480)], GOLD)
    oval(cv, dx, 478, 76, 54, CREAM, width=5)
    # smug closed eyes and raised eyebrows
    for ex in (dx - 52, dx + 52):
        eye = [(ex - 26 + 52 * i / 12, 398 + 12 * math.sin(math.pi * i / 12)) for i in range(13)]
        cv.stroke(eye, 9, INK)
    cv.stroke(bezier((dx - 84, 362), (dx - 72, 346), (dx - 50, 342), (dx - 30, 350), 10), 8, GOLD_DARK)
    cv.stroke(bezier((dx + 30, 350), (dx + 50, 342), (dx + 72, 346), (dx + 84, 362), 10), 8, GOLD_DARK)
    # rosy cheeks
    cv.ellipse(dx - 86, 448, 22, 12, (240, 140, 120))
    cv.ellipse(dx + 86, 448, 22, 12, (240, 140, 120))
    # nose and a satisfied smirk
    cv.shape(ellipse_pts(dx, 452, 28, 19), (44, 30, 30), INK, 3)
    cv.ellipse(dx - 9, 446, 8, 5, (150, 140, 150))
    cv.line((dx, 470), (dx, 492), 6, INK)
    cv.stroke(bezier((dx, 492), (dx - 12, 504), (dx - 28, 502), (dx - 36, 494), 10), 6, INK)
    cv.stroke(bezier((dx, 492), (dx + 16, 500), (dx + 34, 494), (dx + 44, 480), 10), 6, INK)
    # the evidence: stuffing on the nose, in the mouth and on the head
    puff(cv, rng, dx + 22, 440, 11, shade=False)
    puff(cv, rng, dx + 48, 486, 10, shade=False)
    puff(cv, rng, dx + 50, 312, 24)
    puff(cv, rng, dx - 70, 760, 16)
    # halo of total innocence
    halo = ellipse_pts(dx - 6, 266, 84, 20, math.radians(-6))
    cv.stroke(halo, 20, INK, closed=True)
    cv.stroke(halo, 11, (255, 214, 64), closed=True)


def sparkle(cv, x, y, r, color=(255, 214, 64)):
    pts = []
    for i in range(8):
        a = math.pi * i / 4
        rr = r if i % 2 == 0 else r * 0.3
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    cv.shape(pts, color, INK, 3)


def speech_bubble(cv):
    cv.shape(ellipse_pts(772, 150, 214, 104), (255, 255, 255), INK, 7)
    # tail: white wedge over the outline, then its two inked sides
    cv.polygon([(612, 206), (700, 234), (548, 304)], (255, 255, 255))
    cv.line((615, 221), (548, 304), 7, INK)
    cv.line((690, 246), (548, 304), 7, INK)
    text(cv, "WHAT", 772, 72, 13, 15, INK)
    text(cv, "FLUFF?", 772, 160, 11, 13, (210, 52, 52))


def burst_lines(cv):
    for deg in (-160, -140, -40, -20, -5, -175):
        a = math.radians(deg)
        p0 = (690 + 230 * math.cos(a), 560 + 170 * math.sin(a))
        p1 = (690 + 280 * math.cos(a), 560 + 210 * math.sin(a))
        cv.line(p0, p1, 6, INK)


def draw():
    rng = random.Random(20261218)
    cv = Canvas((250, 234, 204))
    room(cv)
    sofa(cv)
    eruption(cv, rng)
    floor_fluff(cv, rng, front=False)
    burst_lines(cv)
    dog(cv, rng)
    floor_cushion(cv, rng)
    floor_fluff(cv, rng, front=True)
    airborne_fluff(cv, rng)
    speech_bubble(cv)
    for x, y, r in ((300, 240, 16), (548, 236, 14), (320, 330, 10)):
        sparkle(cv, x, y, r)
    return cv.to_png()


def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    data = draw()
    with open(out, "wb") as f:
        f.write(data)
    print(f"wrote {out} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
