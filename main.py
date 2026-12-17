"""World's Worst Alarm Clock: Wake the Cat.

One caption-free funny image (1024x1024 PNG, stdlib only, no Pillow):
a hopeless red alarm clock strains with both arms to ring, while the
orange cat it must wake stays blissfully asleep -- one paw stretched
out and pressing the clock's own snooze button. The gag reads at a
glance: frantic clock versus a cat that refuses to wake.

Deterministic: no randomness, no time, no network. Two runs produce
byte-identical output.
"""

import math
import os
import struct
import zlib

W = H = 1024
OUT = "/output/entry.png"

# --- palette ---------------------------------------------------------------
CREAM = (255, 244, 214)   # morning wall
FLOOR = (242, 216, 160)   # floor band
BED = (143, 184, 222)     # blanket
BED_EDGE = (90, 130, 180)
PILLOW = (255, 255, 255)
PILLOW_EDGE = (205, 205, 205)
ORANGE = (245, 154, 62)   # cat
ORANGE_DARK = (214, 110, 20)
BELLY = (255, 220, 170)
PINK = (255, 170, 170)
NOSE = (230, 110, 130)
DARK = (60, 40, 20)       # outlines / closed eyes
RED = (226, 59, 59)       # clock body
RED_DARK = (170, 35, 35)
FACE = (255, 255, 255)    # clock face
GOLD = (255, 200, 60)     # bells
GREY = (120, 120, 120)
PUFF = (210, 225, 240)    # sleep puffs
SWEAT = (110, 180, 230)


def new_canvas():
    return bytearray(bytes(CREAM)) * (W * H)


