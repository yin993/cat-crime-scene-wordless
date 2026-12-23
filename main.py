#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy: draw entry.png.

A program that draws one wordless illustration: a proud house cat beside an overturned flowerpot, acting innocent. Drawn with a tiny stdlib rasterizer — filled ellipses,
polygons and thick strokes on a supersampled canvas, box-downscaled,
packed as PNG with zlib. No assets, no lettering, no randomness:
two runs are byte-identical.
"""

import math
import os
import struct
import tempfile
import zlib

SIZE = 1024
SS = 2
W = SIZE * SS


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * W))

    def _set(self, x, y, color):
        if 0 <= x < W and 0 <= y < W:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * SS), int(y1 * SS)):
            for x in range(int(x0 * SS), int(x1 * SS)):
                self._set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            for x in range(int((cx - rx) * SS), int((cx + rx) * SS) + 1):
                dx = (x / SS - cx) / rx
                dy = (y / SS - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self._set(x, y, color)

    def polygon(self, points, color):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            fy = y / SS
            nodes = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if (y0 <= fy < y1) or (y1 <= fy < y0):
                    nodes.append(x0 + (fy - y0) / (y1 - y0) * (x1 - x0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                    self._set(x, y, color)

    def stroke(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         width / 2, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = 90
        prev = None
        for s in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * s / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.stroke(prev[0], prev[1], p[0], p[1], width, color)
            prev = p

    def downscale(self):
        out = bytearray(SIZE * SIZE * 3)
        for y in range(SIZE):
            for x in range(SIZE):
                for ch in range(3):
                    total = 0
                    for dy in range(SS):
                        for dx in range(SS):
                            total += self.px[((y * SS + dy) * W + x * SS + dx) * 3 + ch]
                    out[(y * SIZE + x) * 3 + ch] = total // (SS * SS)
        return bytes(out)


def png_bytes(rgb):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + rgb[y * SIZE * 3:(y + 1) * SIZE * 3]
                   for y in range(SIZE))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def save(canvas):
    data = png_bytes(canvas.downscale())
    if len(data) > 1_048_576:
        raise ValueError(f"PNG is {len(data)} bytes, gate is at most 1 MiB")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, os.path.join(out_dir, "entry.png"))
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


# Palette: sunny windowsill, orange tabby, one murdered houseplant.
WALL = (240, 232, 210)
FLOOR = (178, 138, 96)
FLOOR_DARK = (150, 112, 74)
FUR = (232, 148, 64)
FUR_DARK = (196, 108, 40)
FUR_LIGHT = (252, 226, 196)
CREAM = (252, 248, 240)
INK = (46, 40, 36)
PINK = (240, 166, 170)
POT = (186, 92, 58)
POT_DARK = (148, 68, 42)
SOIL = (84, 58, 38)
SOIL_LIGHT = (116, 84, 54)
LEAF = (72, 148, 82)
LEAF_DARK = (50, 112, 62)
GOLD = (246, 200, 84)


def draw():
    c = Canvas(WALL)
    # Window behind, curtains, sun: a peaceful morning, allegedly.
    c.rect(0, 0, 1024, 720, WALL)
    c.rect(300, 60, 820, 520, (188, 220, 236))
    c.ellipse(700, 160, 56, 56, (252, 224, 130))
    c.ellipse(430, 180, 90, 34, CREAM)
    c.ellipse(520, 160, 70, 28, CREAM)
    c.stroke(560, 60, 560, 520, 16, CREAM)
    c.stroke(300, 290, 820, 290, 16, CREAM)
    c.polygon([(250, 40), (340, 40), (320, 560), (270, 560)], (206, 96, 96))
    c.polygon([(780, 40), (870, 40), (850, 560), (800, 560)], (206, 96, 96))
    c.rect(0, 720, 1024, 1024, FLOOR)
    c.rect(0, 720, 1024, 748, FLOOR_DARK)
    for x in range(80, 1024, 200):
        c.stroke(x, 770, x - 50, 1024, 5, FLOOR_DARK)
    # Rug under the crime scene.
    c.ellipse(560, 920, 430, 86, (150, 84, 96))
    c.ellipse(560, 920, 360, 64, (172, 104, 116))

    # Spilled soil fan, scattered leaves: the evidence.
    c.ellipse(700, 900, 260, 58, SOIL)
    c.ellipse(640, 880, 160, 38, SOIL_LIGHT)
    for x, y, r in ((470, 930, 18), (920, 870, 15), (850, 950, 20), (560, 960, 13)):
        c.ellipse(x, y, r, r * 0.55, SOIL)
    for x, y, a in ((520, 880, -30), (760, 940, 20), (900, 920, -15), (640, 950, 35)):
        rad = math.radians(a)
        c.ellipse(x, y, 42, 16, LEAF)
        c.stroke(x - 38 * math.cos(rad), y - 38 * math.sin(rad),
                 x + 38 * math.cos(rad), y + 38 * math.sin(rad), 5, LEAF_DARK)
    # One soil paw print leading away from the pot.
    c.ellipse(500, 910, 24, 18, FLOOR)
    for dx, dy in ((-32, -24), (-11, -34), (11, -34), (32, -24)):
        c.ellipse(500 + dx, 910 + dy, 9, 12, FLOOR)

    # The flowerpot on its side, rim toward viewer, plant flopped out.
    c.polygon([(660, 770), (860, 720), (900, 880), (700, 930)], POT)
    c.polygon([(660, 770), (860, 720), (872, 776), (672, 826)], POT_DARK)
    c.ellipse(882, 800, 34, 84, CREAM)
    c.ellipse(882, 800, 24, 66, SOIL)
    c.stroke(880, 780, 970, 700, 14, LEAF_DARK)  # bent stem escaping
    c.stroke(880, 820, 980, 800, 12, LEAF_DARK)
    for x, y in ((972, 692), (940, 660), (986, 798), (956, 838)):
        c.ellipse(x, y, 46, 20, LEAF)
    c.ellipse(716, 716, 16, 10, POT_DARK)  # a chipped shard
    c.polygon([(600, 850), (648, 838), (640, 872)], POT)

    # The suspect, sitting proudly, one paw still dusty.
    c.arc(300, 900, 180, 70, 0, 180, 50, FUR)
    for a in (30, 65, 100, 135, 160):
        rad = math.radians(a)
        x = 300 + 180 * math.cos(rad)
        y = 900 + 70 * math.sin(rad)
        c.stroke(x, y - 17, x, y + 17, 12, FUR_DARK)
    c.ellipse(320, 710, 168, 208, FUR)
    c.ellipse(320, 764, 98, 144, FUR_LIGHT)
    for i in range(3):
        c.stroke(190, 620 + i * 42, 244, 636 + i * 42, 14, FUR_DARK)
        c.stroke(450, 620 + i * 42, 396, 636 + i * 42, 14, FUR_DARK)
    c.stroke(284, 748, 284, 896, 52, FUR)
    c.stroke(358, 748, 358, 896, 52, FUR)
    c.ellipse(284, 906, 38, 23, FUR_LIGHT)
    c.ellipse(358, 906, 38, 23, SOIL_LIGHT)  # the dusty paw
    for x in (270, 284, 298, 344, 358, 372):
        c.stroke(x, 896, x, 916, 5, FUR_DARK)

    # Head: ears up, huge eyes looking anywhere but at the pot.
    c.polygon([(190, 428), (208, 276), (300, 376)], FUR)
    c.polygon([(450, 428), (432, 276), (340, 376)], FUR)
    c.polygon([(216, 398), (228, 316), (276, 370)], PINK)
    c.polygon([(424, 398), (412, 316), (364, 370)], PINK)
    c.ellipse(320, 478, 160, 142, FUR)
    for dx in (-44, 0, 44):
        c.stroke(320 + dx, 348, 320 + dx, 394, 12, FUR_DARK)
    c.ellipse(320, 542, 80, 55, FUR_LIGHT)
    c.ellipse(256, 470, 38, 46, CREAM)
    c.ellipse(384, 470, 38, 46, CREAM)
    c.ellipse(242, 462, 20, 29, (92, 150, 90))  # pupils slid sideways
    c.ellipse(370, 462, 20, 29, (92, 150, 90))
    c.ellipse(242, 462, 9, 19, INK)
    c.ellipse(370, 462, 9, 19, INK)
    c.ellipse(250, 446, 7, 9, CREAM)
    c.ellipse(378, 446, 7, 9, CREAM)
    c.arc(256, 412, 42, 24, 200, 340, 9, FUR_DARK)
    c.arc(384, 412, 42, 24, 200, 340, 9, FUR_DARK)
    c.polygon([(307, 522), (333, 522), (320, 539)], PINK)
    c.arc(320, 542, 28, 20, 20, 160, 7, INK)
    for side in (-1, 1):
        for dy in (-13, 2, 17):
            c.stroke(320 + side * 54, 534 + dy, 320 + side * 160, 518 + dy * 2, 5, CREAM)
    c.ellipse(206, 530, 26, 15, (246, 192, 180))
    c.ellipse(434, 530, 26, 15, (246, 192, 180))
    # A leaf stuck on the head. He has not noticed.
    c.ellipse(392, 330, 44, 18, LEAF)
    c.stroke(354, 330, 430, 330, 5, LEAF_DARK)
    c.arc(320, 262, 100, 28, 0, 360, 14, GOLD)  # halo, obviously
    return c


def main():
    save(draw())


if __name__ == "__main__":
    main()
