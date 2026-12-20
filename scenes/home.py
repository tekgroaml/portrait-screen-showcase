"""An evening at home with correlated lighting, climate and power."""

from math import sin, cos
from .art import WHITE, SUB, CARD, TRACK, gradient


def house(p, x, y, col, s, light):
    c = p.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p.glow(4, 20, 208, col, 0.25)
    p.path([(-140, 0), (0, -106), (140, 0), (140, 100), (-140, 100)], "20314C")
    p.path([(0, -106), (140, 0), (140, 100), (0, 100)], "17243D")
    p.path([(-170, 9), (0, -118), (170, 9)], col, 10)
    p.rect(-35, 18, 70, 82, "0D1B2A", 5)
    p.dot(18, 62, 4, col)
    for dx in (-110, 59):
        p.glow(dx + 25, 32, 85, col, 0.44 * light)
        p.rect(dx, 0, 51, 63, col, 4, light)
        p.line(dx + 25, 0, dx + 25, 63, "1B2840", 4)
        p.line(dx, 32, dx + 51, 32, "1B2840", 4)
    p.line(-168, 102, 168, 102, WHITE, 4, 0.45)
    c.restore()


def icon(p, x, y, col, t):
    house(p, x, y, col, 0.8, 0.78 + 0.2 * sin(3 * t))


def draw(p, t, stage):
    col = stage["accent"]
    lighting = 0.62 + 0.34 * sin(0.81 * t)
    temp = 23.2 + 0.5 * sin(0.38 * t)
    hvac = 405 + 130 * (temp - 23.2)
    power = hvac + lighting * 170 + 207
    p.header(stage, "Living room", "SMART HOME     /     EVENING")
    p.rect(40, 285, 640, 362, gradient(0, 285, 0, 645, "283968", "754564", "F08E54"), 30)
    p.dot(527, 393, 60, "FFF1B4")
    for i in range(19):
        p.dot(77 + i * 29, 310 + ((i * 43) % 101), 2, "FFFBD6", 0.52 + 0.35 * sin(t + i))
    p.path(
        [(40, 518), (208, 422), (402, 533), (545, 478), (680, 555), (680, 596), (40, 596)], "533952"
    )
    p.rect(40, 564, 640, 83, "1E2B42", 30)
    p.rect(40, 557, 640, 46, "1E2B42")
    house(p, 330, 474, col, 1.13, lighting)
    p.pair(
        674,
        [("TEMPERATURE", f"{temp:.1f}", "°C"), ("HUMIDITY", round(47 + 2 * sin(0.6 * t)), "%")],
        col,
    )
    p.rect(40, 859, 640, 310, CARD, 28)
    for i, (key, value, f, color) in enumerate(
        [
            ("Lighting", f"{lighting:.0%}", lighting, col),
            ("Climate", f"{hvac:.0f} W", hvac / 650, "73DEFF"),
        ]
    ):
        y = 913 + 95 * i
        p.text(key, 74, y, 27, WHITE, True)
        p.text(value, 647, y, 27, color, True, "right")
        p.bar(74, y + 31, 573, 11, f, color)
    p.line(74, 1080, 647, 1080, TRACK)
    p.text("Total home load", 74, 1122, 24, SUB)
    p.text(f"{power/1000:.2f} kW", 647, 1122, 33, WHITE, True, "right")
    return dict(indoor_c=round(temp, 1), brightness_pct=round(100 * lighting), home_w=round(power))
