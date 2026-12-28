"""Hero Crimson Rose episode."""
import numpy as np
from numpy import sin, cos, pi, sqrt


def _turn(x, y, z, a, e):
    x, z = x * cos(e) + z * sin(e), z * cos(e) - x * sin(e)
    return (x * cos(a) - y * sin(a), x * sin(a) + y * cos(a), z)


class Rose:
    name = "rose"
    title = "Crimson Rose"
    center = np.array([0.0, 0.0, 0.45], dtype=np.float32)
    cam_dist = 5.4
    fov_scale = 0.96
    particle_kind = "petals"

    def shape(self, t=0.0):
        out = []
        bloom = 1.0 + 0.08 * sin(1.3 * t)
        s, q = np.mgrid[0:1:26j, -1:1:22j]

        # Layered velvet petals
        colors = ["#8b032e", "#b80d45", "#d91e5b", "#f2507c"]
        for j in range(30):
            f = j / 29.0
            R = (0.06 + 0.68 * f * bloom) * (0.38 + 0.62 * s**0.62)
            R = R + 0.28 * f * bloom * s**4.6
            R = R + 0.038 * f * s**3.5 * cos(8 * q + j + 0.6 * t)
            z = (0.88 - 0.30 * f) * s * (1.0 - 0.28 * abs(q)**1.6)
            z = z - 0.26 * f - 0.18 * f * bloom * s**6.5
            ang = 2.39996 * j + q * (1.12 - 0.26 * f)
            p = (R * cos(ang), R * sin(ang), 1.05 + z)
            col = colors[min(3, int(f * 3.8))]
            out.append((*_turn(*p, 0.06 * sin(0.8 * t), 0.16), col))

        # Calyx sepals under the bloom
        for k in range(5):
            a = 2 * pi * k / 5.0
            sw = 0.16 * sin(pi * s**0.7) * (1.0 - 0.3 * s)
            px = 0.12 + 0.72 * s
            py = q * sw
            pz = 0.88 - 0.12 * s - 0.22 * s**2 - 0.05 * abs(q)
            out.append((*_turn(px, py, pz, a, 0.16), "#1f6f43"))

        # Graceful curving emerald stem
        u, v = np.mgrid[0:1:48j, 0:2 * pi:14j]
        stem_z = 0.92 - 2.65 * u
        stem_x = 0.24 * sin(pi * u * 1.15)
        stem_y = 0.10 * sin(2 * pi * u)
        rad = 0.065 * (1.0 - 0.18 * u)
        out.append((stem_x + rad * cos(v), stem_y + rad * sin(v), stem_z, "#1d633b"))

        # Sculpted leaves along the stem
        ls, lq = np.mgrid[0:1:20j, -1:1:15j]
        lw = 0.34 * sin(pi * ls**0.78) * (1.0 + 0.08 * sin(18 * ls))
        lp = (0.06 + 1.02 * ls, lq * lw, 0.08 * sin(pi * ls) - 0.08 * abs(lq))
        for k, (ang, tilt, zoff, xoff) in enumerate([
            (0.45, -0.35, -0.25, 0.12),
            (3.45, -0.28, -0.78, 0.22),
            (1.95, -0.45, -1.18, 0.18),
        ]):
            rx, ry, rz = _turn(lp[0], lp[1], lp[2], ang, tilt)
            col = "#2b8a54" if k % 2 == 0 else "#227546"
            out.append((rx + xoff, ry, rz + zoff, col))

        # Subtle golden dewdrop sparks near the bloom
        m, c = np.mgrid[0:1:8j, 0:2 * pi:8j]
        for k in range(12):
            ang = 2.4 * k + 0.25 * t
            r = 0.95 + 0.25 * sin(k * 1.9)
            cx = r * cos(ang)
            cy = r * sin(ang)
            cz = 1.25 + 0.45 * sin(k * 2.3 + t)
            rr = 0.032 * sin(pi * m)
            out.append((cx + rr * cos(c), cy + rr * sin(c), cz + 0.06 * m, "#ffd27f"))

        return out

    def particles(self, t=0.0):
        rng = np.random.default_rng(11)
        n = 90
        a = rng.uniform(0, 2 * pi, n) + 0.2 * t
        r = rng.uniform(0.9, 2.8, n)
        z = ((rng.uniform(-1.8, 2.8, n) - rng.uniform(0.2, 0.5, n) * t + 1.8) % 4.6) - 1.8
        s = rng.uniform(8, 20, n)
        return r * cos(a), r * sin(a), z, s, (255, 130, 165, 185)