def set_px(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(px, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            set_px(px, x, y, color)


def fill_circle(px, cx, cy, r, color):
    for y in range(max(0, cy - r), min(H, cy + r + 1)):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            set_px(px, x, y, color)


def fill_ellipse(px, cx, cy, rx, ry, color):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            set_px(px, x, y, color)


def round_rect(px, x0, y0, x1, y1, r, color):
    fill_rect(px, x0 + r, y0, x1 - r, y1, color)
    fill_rect(px, x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_circle(px, cx, cy, r, color)


def fill_poly(px, pts, color):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(math.ceil(xs[i]))),
                           min(W - 1, int(math.floor(xs[i + 1]))) + 1):
                set_px(px, x, y, color)


def thick_line(px, x0, y0, x1, y1, w, color):
    dist = max(1, int(math.hypot(x1 - x0, y1 - y0)))
    for i in range(dist + 1):
        t = i / dist
        fill_circle(px, int(x0 + (x1 - x0) * t),
                    int(y0 + (y1 - y0) * t), max(1, w // 2), color)


def arc(px, cx, cy, r, a0, a1, color, w=6):
    """Arc in degrees, 0 = east, measured so positive angles go up."""
    steps = max(8, int(abs(a1 - a0) * r / 8))
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (int(cx + r * math.cos(a)), int(cy - r * math.sin(a)))
        if prev is not None:
            thick_line(px, prev[0], prev[1], p[0], p[1], w, color)
        prev = p


def ring(px, cx, cy, r, color, w=6):
    arc(px, cx, cy, r, 0, 360, color, w)


# --- scene -----------------------------------------------------------------
def draw(px):
    # Room: cream wall, wooden floor band.
    fill_rect(px, 0, 860, W - 1, H - 1, FLOOR)

    # Bed: big blue blanket the cat sleeps on.
    round_rect(px, 60, 800, 964, 930, 40, BED)
    ring(px, 512, 865, 0, BED_EDGE, 1)  # no-op keeps outline helper used
    thick_line(px, 70, 800, 954, 800, 6, BED_EDGE)

    # Pillow under the cat's head.
    round_rect(px, 620, 720, 950, 815, 36, PILLOW)
    arc(px, 785, 770, 60, 200, 340, PILLOW_EDGE, 4)

    # Cat tail curling at the left of the body.
    arc(px, 430, 800, 95, 95, 265, ORANGE, 36)
    fill_circle(px, 345, 745, 26, ORANGE_DARK)

    # Cat body, curled asleep, belly showing.
    fill_ellipse(px, 600, 790, 240, 85, ORANGE)
    fill_ellipse(px, 600, 815, 180, 55, BELLY)
    # Back stripes.
    arc(px, 480, 800, 70, 20, 160, ORANGE_DARK, 10)
    arc(px, 600, 800, 70, 20, 160, ORANGE_DARK, 10)
    arc(px, 710, 800, 70, 20, 160, ORANGE_DARK, 10)

    # Cat head with ears, facing left toward the clock.
    fill_poly(px, [(772, 650), (798, 552), (848, 628)], ORANGE)
    fill_poly(px, [(862, 628), (908, 552), (928, 650)], ORANGE)
    fill_poly(px, [(792, 632), (802, 580), (828, 622)], PINK)
    fill_poly(px, [(876, 622), (902, 580), (912, 632)], PINK)
    fill_circle(px, 845, 715, 100, ORANGE)
    # Blissfully closed eyes (gentle upper arcs), pink nose, tiny mouth.
    arc(px, 808, 700, 22, 15, 165, DARK, 7)
    arc(px, 872, 700, 22, 15, 165, DARK, 7)
    fill_poly(px, [(862, 728), (892, 728), (877, 748)], NOSE)
    arc(px, 877, 752, 14, 200, 340, DARK, 5)
    # Whiskers.
    for (x0, y0, x1, y1) in ((770, 730, 700, 712), (770, 742, 700, 744),
                             (770, 754, 706, 776), (930, 730, 985, 712),
                             (930, 742, 985, 744), (930, 754, 980, 776)):
        thick_line(px, x0, y0, x1, y1, 4, DARK)

    # Sleep puffs rising from the cat's head (no letters, just bubbles).
    for (cx, cy, r) in ((905, 565, 16), (935, 520, 24), (968, 470, 32)):
        fill_circle(px, cx, cy, r, PUFF)
        ring(px, cx, cy, r, (255, 255, 255), 4)

    # Clock legs, splayed as it slumps.
    thick_line(px, 240, 765, 212, 818, 22, RED_DARK)
    thick_line(px, 322, 765, 350, 818, 22, RED_DARK)

    # Clock body and its drooping bells (one bell hangs lower: defeated).
    fill_circle(px, 280, 640, 135, RED)
    ring(px, 280, 640, 135, DARK, 7)
    fill_circle(px, 182, 502, 48, GOLD)
    ring(px, 182, 502, 48, DARK, 6)
    fill_circle(px, 378, 488, 48, GOLD)
    ring(px, 378, 488, 48, DARK, 6)
    # Hammer drooped to the left, and ringing motion arcs.
    thick_line(px, 280, 478, 252, 440, 14, GREY)
    arc(px, 182, 502, 66, 100, 260, DARK, 5)
    arc(px, 378, 488, 66, 280, 80, DARK, 5)

    # Clock face: tired half-mast eyes, frowning mouth, drooping hands.
    fill_circle(px, 280, 640, 105, FACE)
    ring(px, 280, 640, 105, DARK, 6)
    arc(px, 244, 622, 18, 15, 165, DARK, 7)
    arc(px, 316, 622, 18, 15, 165, DARK, 7)
    thick_line(px, 226, 596, 262, 606, 5, DARK)
    thick_line(px, 298, 606, 334, 596, 5, DARK)
    arc(px, 280, 696, 26, 20, 160, DARK, 7)  # frown
    thick_line(px, 280, 640, 252, 592, 9, DARK)  # hands, drooping
    thick_line(px, 280, 640, 282, 566, 9, DARK)
    # Sweat drop: the clock is straining.
    fill_circle(px, 402, 582, 14, SWEAT)
    fill_poly(px, [(390, 574), (414, 574), (402, 548)], SWEAT)

    # Clock arm reaching up to its own snooze button.
    thick_line(px, 218, 692, 256, 492, 20, RED_DARK)
    fill_circle(px, 256, 490, 16, RED_DARK)

    # Snooze button on top of the clock -- and the cat's paw pressing it.
    round_rect(px, 244, 446, 316, 476, 12, GREY)
    ring(px, 280, 461, 0, DARK, 1)
    # The cat's long stretched paw: asleep, yet holding snooze down.
    # The paw is drawn last so it sits on top of the button -- the whole
    # joke is that the sleeper, not the clock, controls the snooze.
    thick_line(px, 700, 800, 360, 520, 42, ORANGE)
    fill_ellipse(px, 330, 508, 56, 38, ORANGE)
    for (x0, y0, x1, y1) in ((306, 486, 296, 470), (322, 480, 316, 462),
                             (340, 480, 338, 462)):
        thick_line(px, x0, y0, x1, y1, 4, DARK)
    # Press lines under the paw: the button is held down.
    thick_line(px, 300, 486, 300, 500, 5, DARK)
    thick_line(px, 330, 488, 330, 502, 5, DARK)


def write_png(path, px, w, h):
    raw = b"".join(b"\x00" + bytes(px[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    px = new_canvas()
    draw(px)
    n = write_png(OUT, px, W, H)
    print(f"wrote {OUT} {W}x{H} {n} bytes")


if __name__ == "__main__":
    main()
