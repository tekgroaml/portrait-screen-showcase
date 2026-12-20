"""Monotonic wall-clock schedule. All models accept seconds since their effect began."""

from pathlib import Path
import math
import re
from scene_app.errors import AppError

PLAYLIST = Path(__file__).resolve().parents[1] / "demos/playlist.json"
VIEWS = ("pc", "home", "frame", "printer", "storage")


def validate(data):
    try:
        if (
            set(data) != {"version", "stages", "intro_seconds", "effect_seconds"}
            or data["version"] != 1
        ):
            raise ValueError
        for key in ("intro_seconds", "effect_seconds"):
            if type(data[key]) is not int or not 1 <= data[key] <= 300:
                raise ValueError
        if tuple(s["view"] for s in data["stages"]) != VIEWS:
            raise ValueError
        for s in data["stages"]:
            if set(s) != {"view", "title", "subtitle", "accent"} or not re.fullmatch(
                "[a-fA-F0-9]{6}", s["accent"]
            ):
                raise ValueError
            for key, n in (("title", 22), ("subtitle", 46)):
                if (
                    not isinstance(s[key], str)
                    or not s[key].isprintable()
                    or not 1 <= len(s[key]) <= n
                ):
                    raise ValueError
    except (TypeError, ValueError, KeyError):
        raise AppError("Invalid demos/playlist.json", 6) from None


def locate(data, view, t):
    if not math.isfinite(t) or t < 0:
        raise ValueError("Invalid playback time")
    if view != "showcase":
        return 0, VIEWS.index(view), "effect", t
    intro = data["intro_seconds"]
    segment = intro + data["effect_seconds"]
    cycle, within = divmod(t, segment * len(VIEWS))
    index, within = divmod(within, segment)
    if within < intro:
        return int(cycle), int(index), "intro", within
    return int(cycle), int(index), "effect", within - intro
