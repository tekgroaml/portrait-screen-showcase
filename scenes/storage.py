"""Energy balance in kW, with a time-compressed battery cycle."""

from math import pi, sin, cos
from .art import WHITE, SUB, CARD, TRACK


def model(t):
    # Accelerated charging cycle. The integral of signed power determines charge.
    phase = t * 2 * pi / 12
    home = 2.6 + 0.28 * cos(2 * phase)
    battery = 2.1 * sin(phase)
    return dict(
        solar_kw=home + battery,
        load_kw=home,
        battery_kw=battery,
        charge_pct=63 - 22 * cos(phase),
        direction="CHARGING" if battery >= 0 else "DISCHARGING",
    )


def battery(p, x, y, s, level, col):
    c = p.c
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    p.rect(-27, -116, 54, 25, col, 7)
    p.rect(-73, -103, 146, 210, "0B2026", 21)
    p.rect(-73, -103, 146, 210, col, 21, stroke=5)
    for j in range(10):
        h = max(0, min(1, level * 10 - j))
        p.rect(-58, 78 - 18 * j, 116, 13, "18393A", 4)
        p.rect(-58, 78 - 18 * j, 116 * h, 13, col, 4, 0.58 + j * 0.043)
    p.path([(12, -52), (-33, 9), (-5, 9), (-14, 54), (34, -10), (7, -10)], WHITE)
    c.restore()


def icon(p, x, y, col, t):
    battery(p, x, y, 1.08, 0.63 + 0.2 * sin(t * 2), col)


def draw(p, t, stage):
    d = model(t)
    f = d["charge_pct"] / 100
    col = stage["accent"] if d["battery_kw"] >= 0 else "53DCFF"
    p.header(stage, "Energy storage", "SOLAR     /     HOME BATTERY")
    p.glow(360, 480, 329, col, 0.23)
    battery(p, 360, 458, 1.38, f, col)
    p.center(f"{f:.1%}", 360, 696, 82, WHITE, True)
    p.center(d["direction"], 360, 773, 25, col, True)
    p.rect(40, 837, 640, 332, CARD, 26)
    nodes = [(163, 962), (557, 962), (360, 1090)]
    # Solar supplies the home and excess charges the battery.
    a, b, c = nodes
    for start, end, flow in [
        (a, b, min(d["load_kw"], d["solar_kw"])),
        (a if d["battery_kw"] >= 0 else c, c if d["battery_kw"] >= 0 else b, abs(d["battery_kw"])),
    ]:
        p.line(*start, *end, TRACK, 9)
        if flow > 0.03:
            for i in range(5):
                u = (t * 0.6 + i / 5) % 1
                p.dot(
                    start[0] + (end[0] - start[0]) * u,
                    start[1] + (end[1] - start[1]) * u,
                    4 + flow * 1.2,
                    col,
                )
    for (x, y), key, val, accent in zip(
        nodes,
        ["SOLAR", "HOME", "BATTERY"],
        [d["solar_kw"], d["load_kw"], abs(d["battery_kw"])],
        ["FFDA70", "78DAFF", col],
    ):
        p.rect(x - 96, y - 62, 192, 115, "1D3045", 17)
        p.center(key, x, y - 28, 21, accent, True)
        p.center(f"{val:.2f} kW", x, y + 15, 31, WHITE, True)
    return {k: round(v, 3) if isinstance(v, float) else v for k, v in d.items()}
