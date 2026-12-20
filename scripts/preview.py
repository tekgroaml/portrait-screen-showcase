"""Generate static previews using the production painter. No Wayland required."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scenes.art import cairo
from scene_app.config import normalize, prepare
from scenes.show import Show


def main():
    settings, _ = prepare(normalize(dict(port=2, shape="rect")))
    show = Show("showcase", settings)
    out = ROOT / "docs" / "previews"
    out.mkdir(parents=True, exist_ok=True)
    intro = settings["playlist"]["intro_seconds"]
    effect = settings["playlist"]["effect_seconds"]
    for i, stage in enumerate(settings["playlist"]["stages"]):
        for offset in (intro / 2, intro + effect * 0.43):
            img = cairo.ImageSurface(cairo.FORMAT_RGB24, 720, 1280)
            state = show.draw(cairo.Context(img), i * (intro + effect) + offset)
            img.write_to_png(str(out / (stage["view"] + "-" + state["phase"] + ".png")))


if __name__ == "__main__":
    main()
