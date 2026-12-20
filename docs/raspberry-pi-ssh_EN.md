# Installation and SSH control

[中文](raspberry-pi-ssh.md) · [Five scenes](../README.md)

## Prepare the Pi

Use an existing Raspberry Pi OS Desktop installation. The app is copied to the running system. Connect the powered HDMI screen, enable networking and SSH, and log in to a labwc/Wayland desktop as the same ordinary user who will run SSH commands. Keep the desktop logged in. The app discovers a unique Wayland socket. With multiple sessions, set WAYLAND_DISPLAY in SSH to the value of the intended desktop session.

Version 0.1.0 supports one 720×1280 portrait rectangular panel at 100% scale and normal rotation. The current mode must be 60 Hz or about 60.399 Hz within 0.1 Hz. Rendering targets 24 fps. Board HDMI0 and HDMI1 correspond to ports 1 and 2. The examples use port 2. Substitute `--port 1` throughout if appropriate. Display test tools are optional. The app checks the signal and preserves HDMI timing and EDID.

## Copy from a Mac

In the parent of portrait-screen-showcase, substitute your desktop user and Pi hostname or IP for pi and raspberrypi.local.

```bash
ssh pi@raspberrypi.local 'mkdir -p ~/apps/portrait-screen-showcase'
rsync -av --exclude=.git --exclude=.venv --exclude=__pycache__ --exclude=private portrait-screen-showcase/ pi@raspberrypi.local:~/apps/portrait-screen-showcase/
ssh pi@raspberrypi.local
```

This project is currently distributed from the local copy. Once published on GitHub, an alternative is to download the complete ZIP from its release page and extract the project into the same directory. All modules are required.

## Install and launch in the Pi SSH terminal

```bash
cd ~/apps/portrait-screen-showcase
chmod +x app setup.sh demos/demo
./setup.sh --install-only
./app --version
./app info --json
./demos/demo check --port 2
./demos/demo start --port 2
```

Setup uses sudo only for missing distribution packages for Python 3, GTK3, Cairo, GTK layer-shell and wlr-randr. Launch as an ordinary user. A successful background launch reports running and ok. Disconnecting SSH leaves playback running. Desktop logout and reboot end it. There is no automatic boot service.

## Playback controls

Run these individually as needed. Ctrl+C ends log following.

```bash
./demos/demo status --port 2
./demos/demo logs --port 2 --follow
./demos/demo restart --port 2
./demos/demo stop --port 2
```

For foreground debugging, stop background playback and run `./demos/demo run --port 2`. Press Ctrl+C or Esc to exit. The standard entrypoint accepts individual views. Replace printer with pc, home, frame, storage or showcase for the full loop.

```bash
./app start --port 2 --shape rect --panels 1 --input none --view printer --data-source demo --replace
./demos/demo start --port 2 --replace
```

The first command shows the printer. The second returns to the loop. Explicit replacement applies only to this application at the same version. Stop other owners through their own controls first. For optional screen-test use `screen-test stop --screen 2`.

## Customize the gallery

The [playlist](../demos/playlist.json) defines the 3-second intros, 10-second effects, titles, subtitles and accent colors in a fixed five-scene order. Stop and start after edits. Only offline demo data and local images are supported. To replace the three illustrated prints, create `~/private-gallery/frame.json` on the Pi alongside your own PNG files.

```json
{"config_version":1,"fps":24,"pictures":["lake.png","garden.png"]}
```

```bash
./demos/demo start --port 2 --config ~/private-gallery/frame.json --replace
```

Use 1–6 PNGs, each up to 16 MiB, 4.2 megapixels and 4096 pixels per side. A 9:16 aspect ratio works best. Images are center-cropped to fill the screen. Paths are relative to the configuration file. Keep private photos outside the public project. Rendering accepts 10–30 fps. See the [minimal example](../examples/demo.json).

## Troubleshooting and updates

Log into the graphical desktop if no session is found. Verify connector, signal dimensions, desktop scale and rotation, and disable mirrored outputs if ambiguous. Check again after changing cables. Check execute permissions and rerun setup for missing packages. Use `./app status --port 2` to inspect connector, frame count, scene and phase. Playback needs no touch input.

Stop the old app on each active port, back up the directory and keep the external configuration. Copy the updated project, rerun setup, verify the version, then check and start. To roll back, stop the new app and restore the previous directory before restarting explicitly. [Verification](verification.md) records port 2 checks and the remaining physical checks.
