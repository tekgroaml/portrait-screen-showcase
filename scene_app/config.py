"""Strict standard features and the 720×1280 portrait profile."""

import hashlib
import json
import os
from pathlib import Path
import stat

from . import APP_ID, VERSION
from .errors import AppError

ROOT = Path(__file__).resolve().parents[1]
from scenes.schedule import VIEWS, PLAYLIST, validate

SCREEN = {
    "signal_mode": {
        "width": 720,
        "height": 1280,
        "refresh_hz": 60,
        "accepted_refresh_hz": [60, 60.398998],
    }
}


def read_json(path, limit=65536):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError()
            raw = stream.read(limit + 1)
        if len(raw) > limit:
            raise ValueError()
        value = json.loads(raw)
        if not isinstance(value, dict):
            raise ValueError()
        return value, hashlib.sha256(raw).hexdigest()
    except (OSError, ValueError, TypeError):
        raise AppError("Cannot read a valid bounded JSON configuration object.", 6) from None


def manifest():
    return json.loads((ROOT / "screen-app.json").read_text())


def context(path):
    try:
        st = Path(path).stat()
        if st.st_uid != os.getuid() or st.st_mode & 0o077 or not stat.S_ISREG(st.st_mode):
            raise ValueError()
    except (OSError, ValueError):
        raise AppError("Context must be a private regular file owned by this user.", 6) from None
    data, _ = read_json(path)
    if (
        data.get("contract_version") != 1
        or data.get("app_id") != APP_ID
        or data.get("app_version") != VERSION
        or data.get("owner", os.getuid()) != os.getuid()
    ):
        raise AppError("Incompatible context/app identity or version.", 6)
    return normalize(data)


def normalize(values):
    port = values.get("port")
    if type(port) != int or port not in (1, 2):
        raise AppError("Use --port 1 or 2.", 2)
    if (
        type(values.get("panels", 1)) != int
        or values.get("panels", 1) != 1
        or values.get("shape") not in ("rect", ["rect"])
        or values.get("input", "none") not in ("none", ["none"])
        or values.get("layout") is not None
        or values.get("content") is not None
        or values.get("topology", "single-panel") != "single-panel"
        or values.get("profile_id", "portrait-720") != "portrait-720"
    ):
        raise AppError("Use --shape rect --panels 1 --input none without layout or content.", 3)
    view = values.get("view", "showcase")
    if view not in ("showcase", *VIEWS) or values.get("data_source", "demo") != "demo":
        raise AppError("Choose a demo view listed in ./app info --json.", 3)
    path = values.get("config")
    if path is not None and (not isinstance(path, str) or not path):
        raise AppError("Invalid config path.", 6)
    return dict(
        app_id=APP_ID,
        app_version=VERSION,
        contract_version=1,
        profile_id="portrait-720",
        topology="single-panel",
        port=port,
        shape=["rect"],
        panels=1,
        input=["none"],
        view=view,
        data_source="demo",
        config=str(Path(path).expanduser().resolve()) if path else None,
    )


def prepare(spec):
    playlist, digest = read_json(PLAYLIST)
    validate(playlist)
    settings = {"config_version": 1, "fps": 24}
    if spec["config"]:
        raw, custom = read_json(spec["config"])
        if raw.get("config_version") != 1 or set(raw) - {"config_version", "fps", "pictures"}:
            raise AppError("Use config_version 1 with optional fps and pictures.", 6)
        settings.update(raw)
        digest = hashlib.sha256((digest + custom).encode()).hexdigest()
    if type(settings["fps"]) != int or not 10 <= settings["fps"] <= 30:
        raise AppError("Use 10–30 fps.", 6)
    pics = settings.get("pictures", [])
    if not isinstance(pics, list) or ("pictures" in settings and not 1 <= len(pics) <= 6):
        raise AppError("Use one to six PNG images.", 6)
    resolved = []
    for name in pics:
        if not isinstance(name, str):
            raise AppError("Each picture must be a PNG path.", 6)
        path = Path(spec["config"]).parent / name
        if not path.is_file() or path.stat().st_size > 16 * 1024 * 1024:
            raise AppError("Missing or oversized PNG.", 6)
        with path.open("rb") as file:
            header = file.read(24)
        w, h = (int.from_bytes(header[i : i + 4], "big") for i in (16, 20))
        if header[:8] != bytes.fromhex("89504e470d0a1a0a") or not (
            0 < w <= 4096 and 0 < h <= 4096 and w * h <= 4200000
        ):
            raise AppError("Use valid PNGs up to 4.2 MP.", 6)
        digest = hashlib.sha256(digest.encode() + path.read_bytes()).hexdigest()
        resolved.append(str(path.resolve()))
    return dict(playlist=playlist, fps=settings["fps"], pictures=resolved), digest
