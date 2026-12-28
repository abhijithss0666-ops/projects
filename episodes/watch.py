"""Luxury Mechanical Wristwatch episode."""
import numpy as np
from numpy import sin, cos, pi


class Watch:
    name = "watch"
    title = "Rose Gold Watch"
    center = np.array([0.0, 0.0, 0.0], dtype=np.float32)
    cam_dist = 5.4
    fov_scale = 0.96
    particle_kind = "sparkles"

    def shape(self, t=0.0):
        out = []
        # Watch faces forward along +Y/-Y tilted nicely — built in X-Z plane!
        u, v = np.mgrid[0:2 * pi:64j, 0:2 * pi:18j]

        # Brushed rose-gold torus bezel
        R, r = 1.18, 0.16
        bx = (R + r * cos(v)) * cos(u)
        bz = (R + r * cos(v)) * sin(u)
        by = r * sin(v)
        out.append((bx, by, bz, "#e5a97c"))

        # Inner dial chapter ring (gold)
        ru, rv = np.mgrid[0:2 * pi:64j, 0:1:6j]
        out.append(((1.02 + 0.04 * rv) * cos(ru), -0.06 + 0.02 * rv, (1.02 + 0.04 * rv) * sin(ru), "#ffd591"))

        # Deep midnight-sapphire dial face
        dr, dt = np.mgrid[0:1.05:24j, 0:2 * pi:64j]
        out.append((dr * cos(dt), np.full_like(dr, -0.03), dr * sin(dt), "#0d1b36"))
        out.append((dr * cos(dt), np.full_like(dr, 0.14), dr * sin(dt), "#b9835c"))

        # Case side drum
        cw, ct = np.mgrid[-0.03:0.14:8j, 0:2 * pi:64j]
        out.append((1.22 * cos(ct), cw, 1.22 * sin(ct), "#d6986a"))

        # Crown at 3 o'clock
        cu, cv = np.mgrid[0:1:8j, 0:2 * pi:18j]
        out.append((1.30 + 0.18 * cu, 0.04 + 0.13 * cos(cv), 0.13 * sin(cv), "#f0be96"))

        # 12 hour markers
        ms, mq = np.mgrid[0:1:4j, -1:1:4j]
        for k in range(12):
            ang = 2 * pi * k / 12.0
            mlen = 0.18 if k % 3 == 0 else 0.11
            mw = 0.032 if k % 3 == 0 else 0.02
            px = (0.88 - mlen * ms) * sin(ang) + mw * mq * cos(ang)
            pz = (0.88 - mlen * ms) * cos(ang) - mw * mq * sin(ang)
            out.append((px, np.full_like(px, -0.065), pz, "#ffe0aa"))

        # Spinning tourbillon ring at 6 o'clock
        tu, tv = np.mgrid[0:2 * pi:36j, 0:2 * pi:8j]
        tr = 0.24
        tx = (tr + 0.025 * cos(tv)) * cos(tu + 2.2 * t)
        tz = -0.45 + (tr + 0.025 * cos(tv)) * sin(tu + 2.2 * t)
        ty = -0.068 + 0.02 * sin(tv)
        out.append((tx, ty, tz, "#ffd27d"))

        # Hour, minute, and sweeping second hands
        for length, width, speed, color, yoff in [
            (0.56, 0.042, 0.15, "#ffe4b5", -0.095),
            (0.80, 0.028, 0.90, "#fff2db", -0.115),
            (0.88, 0.014, 2 * pi / 4.0, "#ff4d6d", -0.135),
        ]:
            ang = 0.5 + speed * t
            px = length * ms * sin(ang) + width * mq * cos(ang)
            pz = length * ms * cos(ang) - width * mq * sin(ang)
            out.append((px, np.full_like(px, yoff), pz, color))

        # Center pinion cap
        hu, hv = np.mgrid[0:1:6j, 0:2 * pi:14j]
        out.append((0.06 * hu * cos(hv), np.full_like(hu, -0.15), 0.06 * hu * sin(hv), "#ffd591"))

        # Curved leather strap top & bottom
        su, sw = np.mgrid[0:1:26j, -1:1:12j]
        for side in (-1.0, 1.0):
            sz = side * (1.22 + 1.45 * su)
            sy = 0.06 + 0.55 * su**1.8
            sx = sw * (0.48 - 0.06 * su)
            out.append((sx, sy, sz, "#2b1c17"))

        return out

    def particles(self, t=0.0):
        rng = np.random.default_rng(33)
        n = 75
        a = rng.uniform(0, 2 * pi, n) + 0.15 * t
        r = rng.uniform(1.4, 2.8, n)
        z = rng.uniform(-1.8, 1.8, n)
        s = rng.uniform(5, 13, n)
        return r * cos(a), r * sin(a), z, s, (255, 215, 145, 165)
