"""An illustrative fused-filament build with continuous printhead motion."""

from math import sin, cos, pi
from .art import WHITE, SUB, CARD, TRACK, gradient, shade


def model(t):
    phase = t % 120
    layer = 1 + int(phase * 2)
    return dict(
        layer=layer,
        total=240,
        progress=phase / 120,
        nozzle=round(211 + 1.6 * sin(t * 1.8), 1),
        bed=round(60 + 0.35 * cos(t * 0.8), 1),
        remaining=round(120 - phase),
        head=sin(t * 2 * pi),
    )


def nozzle(p, x, y, accent):
    p.rect(x - 49, y - 47, 98, 87, "303E57", 13)
    p.rect(x - 42, y - 39, 84, 71, accent, 10)
    p.dot(x, y - 4, 27, "101D30")
    for i in range(3):
        p.line(x - 16, y - 14 + i * 10, x + 16, y - 14 + i * 10, "89A7BE", 3)
    p.path([(x - 22, y + 40), (x + 22, y + 40), (x + 6, y + 61), (x - 6, y + 61)], "FDB76A")


def icon(p, x, y, col, t):
    p.line(x - 132, y - 72, x + 132, y - 72, WHITE, 9)
    nozzle(p, x + 55 * sin(t * 3), y - 64, col)
    for j in range(6):
        p.rect(x - 83, y + 15 + j * 12, 166, 8, col, 4)
    p.line(x - 118, y + 101, x + 118, y + 101, WHITE, 7)


def draw(p, t, stage):
    d = model(t)
    col = stage["accent"]
    p.header(stage, "3D printer", "FDM     /     SPIRAL VASE     /     PLA")
    p.rect(40, 283, 640, 515, "101D2E", 24)
    for x in range(90, 650, 45):
        p.line(x, 312, x, 757, TRACK, 1, 0.55)
    for y in range(316, 758, 45):
        p.line(65, y, 655, y, TRACK, 1, 0.55)
    for x in (95, 625):
        p.rect(x - 11, 318, 22, 409, "35435A", 6)
        p.rect(x - 6, 318, 5, 409, "69768B", 2)
    p.path([(130, 684), (590, 684), (666, 738), (54, 738)], "495C74")
    p.rect(54, 738, 612, 19, "273954", 5)
    p.line(77, 739, 643, 739, col, 4)
    height = 238 * d["progress"]

    def radius(h):
        return 98 + 34 * sin(h / 43 + 0.28) + 8 * sin(h / 17)

    for j in range(int(height / 4) + 1):
        h = j * 4
        r = radius(h)
        p.rect(
            360 - r,
            711 - h,
            2 * r,
            4.5,
            gradient(360 - r, 0, 360 + r, 0, "AA3919", "FF7038", "FFBD5D", "F66420", "B73614"),
            2,
        )
        for k in range(-3, 4):
            x = 360 + 0.88 * r * sin(h / 55 + k * 0.75)
            p.line(x, 712 - h, x + 6, 712 - h, "FFF1AD", 2, 0.52)
    y = 711 - height - 61
    x = 360 + radius(height) * d["head"] * 0.95
    p.rect(82, y - 13, 556, 24, "8094AC", 6)
    p.rect(84, y - 6, 552, 8, "35445D")
    p.line(x, y - 86, x, y, col, 5)
    nozzle(p, x, y, col)
    p.glow(x, y + 60, 27, "FF8C45", 0.9)
    p.text("PRINTING", 42, 865, 24, col, True)
    p.text(f"{d['progress']:.1%}", 677, 862, 54, WHITE, True, "right")
    p.bar(42, 920, 636, 16, d["progress"], col)
    p.text(f"Layer {d['layer']} / 240", 42, 976, 24, SUB)
    m, s = divmod(d["remaining"], 60)
    p.text(f"{m:02d}:{s:02d} remaining", 676, 976, 24, SUB, False, "right")
    p.pair(
        1011, [("NOZZLE", f"{d['nozzle']:.1f}", "°C"), ("HEATED BED", f"{d['bed']:.1f}", "°C")], col
    )
    return d
