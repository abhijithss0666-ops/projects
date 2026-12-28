"""Cherry Blossom Bonsai Tree episode."""
import numpy as np
from numpy import sin, cos, pi


def _tube(p0, p1, r0, r1, curve=0.18, steps=18, rings=10, color="#4a2e25"):
    u, v = np.mgrid[0:1:complex(steps), 0:2 * pi:complex(rings)]
    p0 = np.asarray(p0, dtype=np.float32)
    p1 = np.asarray(p1, dtype=np.float32)
    mid = p0 + (p1 - p0) * u[..., None]
    bend = np.sin(pi * u) * curve
    cx = mid[..., 0] + bend
    cy = mid[..., 1] + bend * 0.45
    cz = mid[..., 2]
    r = r0 + (r1 - r0) * u
    return (cx + r * cos(v), cy + r * sin(v), cz, color)


class CherryTree:
    name = "cherry"
    title = "Cherry Blossom Tree"
    center = np.array([0.0, 0.0, 0.45], dtype=np.float32)
    cam_dist = 6.2
    fov_scale = 0.90
    particle_kind = "sakura"

    def shape(self, t=0.0):
        out = []
        sway = 0.06 * sin(1.1 * t)

        # Ground moss mound
        gr, gt = np.mgrid[0:1.65:16j, 0:2 * pi:36j]
        out.append((gr * cos(gt), gr * sin(gt), -1.15 + 0.14 * np.exp(-gr**2 * 0.6), "#2f4f38"))

        # Gnarled trunk & main limbs
        out.append(_tube((0.0, 0.0, -1.12), (0.18, -0.05, 0.12), 0.28, 0.16, curve=-0.22, color="#4b2f26"))
        out.append(_tube((0.16, -0.04, 0.05), (-0.85, 0.25, 0.85), 0.14, 0.06, curve=0.18, color="#56362c"))
        out.append(_tube((0.16, -0.04, 0.08), (0.95, -0.20, 0.98), 0.13, 0.06, curve=-0.16, color="#56362c"))
        out.append(_tube((0.14, -0.02, 0.10), (0.08, 0.65, 1.38), 0.12, 0.05, curve=0.12, color="#5d3b30"))
        out.append(_tube((0.10, -0.02, 0.06), (-0.25, -0.68, 1.05), 0.11, 0.05, curve=-0.12, color="#5d3b30"))
        out.append(_tube((-0.55, 0.18, 0.62), (-1.28, -0.18, 1.12), 0.07, 0.03, curve=0.1, color="#634034"))
        out.append(_tube((0.62, -0.14, 0.72), (1.35, 0.35, 1.24), 0.07, 0.03, curve=-0.1, color="#634034"))

        # Layered sakura blossom canopies
        clusters = [
            (-0.92, 0.28, 1.02, 0.62, "#ffb7cc"),
            (-1.26, -0.16, 1.22, 0.50, "#ffd4e2"),
            (0.96, -0.18, 1.15, 0.64, "#ffa6c1"),
            (1.32, 0.36, 1.34, 0.48, "#ffe0ea"),
            (0.08, 0.64, 1.54, 0.68, "#ffc0d4"),
            (-0.22, -0.66, 1.22, 0.56, "#ff99b8"),
            (0.15, 0.05, 1.72, 0.58, "#ffdbe6"),
            (-0.55, -0.12, 1.48, 0.48, "#ffb3ca"),
            (0.58, 0.26, 1.50, 0.50, "#ffc8d9"),
        ]
        u, v = np.mgrid[0:pi:14j, 0:2 * pi:22j]
        for idx, (cx, cy, cz, rad, col) in enumerate(clusters):
            bump = 1.0 + 0.16 * sin(5 * u + idx) * cos(6 * v + idx * 1.3)
            dx = rad * bump * sin(u) * cos(v) + sway * (cz + 0.8)
            dy = rad * bump * sin(u) * sin(v)
            dz = rad * 0.66 * bump * cos(u)
            out.append((cx + dx, cy + dy, cz + dz, col))

        # Drifting sakura petals
        rng = np.random.default_rng(55)
        pu, pv = np.mgrid[0:1:5j, 0:2 * pi:6j]
        for k in range(36):
            bx = rng.uniform(-1.8, 1.8) + 0.25 * sin(t + k)
            by = rng.uniform(-1.8, 1.8) + 0.2 * cos(t * 0.9 + k)
            bz = ((rng.uniform(-1.0, 2.0) - 0.35 * t + 1.0) % 3.0) - 1.0
            r = 0.055 * sin(pi * pu)
            out.append((bx + r * cos(pv), by + r * sin(pv), bz + 0.02 * pu, "#ffd6e5"))

        return out

    def particles(self, t=0.0):
        rng = np.random.default_rng(44)
        n = 150
        a = rng.uniform(0, 2 * pi, n) + 0.22 * t
        r = rng.uniform(0.6, 3.0, n)
        z = ((rng.uniform(-1.5, 3.0, n) - rng.uniform(0.28, 0.58, n) * t + 1.5) % 4.5) - 1.5
        s = rng.uniform(7, 19, n)
        return r * cos(a), r * sin(a), z, s, (255, 198, 220, 210)
