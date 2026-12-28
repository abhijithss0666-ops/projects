"""Vectorized NumPy + Pillow 3D Studio renderer matching project 2.py's API."""
from types import SimpleNamespace
import numpy as np
from PIL import Image, ImageDraw

WIDTH = 720
HEIGHT = 720


def _hex_to_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def _sample_surfaces_to_points(surfaces, max_points=26000):
    """Flatten (X, Y, Z, color) surfaces into depth-sortable 3D shaded points."""
    pts_list = []
    cols_list = []
    for x, y, z, color in surfaces:
        x = np.asarray(x, dtype=np.float32)
        y = np.asarray(y, dtype=np.float32)
        z = np.asarray(z, dtype=np.float32)
        n = x.size
        step = max(1, int(np.sqrt(max(1, n / 420))))
        xs = x[::step, ::step].ravel()
        ys = y[::step, ::step].ravel()
        zs = z[::step, ::step].ravel()
        pts_list.append(np.stack([xs, ys, zs], axis=-1))
        rgb = _hex_to_rgb(color)
        cols_list.append(np.broadcast_to(rgb, (xs.size, 3)))

    pts = np.concatenate(pts_list, axis=0)
    cols = np.concatenate(cols_list, axis=0)
    if pts.shape[0] > max_points:
        idx = np.linspace(0, pts.shape[0] - 1, max_points, dtype=np.int32)
        pts = pts[idx]
        cols = cols[idx]
    return pts, cols


class Studio:
    """Renders any episode with shape(t) -> [(X, Y, Z, color), ...] to RGB bytes."""

    def __init__(self, episode, frames=120, fps=30):
        self.episode = episode
        self.fps = fps
        self.timeline = SimpleNamespace(frames=frames, fps=fps)
        sample = episode.shape(t=0.0)
        total_pts = sum(np.asarray(s[0]).size for s in sample)
        self.text = SimpleNamespace(count=int(total_pts))

        # Pre-compute normalized background gradient (deep twilight plum)
        yy = np.linspace(-1.0, 1.0, HEIGHT, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, WIDTH, dtype=np.float32)[None, :]
        dist = np.sqrt(xx * xx + (yy + 0.08) ** 2)
        glow = np.clip(1.0 - dist * 0.78, 0.0, 1.0) ** 1.6
        bg = np.zeros((HEIGHT, WIDTH, 3), dtype=np.float32)
        bg[..., 0] = 10 + 46 * glow
        bg[..., 1] = 5 + 16 * glow
        bg[..., 2] = 14 + 34 * glow
        self._bg = bg

    def render_frame(self, frame):
        t = frame / self.fps
        surfaces = self.episode.shape(t=t)
        pts, cols = _sample_surfaces_to_points(surfaces)

        # Center and gently orbit camera
        azim = 0.55 * t - 0.35
        elev = 0.28 + 0.06 * np.sin(0.5 * t)
        ca, sa = np.cos(azim), np.sin(azim)
        ce, se = np.cos(elev), np.sin(elev)

        center = getattr(self.episode, "center", np.array([0.0, 0.0, 0.7], dtype=np.float32))
        p = pts - np.asarray(center, dtype=np.float32)

        # Z-up -> camera space
        x1 = p[:, 0] * ca - p[:, 1] * sa
        y1 = p[:, 0] * sa + p[:, 1] * ca
        z1 = p[:, 2]

        yc = y1 * ce - z1 * se
        zc = y1 * se + z1 * ce
        cam_dist = float(getattr(self.episode, "cam_dist", 6.0))
        depth = cam_dist + yc
        valid = depth > 0.3
        x1, zc, depth, cols = x1[valid], zc[valid], depth[valid], cols[valid]

        scale = WIDTH * float(getattr(self.episode, "fov_scale", 0.92))
        px = np.round(WIDTH * 0.5 + (x1 / depth) * scale).astype(np.int32)
        py = np.round(HEIGHT * 0.52 - (zc / depth) * scale).astype(np.int32)

        inb = (px >= 1) & (px < WIDTH - 1) & (py >= 1) & (py < HEIGHT - 1)
        px, py, depth, cols = px[inb], py[inb], depth[inb], cols[inb]

        # Back-to-front painter's order
        order = np.argsort(depth)[::-1]
        px, py, depth, cols = px[order], py[order], depth[order], cols[order]

        # Subtle depth fog & warm/cool lighting modulation
        fog = np.clip((depth - (cam_dist - 2.6)) / 5.5, 0.0, 0.65)[:, None]
        shade = np.clip(1.18 - fog * 0.85, 0.35, 1.25)
        lit_cols = np.clip(cols * shade, 0, 255).astype(np.uint8)

        img_arr = self._bg.copy()
        # Draw 2x2 splats for rich smooth surface coverage
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            img_arr[py + dy, px + dx] = lit_cols

        img = Image.fromarray(np.clip(img_arr, 0, 255).astype(np.uint8), mode="RGB")

        # Optional falling particles (snow / petals / stars)
        if hasattr(self.episode, "particles"):
            draw = ImageDraw.Draw(img, "RGBA")
            px2, py2, pz2, psize, pcol = self.episode.particles(t=t)
            for ix, iy, iz, isz in zip(px2, py2, pz2, psize):
                rx = ix * ca - iy * sa
                ry = ix * sa + iy * ca
                ryc = ry * ce - (iz - center[2]) * se
                rzc = ry * se + (iz - center[2]) * ce
                d = cam_dist + ryc
                if d <= 0.4:
                    continue
                sx = WIDTH * 0.5 + (rx / d) * scale
                sy = HEIGHT * 0.52 - (rzc / d) * scale
                r = max(1.0, float(isz) * 0.18 * (cam_dist / d))
                draw.ellipse((sx - r, sy - r, sx + r, sy + r), fill=pcol)

        return img.tobytes()
