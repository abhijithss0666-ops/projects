"""Zero-G Stylized Astronaut episode."""
import numpy as np
from numpy import sin, cos, pi


def _sphere(cx, cy, cz, rx, ry, rz, color, nu=16, nv=22):
    u, v = np.mgrid[0:pi:complex(nu), 0:2 * pi:complex(nv)]
    return (cx + rx * sin(u) * cos(v), cy + ry * sin(u) * sin(v), cz + rz * cos(u), color)


def _limb(p0, p1, r, color, nu=14, nv=14):
    u, v = np.mgrid[0:1:complex(nu), 0:2 * pi:complex(nv)]
    p0 = np.asarray(p0, dtype=np.float32)
    p1 = np.asarray(p1, dtype=np.float32)
    c = p0 + (p1 - p0) * u[..., None]
    rad = r * (0.92 + 0.14 * sin(pi * u))
    return (c[..., 0] + rad * cos(v), c[..., 1] + rad * sin(v), c[..., 2], color)


class Astronaut:
    name = "astronaut"
    title = "Zero-G Astronaut"
    center = np.array([0.0, 0.0, 0.15], dtype=np.float32)
    cam_dist = 5.8
    fov_scale = 0.94
    particle_kind = "stars"

    def shape(self, t=0.0):
        out = []
        bob = 0.14 * sin(1.3 * t)

        # Helmet shell (matte spacesuit white) & reflective golden visor
        out.append(_sphere(0.0, 0.0, 1.05 + bob, 0.56, 0.56, 0.54, "#f4f6fb", 22, 28))
        out.append(_sphere(0.0, -0.22, 1.05 + bob, 0.44, 0.40, 0.38, "#ffba42", 20, 26))

        # Torso & neck collar ring
        out.append(_sphere(0.0, 0.0, 0.16 + bob, 0.48, 0.36, 0.56, "#eef1f7", 20, 26))
        cu, cv = np.mgrid[0:2 * pi:28j, 0:2 * pi:10j]
        out.append(((0.40 + 0.06 * cos(cv)) * cos(cu),
                    (0.40 + 0.06 * cos(cv)) * sin(cu),
                    0.62 + bob + 0.06 * sin(cv), "#e06d53"))

        # Glowing cyan chest life-support panel
        pu, pv = np.mgrid[-0.22:0.22:6j, -0.15:0.15:6j]
        out.append((pu, np.full_like(pu, -0.37), 0.24 + bob + pv, "#233044"))
        gu, gv = np.mgrid[-0.14:0.14:4j, -0.05:0.05:4j]
        out.append((gu, np.full_like(gu, -0.385), 0.26 + bob + gv, "#4fe8ff"))

        # Life-support backpack
        out.append(_sphere(0.0, 0.42, 0.20 + bob, 0.38, 0.20, 0.52, "#cfd7e6", 14, 18))
        # Thruster nozzles
        out.append(_sphere(-0.18, 0.48, -0.28 + bob, 0.10, 0.10, 0.12, "#ff914d", 10, 12))
        out.append(_sphere(0.18, 0.48, -0.28 + bob, 0.10, 0.10, 0.12, "#ff914d", 10, 12))

        # Floating zero-G arms & gloves
        wave = 0.16 * sin(1.6 * t)
        out.append(_limb((-0.44, 0.0, 0.42 + bob), (-0.86, -0.14, 0.10 + bob + wave), 0.14, "#eef1f7"))
        out.append(_sphere(-0.90, -0.16, 0.08 + bob + wave, 0.14, 0.14, 0.14, "#e06d53", 10, 14))
        out.append(_limb((0.44, 0.0, 0.42 + bob), (0.88, -0.20, 0.72 + bob - wave), 0.14, "#eef1f7"))
        out.append(_sphere(0.92, -0.22, 0.76 + bob - wave, 0.14, 0.14, 0.14, "#e06d53", 10, 14))

        # Floating legs & boots
        out.append(_limb((-0.24, 0.0, -0.28 + bob), (-0.36, -0.06, -0.96 + bob), 0.17, "#eef1f7"))
        out.append(_sphere(-0.38, -0.14, -1.04 + bob, 0.19, 0.26, 0.14, "#2c364c", 12, 16))
        out.append(_limb((0.24, 0.0, -0.28 + bob), (0.40, 0.12, -0.88 + bob), 0.17, "#eef1f7"))
        out.append(_sphere(0.42, 0.06, -0.96 + bob, 0.19, 0.26, 0.14, "#2c364c", 12, 16))

        # Orbiting mini moon & delicate cosmic ring
        ma = 0.7 * t
        mx, my, mz = 1.65 * cos(ma), 1.65 * sin(ma), 0.75 + 0.35 * sin(ma)
        out.append(_sphere(mx, my, mz, 0.28, 0.28, 0.28, "#c8cfe0", 14, 18))

        ru, rv = np.mgrid[0:2 * pi:60j, 0:1:2j]
        rr = 1.75 + 0.04 * rv
        out.append((rr * cos(ru), rr * sin(ru), 0.22 + 0.38 * sin(ru), "#79d8ff"))

        return out

    def particles(self, t=0.0):
        rng = np.random.default_rng(66)
        n = 140
        a = rng.uniform(0, 2 * pi, n) + 0.12 * t
        r = rng.uniform(1.4, 3.6, n)
        z = rng.uniform(-2.0, 2.5, n)
        s = rng.uniform(4, 14, n)
        return r * cos(a), r * sin(a), z, s, (215, 235, 255, 215)
