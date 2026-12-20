"""Native Cairo drawing primitives in portrait pixels."""

import math
from functools import lru_cache

try:
    import cairo
except ImportError:
    import cairocffi as cairo

INK = "08101D"
WHITE = "F6F9FF"
SUB = "A3B4CF"
CARD = "131F33"
TRACK = "2B3951"


@lru_cache(256)
def rgb(c):
    return tuple(n / 255 for n in bytes.fromhex(c))


def shade(a, b, x):
    return "".join(f"{round(255*(i*(1-x)+j*x)):02X}" for i, j in zip(rgb(a), rgb(b)))


def gradient(x, y, u, v, *colors):
    g = cairo.LinearGradient(x, y, u, v)
    for i, c in enumerate(colors):
        g.add_color_stop_rgb(i / (len(colors) - 1), *rgb(c))
    return g


class Pen:
    def __init__(self, ctx):
        self.c = ctx
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)

    def paint(self, c, a=1):
        if isinstance(c, str):
            self.c.set_source_rgba(*rgb(c), a)
        else:
            self.c.set_source(c)

    def rect(self, x, y, w, h, col, r=0, a=1, stroke=0):
        if w <= 0 or h <= 0:
            return
        ctx = self.c
        ctx.new_path()
        r = min(w / 2, h / 2, r)
        if r:
            for i, (u, v) in enumerate(
                ((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))
            ):
                ctx.arc(u, v, r, (i - 1) * math.pi / 2, i * math.pi / 2)
            ctx.close_path()
        else:
            ctx.rectangle(x, y, w, h)
        self.finish(col, a, stroke)

    def finish(self, col, a, stroke):
        self.paint(col, a)
        if stroke:
            self.c.set_line_width(stroke)
            self.c.stroke()
        else:
            self.c.fill()

    def dot(self, x, y, r, col, a=1, stroke=0):
        self.c.new_path()
        self.c.arc(x, y, r, 0, math.tau)
        self.finish(col, a, stroke)

    def glow(self, x, y, r, col, a=0.45):
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        for t, v in [(0, a), (0.5, a * 0.38), (1, 0)]:
            g.add_color_stop_rgba(t, *rgb(col), v)
        self.dot(x, y, r, g)

    def path(self, pts, col, stroke=0, a=1):
        c = self.c
        c.new_path()
        c.move_to(*pts[0])
        for xy in pts[1:]:
            c.line_to(*xy)
        if not stroke:
            c.close_path()
        self.finish(col, a, stroke)

    def line(self, x, y, u, v, col, width=2, a=1):
        self.path([(x, y), (u, v)], col, width, a)

    def text(self, value, x, y, size, col=WHITE, bold=False, align="left", limit=None, mono=False):
        ctx = self.c
        ctx.new_path()
        ctx.select_font_face("DejaVu Sans Mono" if mono else "DejaVu Sans", 0, int(bold))
        ctx.set_font_size(size)
        s = str(value)
        dx, dy, w, h, *_ = ctx.text_extents(s)
        if limit and w > limit:
            ctx.set_font_size(size * limit / w)
            dx, dy, w, h, *_ = ctx.text_extents(s)
        self.paint(col)
        ctx.move_to(x - dx - w * {"left": 0, "center": 0.5, "right": 1}[align], y - dy - h / 2)
        ctx.show_text(s)
        ctx.new_path()

    def center(self, s, x, y, size, col=WHITE, bold=False, limit=None):
        self.text(s, x, y, size, col, bold, "center", limit)

    def bar(self, x, y, w, h, f, col):
        self.rect(x, y, w, h, TRACK, h / 2)
        self.rect(x, y, w * min(1, max(0, f)), h, col, h / 2)

    def background(self, accent):
        self.c.set_source_surface(background_image(accent), 0, 0)
        self.c.paint()

    def header(self, stage, label, metric):
        color = stage["accent"]
        self.background(color)
        self.text("TEKGROAML", 42, 60, 25, WHITE, True)
        self.dot(517, 60, 6, color)
        self.text("SIMULATION", 678, 60, 19, color, True, "right")
        self.line(42, 103, 678, 103, WHITE, 1, 0.18)
        self.text(label, 42, 172, 51, WHITE, True, limit=628)
        self.text(metric, 44, 232, 24, SUB)

    def pair(self, y, items, accent):
        for i, (key, val, detail) in enumerate(items):
            x = 40 + i * 328
            self.rect(x, y, 312, 158, CARD, 23)
            self.text(key, x + 24, y + 39, 21, SUB, True, limit=266)
            self.text(val, x + 24, y + 99, 43, WHITE, True, limit=185)
            self.text(detail, x + 286, y + 105, 20, accent, True, "right", limit=77)

    def chart(self, x, y, w, h, series, col, lo=0, hi=100):
        pts = [
            (x + w * i / (len(series) - 1), y + h * (1 - max(0, min(1, (v - lo) / (hi - lo)))))
            for i, v in enumerate(series)
        ]
        c = self.c
        c.save()
        c.new_path()
        c.move_to(x, y + h)
        for point in pts:
            c.line_to(*point)
        c.line_to(x + w, y + h)
        c.close_path()
        g = cairo.LinearGradient(x, y, x, y + h)
        g.add_color_stop_rgba(0, *rgb(col), 0.40)
        g.add_color_stop_rgba(1, *rgb(col), 0)
        c.set_source(g)
        c.fill()
        c.restore()
        self.path(pts, col, 4)
        self.dot(*pts[-1], 7, col)
        self.dot(*pts[-1], 3, WHITE)


@lru_cache(maxsize=5)
def background_image(accent):
    img = cairo.ImageSurface(cairo.FORMAT_RGB24, 720, 1280)
    p = Pen(cairo.Context(img))
    p.rect(0, 0, 720, 1280, INK)
    p.glow(510, 255, 550, accent, 0.14)
    return img
