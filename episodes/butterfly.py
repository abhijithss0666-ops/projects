"""Iridescent Morpho Butterfly episode."""
import numpy as np
from numpy import sin, cos, pi


class Butterfly:
    name = "butterfly"
    title = "Morpho Butterfly"
    center = np.array([0.0, 0.0, 0.15], dtype=np.float32)
    cam_dist = 5.5
    fov_scale = 0.95
    particle_kind = "sparkles"

    def shape(self, t=0.0):
        out = []
        flap = 0.42 + 0.48 * sin(3.6 * t)

        # Thorax & abdomen
        u, v = np.mgrid[0:1:26j, 0:2 * pi:16j]
        by = (u - 0.5) * 1.95
        br = 0.10 * sin(pi * u)**0.65 * (0.72 + 0.42 * np.exp(-((u - 0.62) * 5.0)**2))
        bx = br * cos(v)
        bz = br * sin(v) + 0.08 * sin(pi * u)
        out.append((bx, by, bz, "#1a1830"))

        # Head
        hu, hv = np.mgrid[0:pi:10j, 0:2 * pi:12j]
        out.append((0.12 * sin(hu) * cos(hv), 0.98 + 0.11 * sin(hu) * sin(hv), 0.08 + 0.11 * cos(hu), "#1f1d38"))

        # Curved antennae
        au, av = np.mgrid[0:1:18j, 0:2 * pi:6j]
        for side in (-1.0, 1.0):
            ax = side * (0.04 + 0.36 * au**1.3) + 0.015 * cos(av)
            ay = 1.02 + 0.62 * au + 0.015 * sin(av)
            az = 0.10 + 0.32 * au**1.6 + 0.015 * sin(av)
            out.append((ax, ay, az, "#2d2a4d"))

        # Scalloped iridescent forewings & hindwings
        s, q = np.mgrid[0:1:30j, 0:1:24j]
        for side in (-1.0, 1.0):
            # Forewing (inner bright cyan-blue + outer velvet indigo border)
            ang = 0.18 + 1.08 * q
            scallop = 1.0 + 0.04 * sin(14 * q) * s**2
            r_fore = (0.14 + 2.05 * s**0.82 * (0.52 + 0.48 * sin(pi * q)**0.55)) * scallop
            lx = r_fore * sin(ang + 0.18)
            ly = r_fore * cos(ang + 0.18) - 0.12
            lz = 0.14 * sin(pi * s) * (1.0 - 0.4 * q) + 0.06 * s**2

            # Rotate by wing flap angle
            fx = side * (lx * cos(flap) + lz * sin(flap) * 0.25)
            fz = lx * sin(flap) + lz * cos(flap)
            out.append((fx, ly + 0.15, fz, "#00c8ff" if side > 0 else "#00b8f5"))

            # Outer indigo wing trim layer (slightly larger border offset)
            r_trim = r_fore * 1.055
            tx = r_trim * sin(ang + 0.18)
            ty = r_trim * cos(ang + 0.18) - 0.12
            tz = lz - 0.025
            out.append((side * (tx * cos(flap) + tz * sin(flap) * 0.25),
                        ty + 0.15,
                        tx * sin(flap) + tz * cos(flap), "#1d1448"))

            # Hindwing (softer violet-blue)
            ang_h = 1.25 + 1.15 * q
            r_hind = (0.12 + 1.48 * s**0.85 * (0.45 + 0.55 * sin(pi * q)**0.6)) * (1.0 + 0.05 * sin(12 * q) * s**2)
            hx = r_hind * sin(ang_h)
            hy = r_hind * cos(ang_h) - 0.28
            hz = 0.10 * sin(pi * s) - 0.02
            out.append((side * (hx * cos(flap * 0.92)),
                        hy + 0.12,
                        hx * sin(flap * 0.92) + hz, "#5f7cff"))

            # Gold accent spots along upper forewing
            su, sv = np.mgrid[0:1:6j, 0:2 * pi:8j]
            for sp in (0.35, 0.58, 0.78):
                sx = 1.55 * sin(0.32 + sp * 0.85)
                sy = 1.55 * cos(0.32 + sp * 0.85) + 0.03
                sz = 0.06
                rr = 0.055 * sin(pi * su)
                out.append((side * (sx * cos(flap) + rr * cos(sv)),
                            sy + rr * sin(sv),
                            sx * sin(flap) + sz + 0.03 * su, "#ffd77d"))

        return out

    def particles(self, t=0.0):
        rng = np.random.default_rng(22)
        n = 110
        a = rng.uniform(0, 2 * pi, n) + 0.35 * t
        r = rng.uniform(0.7, 2.8, n)
        z = rng.uniform(-1.5, 1.8, n) + 0.25 * sin(1.5 * t + rng.uniform(0, 6, n))
        s = rng.uniform(6, 18, n)
        return r * cos(a), r * sin(a), z, s, (120, 230, 255, 200)
