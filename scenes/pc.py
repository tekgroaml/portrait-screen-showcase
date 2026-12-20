"""Paired load traces and animated impeller."""

from math import sin, cos, tau
from .art import WHITE, SUB, CARD, TRACK, gradient


def load(t):
    return (54 + 22 * sin(0.92 * t) + 7 * sin(t * 3.5), 68 + 17 * cos(0.73 * t) + 8 * sin(t * 2.6))


def fan(p, x, y, r, col, angle):
    p.glow(x, y, r * 1.65, col, 0.35)
    p.dot(x, y, r, "0B1829")
    p.dot(x, y, r, col, 0.8, 4)
    p.dot(x, y, r - 10, col, 0.28, 2)
    c = p.c
    c.save()
    c.translate(x, y)
    c.scale(r / 100, r / 100)
    c.rotate(angle)
    for _ in range(9):
        c.rotate(tau / 9)
        c.new_path()
        c.move_to(15, -5)
        c.curve_to(33, -18, 69, -18, 83, 1)
        c.curve_to(90, 12, 78, 35, 65, 40)
        c.curve_to(64, 15, 40, 7, 16, 7)
        c.close_path()
        p.finish(gradient(15, 0, 82, 28, "162841", col), 1, 0)
    p.dot(0, 0, 21, "1B324F")
    p.dot(0, 0, 14, col, 0.8, 2)
    p.dot(0, 0, 6, WHITE)
    c.restore()


def icon(p, x, y, col, t):
    fan(p, x, y, 107, col, t * 1.3)


def draw(p, t, stage):
    col = stage["accent"]
    pink = "C289FF"
    cpu, gpu = load(t)
    temp = 46 + 0.32 * load(t - 0.9)[0]
    rpm = round(540 + temp * 15)
    p.header(stage, "System monitor", "PC CASE     /     RENDERING")
    fan(p, 517, 445, 140, col, 2.6 * t - 0.26 * cos(0.92 * (t - 0.9)))
    p.text("CPU LOAD", 46, 324, 25, col, True)
    p.text(f"{cpu:.0f}%", 40, 422, 114, WHITE, True)
    p.text(f"{temp:.1f} °C", 46, 530, 43, WHITE, True)
    p.text(f"{rpm:,} RPM", 46, 587, 26, SUB, mono=True)
    p.rect(40, 647, 640, 336, CARD, 28)
    for name, color, x, value in [("CPU", col, 74, cpu), ("GPU", pink, 310, gpu)]:
        p.dot(x, 703, 7, color)
        p.text(name, x + 20, 703, 23, SUB, True)
        p.text(f"{value:.0f}%", x + 94, 703, 29, WHITE, True)
    for y in range(760, 931, 42):
        p.line(74, y, 646, y, TRACK, 1)
    history = [load(t - 12 + i / 8) for i in range(97)]
    for j, color in enumerate((pink, col)):
        p.chart(74, 760, 572, 168, [v[1 - j] for v in history], color)
    p.text("12 s ago", 74, 955, 17, SUB)
    p.text("NOW", 646, 955, 17, SUB, True, "right")
    p.pair(
        1011,
        [("RAM  /  32 GB", f"{9+cpu*.072:.1f}", "GB"), ("GPU POWER", round(34 + gpu * 2.2), "W")],
        col,
    )
    return dict(cpu_pct=round(cpu, 1), gpu_pct=round(gpu, 1), fan_rpm=rpm)
