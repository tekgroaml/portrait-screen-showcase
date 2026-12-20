# TEKGROAML 5-inch portrait display showcase

One 720×1280 HDMI panel with no touch required. A 3-second brand and use-case introduction precedes each 10-second animation. All five chapters run in one full-screen window and repeat every 65 seconds.

[中文](README_CN.md) · [Installation and SSH guide](docs/raspberry-pi-ssh_EN.md) · [65-second preview](docs/loop.gif) · [Verification](docs/verification.md)

![Five introductions above their corresponding scenes](docs/showcase.jpg)

| Time | Standalone view | Display |
| --- | --- | --- |
| 0–13 s | `pc` | Cooling fan, CPU and GPU load history, temperature, memory and power |
| 13–26 s | `home` | Living room lighting, temperature, humidity and power consumption |
| 26–39 s | `frame` | Three original illustrated landscapes with slow zooms and fades, or your own PNGs |
| 39–52 s | `printer` | Moving print head, layered vase, temperatures, progress and time left |
| 52–65 s | `storage` | Solar power, home demand and animated battery charge and discharge |

The four instrument pages are marked SIMULATION. All scenes run offline without reading sensors, controlling equipment or playing audio.

From the project directory on the Pi, start the loop with

```bash
./demos/demo check --port 2
./demos/demo start --port 2
```

Use `./demos/demo stop --port 2` to exit. For a standalone scene, select a view from the table. For example, switch to the printer with

```bash
./app start --port 2 --shape rect --panels 1 --input none --view printer --data-source demo --replace
```

The standalone printer begins at layer 1. The short showcase starts at 65% so the vase is already visible. Resume the full playlist with `./demos/demo start --port 2 --replace`.

Edit titles, colors and durations in [demos/playlist.json](demos/playlist.json). Each use case has its own module in [scenes](scenes). Shared drawing, scheduling and rendering live in art.py, schedule.py and show.py. The scene_app package manages HDMI selection, process ownership and SSH commands.
