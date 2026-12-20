"""Offline gallery. The three illustrated prints are painted once at startup."""

from math import sin, cos
from random import Random
from .art import Pen, cairo, WHITE, gradient, shade

PRINTS = [
    ("Alpine dusk", "01   /   MOUNTAINS"),
    ("Amber tide", "02   /   COAST"),
    ("Polar lights", "03   /   NIGHT SKY"),
]


def icon(p, x, y, col, t):
    p.rect(x - 131, y - 99, 262, 198, col, 22, stroke=9)
    p.dot(x + 56, y - 36, 28, "FFD284")
    p.path(
        [(x - 108, y + 67), (x - 24, y - 31), (x + 34, y + 30), (x + 58, y + 7), (x + 109, y + 67)],
        col,
    )


def landscape(i):
    rng = Random(99 + i)
    img = cairo.ImageSurface(cairo.FORMAT_RGB24, 720, 1280)
    p = Pen(cairo.Context(img))
    sky, sun, sea, deep, far = [
        (["232159", "A05599", "FE8664", "FFCA99"], "FFF0BE", "B8708F", "180F33", "A9537F"),
        (["085679", "46ADD0", "FEBD71", "FF8D44"], "FFF9CC", "187D92", "08283C", "89647B"),
        (["080E29", "183D6C", "367D97", "82EDC9"], "D3FFF5", "136382", "06172E", "357A97"),
    ][i]
    p.rect(0, 0, 720, 1280, gradient(0, 0, 0, 790, *sky))
    if i != 1:
        for _ in range(190):
            p.dot(
                rng.randrange(720),
                rng.randrange(460),
                rng.uniform(0.6, 2.6),
                WHITE,
                rng.uniform(0.25, 0.86),
            )
    if i == 2:
        for x in range(0, 724, 3):
            y = 381 + 74 * sin(x / 122) + 43 * sin(x / 65)
            g = cairo.LinearGradient(x, y - 296, x, y)
            g.add_color_stop_rgba(0, 0.2, 0.64, 0.98, 0)
            g.add_color_stop_rgba(0.9, 0.17, 1, 0.67, 0.44 + 0.24 * cos(x / 47))
            g.add_color_stop_rgba(1, 0.26, 0.83, 1, 0)
            p.rect(x, y - 296, 3, 296, g)
    sx, sy, r = [(476, 480, 104), (307, 575, 128), (495, 304, 66)][i]
    p.glow(sx, sy, 2.7 * r, sun, 0.5)
    p.dot(sx, sy, r, sun)
    if i != 2:
        for x, y in ((127, 425), (194, 373), (240, 454), (586, 311)):
            p.path([(x - 16, y - 6), (x, y + 1), (x + 16, y - 9)], deep, 3)
    lake = 768
    for layer in range(3):
        pts = []
        for x in range(-32, 790, 32):
            peak = abs(sin(x / 145 + layer * 0.85 + i))
            height = (198 - layer * 50) * (1 if i != 1 else 0.65)
            y = lake + 12 - height * peak - rng.uniform(0, 59) + layer * 14
            if i == 1:
                y += 115 - abs(x - 360) * 0.45
            pts.append((x, min(y, lake)))
        p.path([(-32, lake)] + pts + [(788, lake)], shade(far, deep, 0.36 * layer))
        if i != 1 and layer == 0:
            for a, b, c in zip(pts, pts[1:], pts[2:]):
                if b[1] < min(a[1], c[1]):
                    p.path([a, b, c, (b[0] + 8, b[1] + 19), (b[0] - 5, b[1] + 14)], sun, a=0.72)
    p.rect(0, lake, 720, 1280 - lake, gradient(0, lake, 0, 1210, sea, deep))
    for _ in range(700):
        y = rng.uniform(lake + 2, 1250)
        x = rng.uniform(0, 720)
        bright = abs(x - sx) < rng.uniform(10, 60 + 0.14 * (y - lake))
        p.line(
            x,
            y,
            x + rng.uniform(4, 55),
            y,
            sun if bright else WHITE,
            rng.uniform(0.5, 3),
            rng.uniform(0.12, 0.74) if bright else rng.uniform(0.03, 0.2),
        )
    if i == 1:
        p.path([(407, 872), (450, 794), (450, 872)], WHITE)
        p.path([(459, 822), (487, 872), (459, 872)], "FFAB55")
        p.path([(394, 881), (502, 881), (481, 895), (414, 895)], deep)
    else:
        for side in (0, 1):
            for _ in range(42):
                x = rng.uniform(0, 172)
                h = (182 - x) * rng.uniform(0.5, 1.9)
                y = 887 + x * 0.7 + rng.uniform(-22, 24)
                if side:
                    x = 720 - x
                p.rect(x - 3, y - 1, 6, 1280 - y, deep)
                for j in range(4):
                    half = h * (0.09 + j * 0.018)
                    bottom = y - h * (0.55 - 0.19 * j)
                    p.path([(x - half, bottom), (x, bottom - h * 0.45), (x + half, bottom)], deep)
    return img


class Gallery:
    def __init__(self, pictures):
        self.custom = bool(pictures)
        self.images = (
            [cairo.ImageSurface.create_from_png(path) for path in pictures]
            if pictures
            else [landscape(i) for i in range(3)]
        )

    def draw(self, p, t, stage, duration=10):
        n = len(self.images)
        slot = (duration or 10) / n
        index = int(t / slot) % n
        part = (t % slot) / slot

        def paint(idx, progress, alpha):
            img = self.images[idx]
            w, h = img.get_width(), img.get_height()
            scale = max(720 / w, 1280 / h) * (1 + 0.065 * progress)
            c = p.c
            c.save()
            c.translate((720 - w * scale) / 2, (1280 - h * scale) / 2)
            c.scale(scale, scale)
            c.set_source_surface(img, 0, 0)
            c.paint_with_alpha(alpha)
            c.restore()

        paint(index, part, 1)
        if n > 1 and part > 0.84 and (index < n - 1 or duration is None):
            paint((index + 1) % n, 0, (part - 0.84) / 0.16)
        g = cairo.LinearGradient(0, 800, 0, 1280)
        g.add_color_stop_rgba(0, 0.02, 0.03, 0.08, 0)
        g.add_color_stop_rgba(1, 0.02, 0.03, 0.08, 0.93)
        p.rect(0, 800, 720, 480, g)
        if self.custom:
            p.rect(0, 0, 720, 115, "060812", a=0.5)
        p.text("TEKGROAML", 44, 60, 24, WHITE, True)
        p.text("ART FRAME", 676, 60, 20, WHITE, True, "right")
        title, caption = (
            (f"Photo {index+1:02}", "PERSONAL GALLERY") if self.custom else PRINTS[index]
        )
        p.text(caption, 48, 1026, 22, "FFDAAE", True)
        p.text(title, 44, 1117, 69, WHITE, True, limit=632)
        return dict(picture=index + 1, total=n)
