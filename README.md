# FormFlux 3D Projects

Interactive 3D procedural scenes, a studio renderer CLI, and a real-time WebGL2 cinema showcase featuring all six worlds playing together in one frame with Fire & Lightning VFX and snowfall.

## Projects Included

- **`project.py`** — Procedural 3D rose bouquet generator (`shape(bloom, t)` and `snowflakes(count, t)`) with a `matplotlib` animated preview.
- **`project 2.py`** — FormFlux-compatible CLI renderer supporting `--still` PNG exports and animated exports for all six episodes (`bouquet`, `rose`, `butterfly`, `watch`, `cherry`, `astronaut`).
- **`engine/`** — NumPy + Pillow 3D `Studio` renderer and `Mp4` exporter (with automatic animated-GIF fallback when `ffmpeg` is not installed).
- **`episodes/`** — Procedural 3D modules for `Bouquet`, `Rose`, `Butterfly`, `Watch`, `CherryTree`, and `Astronaut`.
- **`cinema/`** — Modular WebGL2 cinematic showcase (`python -m cinema.server --port 8000`) rendering all six sculptures simultaneously in a glowing amphitheater with an automated 36-second camera director, Fire & Lightning dissolve intro, pedestal energy rings, and drifting snow/petals.

## Requirements

- Python 3.10+
- `numpy`
- `pillow`
- `matplotlib` *(optional, for running `project.py` directly)*
- `ffmpeg` *(optional, for MP4 export from `project 2.py`; otherwise saves `.gif`)*

## Usage

### Run the Cinematic 3D Web Showcase
```powershell
python -m cinema.server --port 8000
```
Open `http://localhost:8000`.

- Drag to orbit, scroll to zoom
- Keys: `Space` play/pause · `1`–`6` focus hero · `R` replay intro · `C` Cinema/Free cam · `L` toggle letterbox bars

### Deploy on Render

This repository includes a ready-to-use [`render.yaml`](render.yaml) blueprint and [`requirements.txt`](requirements.txt).

1. Go to [Render Blueprint Deploy](https://render.com/deploy?repo=https://github.com/abhijithss0666-ops/projects) (or **New → Blueprint** on Render).
2. Select `abhijithss0666-ops/projects` and click **Apply**.
3. Render automatically installs `requirements.txt` and starts:
   ```text
   python -m cinema.server --host 0.0.0.0 --port $PORT
   ```

### Run `project 2.py` CLI Renderer
```powershell
python "project 2.py" bouquet --still 0.5 2.0
python "project 2.py" butterfly
```
