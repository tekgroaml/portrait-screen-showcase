"""One surface, one clock, five applications."""

from . import pc, home, frame, printer, storage
from .art import Pen, WHITE, SUB, TRACK, INK
from .schedule import locate, VIEWS

MODULES = dict(zip(VIEWS, (pc, home, frame, printer, storage)))


class Show:
    def __init__(self, view, settings):
        self.view = view
        self.playlist = settings["playlist"]
        self.gallery = (
            frame.Gallery(settings["pictures"]) if view in ("showcase", "frame") else None
        )

    def draw(self, ctx, t):
        cycle, i, phase, elapsed = locate(self.playlist, self.view, t)
        stage = self.playlist["stages"][i]
        key = stage["view"]
        mod = MODULES[key]
        accent = stage["accent"]
        intro = self.playlist["intro_seconds"]
        effect = self.playlist["effect_seconds"]
        ctx.save()
        try:
            p = Pen(ctx)
            p.rect(0, 0, 720, 1280, INK)
            if phase == "intro":
                p.background(accent)
                p.center("TEKGROAML", 360, 130, 45, WHITE, True)
                p.center("5 INCH    /    PORTRAIT SERIES", 360, 199, 20, SUB, True)
                p.glow(360, 541, 350, accent, 0.30)
                for j in range(3):
                    r = 178 + ((elapsed * 0.58 + j / 3) % 1) * 106
                    p.dot(360, 538, r, accent, (284 - r) / 240, 2)
                mod.icon(p, 360, 538, accent, elapsed)
                p.center(stage["title"], 360, 898, 64, WHITE, True, 640)
                p.center(stage["subtitle"], 360, 986, 29, accent, False, 622)
                p.center(f"0{i+1}    /    05", 360, 1116, 22, SUB, True)
                payload = {}
            elif key == "frame":
                payload = self.gallery.draw(
                    p, elapsed, stage, effect if self.view == "showcase" else None
                )
            else:
                offset = 78 if self.view == "showcase" and key == "printer" else 0
                payload = mod.draw(p, elapsed + offset, stage)
            if self.view == "showcase":
                for j in range(5):
                    pos = 40 + j * 130
                    p.rect(pos, 1222, 120, 7, TRACK, 3)
                    f = (
                        1
                        if j < i
                        else (
                            0
                            if j > i
                            else (elapsed + (intro if phase == "effect" else 0)) / (intro + effect)
                        )
                    )
                    p.rect(pos, 1222, 120 * f, 7, self.playlist["stages"][j]["accent"], 3)
            return dict(
                scene=key,
                phase=phase,
                cycle_index=cycle,
                phase_elapsed=round(elapsed, 3),
                simulated=True,
                payload=payload,
            )
        finally:
            ctx.restore()
