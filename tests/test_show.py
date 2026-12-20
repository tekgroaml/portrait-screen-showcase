from pathlib import Path
import json, unittest, tempfile
from unittest.mock import patch
from scene_app import APP_ID, VERSION
from scene_app.config import SCREEN, prepare, normalize, manifest
from scene_app.display import geometry
from scene_app.errors import AppError
from scene_app.cli import start, stop
from scenes.schedule import VIEWS, locate, validate
from scenes.show import Show
from scenes.art import cairo
from scenes import printer, storage


def spec(**changes):
    return normalize({"port": 2, "shape": "rect", **changes})


class Contracts(unittest.TestCase):
    def test_output(self):
        output = dict(
            enabled=True,
            scale=1,
            transform="normal",
            position=[0, 0],
            mode=dict(width=720, height=1280, refresh_hz=60.398998),
        )
        self.assertEqual(geometry(output, SCREEN), (0, 0, 720, 1280))
        for change in [
            dict(enabled=False),
            dict(scale=2),
            dict(transform="90"),
            dict(mode=dict(width=1280, height=720, refresh_hz=60)),
            dict(mode=dict(width=720, height=1280, refresh_hz=75)),
        ]:
            with self.assertRaises(AppError):
                geometry({**output, **change}, SCREEN)

    def test_flags(self):
        for args in [
            dict(port=0),
            dict(input="touch"),
            dict(panels=2),
            dict(data_source="live"),
            dict(layout="flight"),
            dict(shape="square"),
            dict(content="same"),
        ]:
            with self.assertRaises(AppError):
                spec(**args)
        self.assertEqual(spec(), normalize(spec()))
        self.assertEqual(manifest()["version"], VERSION)
        self.assertEqual(manifest()["profiles"][0]["views"], ["showcase", *VIEWS])

    def test_busy_port(self):
        with patch("scene_app.cli.preflight", return_value=({}, "test")), patch(
            "scene_app.runtime.locked", return_value=True
        ), patch("scene_app.runtime.rpc", side_effect=AppError("Foreign owner", 4)), patch(
            "scene_app.cli.spawn"
        ) as spawn:
            with self.assertRaises(AppError):
                start(spec(), {}, True)
            with self.assertRaises(AppError):
                stop(2)
            spawn.assert_not_called()

    def test_repeated_launch(self):
        state = dict(
            version=VERSION, app_id=APP_ID, status="running", features=spec(), config_digest="test"
        )
        with patch("scene_app.cli.preflight", return_value=({}, "test")), patch(
            "scene_app.runtime.locked", return_value=True
        ), patch("scene_app.runtime.rpc", return_value=state), patch(
            "scene_app.cli.spawn"
        ) as spawn:
            self.assertEqual(start(spec(), {}), state)
            spawn.assert_not_called()

    def test_bad_schedule(self):
        data = prepare(spec())[0]["playlist"]
        for changes in [dict(stages=[]), dict(intro_seconds=-1), dict(effect_seconds=False)]:
            with self.assertRaises(AppError):
                validate({**data, **changes})


class Playback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = prepare(spec())[0]
        cls.show = Show("showcase", cls.config)

    def render(self, t, show=None):
        im = cairo.ImageSurface(cairo.FORMAT_RGB24, 720, 1280)
        result = (show or self.show).draw(cairo.Context(im), t)
        im.flush()
        return result, bytes(im.get_data())

    def test_timing(self):
        for i in range(5):
            for offset, phase in [
                (0, "intro"),
                (2.999, "intro"),
                (3, "effect"),
                (12.999, "effect"),
            ]:
                self.assertEqual(
                    locate(self.config["playlist"], "showcase", i * 13 + offset)[:3], (0, i, phase)
                )
        self.assertEqual(locate(self.config["playlist"], "showcase", 65), (1, 0, "intro", 0))
        self.assertEqual(self.render(0)[1], self.render(65)[1])

    def test_all_effects_move(self):
        for i, key in enumerate(VIEWS):
            with self.subTest(key=key):
                intro, pixels = self.render(i * 13 + 1)
                d, a = self.render(i * 13 + 3)
                self.assertEqual((d["scene"], d["phase"]), (key, "effect"))
                self.assertEqual(intro["phase"], "intro")
                self.assertNotEqual(a, pixels)
                self.assertNotEqual(a, self.render(i * 13 + 10)[1])
                self.assertEqual(self.render(31, Show(key, self.config))[0]["scene"], key)

    def test_energy_balance_and_flow(self):
        for n in range(120):
            d = storage.model(n / 10)
            self.assertAlmostEqual(d["solar_kw"], d["battery_kw"] + d["load_kw"])
            self.assertTrue(0 < d["charge_pct"] < 100)
            self.assertGreater(d["solar_kw"], 0)
        self.assertGreater(storage.model(5)["charge_pct"], storage.model(1)["charge_pct"])
        self.assertLess(storage.model(10)["charge_pct"], storage.model(7)["charge_pct"])

    def test_printer_progress(self):
        a = self.render(42)[0]["payload"]
        b = self.render(51)[0]["payload"]
        self.assertGreater(a["progress"], 0.5)
        self.assertGreater(b["layer"], a["layer"])
        self.assertLess(b["remaining"], a["remaining"])
        # A new job resets build progress while temperatures continue to fluctuate.
        for field in ("layer", "total", "remaining", "progress"):
            self.assertEqual(printer.model(0)[field], printer.model(120)[field])
        self.assertAlmostEqual(printer.model(119.999)["nozzle"], printer.model(120)["nozzle"], delta=.1)

    def test_gallery(self):
        self.assertEqual([self.render(t)[0]["payload"]["picture"] for t in (29, 33, 37)], [1, 2, 3])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gallery.json"
            path.write_text(json.dumps({"config_version": 1, "pictures": ["single.png"]}))
            with self.assertRaises(AppError):
                prepare(spec(config=str(path)))
            img = cairo.ImageSurface(cairo.FORMAT_RGB24, 100, 100)
            ctx = cairo.Context(img)
            ctx.set_source_rgb(1, 0, 0)
            ctx.paint()
            img.write_to_png(str(path.parent / "single.png"))
            config, _ = prepare(spec(config=str(path)))
            d, raw = self.render(7, Show("frame", config))
            self.assertEqual(d["payload"]["total"], 1)
            self.assertEqual(raw[720 * 640 * 4 : 720 * 640 * 4 + 3], bytes([0, 0, 255]))
