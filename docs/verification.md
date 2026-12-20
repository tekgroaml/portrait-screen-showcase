# Verification · 0.1.0

2026-12-20 · Raspberry Pi 4B · Linux aarch64 · labwc/Wayland · HDMI-A-2

- The same 10 tests passed locally and on the Pi. They exercise configuration, output selection, instance conflicts, scheduling, gallery loading, moving graphics, printer progress and power balance.
- The Pi reported a 720×1280 surface and the existing 60.398998 Hz mode. The desktop window was bound to HDMI-A-2 using GTK layer-shell.
- A 69-second status check observed 1,503 additional frames, all five introductions and effects, and a subsequent loop. Status stayed running/ok. All ten host captures measured 720×1280.
- The [Pi capture sheet](pi-output.jpg) shows the actual compositor output. The [65-second animation](loop.gif) was rendered offline at 225×400, 10 fps. Physical borders, glare, long-term stability and other displays require separate checks.
- All gauges are demonstrations. No live printer, battery, home system or PC was connected.

Reproduce the local checks from the repository root with the installed Python Cairo bindings.

```bash
python3 -m unittest discover -s tests -q
python3 scripts/preview.py
```
