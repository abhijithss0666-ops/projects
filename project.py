import numpy as np
from numpy import sin, cos, pi, clip, sqrt, exp

C = ['#aa063d', '#ffe8c8', '#c22e68']
GOLD, SNOW = '#ffc777', '#fff3e0'


def turn(x, y, z, a, e):
    x, z = x * cos(e) + z * sin(e), z * cos(e) - x * sin(e)
    return (x * cos(a) - y * sin(a),
            x * sin(a) + y * cos(a), z)


def shape(bloom=1, t=0):
    out = []
    # Gentle breathing & sway when animated (t != 0)
    b = bloom * (1 + .08 * sin(1.4 * t)) if t else bloom
    sway = .05 * sin(.9 * t) if t else 0.0

    s, q = np.mgrid[0:1:24j, -1:1:21j]
    for k in range(10):  # roses
        a, e = 2.4 * k - 1.2 + sway, .74 * sqrt(k / 10) + .02 * sin(1.1 * t + k)
        size = 1.12 - .035 * k
        for j in range(24):
            f = j / 23
            R = (.04 + .36 * f * b) * (.4 + .6 * s**.6)
            R = R + .17 * f * b * s**5
            R = R + .02 * f * s**4 * cos(9 * q + j + (.8 * t if t else 0))
            z = (.56 - .2 * f) * s * (1 - .24 * abs(q)**1.6)
            z = z - .14 * f - .1 * f * b * s**7
            ang = 2.4 * j + q * (1.05 - .25 * f)
            p = (size * R * cos(ang), size * R * sin(ang),
                 1.85 + size * z)
            out.append((*turn(*p, a, e), C[k % 2]))

    w = .13 * sin(pi * s**.8)  # leaves
    p = (.5 * s, q * w, 1.75 + .35 * s - .1 * abs(q))
    for k in range(16):
        out.append((*turn(*p, 2.4 * k + sway, .55 + .02 * k + .03 * sin(t + k)), GOLD))

    m, c = np.mgrid[0:1:7j, 0:2 * pi:7j]  # tiny blossoms
    for k in range(260):
        g = k // 10
        p = (.13 * sin(4 * k), .13 * cos(7 * k), 2.3 + .13 * sin(9 * k))
        r = .016 * sin(pi * m)
        p = (p[0] + r * cos(c), p[1] + r * sin(c), p[2] + .035 * m)
        out.append((*turn(*p, 2.4 * g + .7 + sway, .92 * sqrt(g / 26)), SNOW))

    h, c = np.mgrid[-1:1:120j, 0:2 * pi:150j]  # paper
    r = .09 + 1.12 * clip(h, 0, 1) + .36 * clip(-h, 0, 1)
    lip = 1.22 - .5 * exp(-4 * (1 + sin(c)))
    z = np.where(h > 0, h * lip, 1.15 * h)
    r = r * (1 + .05 * abs(h) * cos(16 * c))
    out.append((r * cos(c), r * sin(c), z, C[2]))

    ang, w = np.mgrid[0:2 * pi:150j, -1:1:13j]  # bow
    out.append((.68 * sin(ang), .1 * w - .24 - .1 * sin(ang)**2,
                .27 * sin(2 * ang) + .09 * w + .03, SNOW))
    for side in (-1, 1):
        u = ang / (2 * pi)
        flutter = .05 * (u**1.5) * sin(2.4 * t - 4 * u + side) if t else 0.0
        out.append((side * (.5 * u + .1 * sin(5 * u)) + .08 * w + flutter,
                    -.27 - .12 * sin(4 * u) + .03 * w + flutter * .6,
                    -1.05 * u, SNOW))

    st, w = np.mgrid[0:1:420j, 0:1:2j]  # fairy lights
    a, R = 5.2 * pi * st + (.35 * t if t else 0), 1.18 + .42 * sin(5 * st)
    out.append((R * cos(a), R * sin(a),
                -1.15 + 3.75 * st + .004 * w, GOLD))
    return out


def snowflakes(count=180, t=0.0):
    """Return (x, y, z, size) arrays for gently falling snowflakes around the bouquet."""
    rng = np.random.default_rng(7)
    base_ang = rng.uniform(0, 2 * pi, count)
    base_r = rng.uniform(0.95, 3.4, count)
    base_z = rng.uniform(-1.8, 3.8, count)
    speed = rng.uniform(0.28, 0.72, count)
    sway_amp = rng.uniform(0.08, 0.28, count)
    sway_freq = rng.uniform(0.6, 1.4, count)
    phase = rng.uniform(0, 2 * pi, count)
    size = rng.uniform(6, 26, count)

    z = ((base_z - speed * t + 1.8) % 5.6) - 1.8
    ang = base_ang + 0.14 * t * (0.6 + 0.4 * np.sin(phase))
    r = base_r + sway_amp * sin(sway_freq * t + phase)
    x = r * cos(ang)
    y = r * sin(ang)
    return x, y, z, size


if __name__ == '__main__':
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation

    fig = plt.figure(figsize=(7, 7), facecolor='#14080e')
    ax = fig.add_subplot(111, projection='3d', facecolor='#14080e')
    ax.set_axis_off()
    ax.set_xlim(-2.6, 2.6)
    ax.set_ylim(-2.6, 2.6)
    ax.set_zlim(-1.6, 3.2)
    ax.set_box_aspect([1, 1, 1.15])

    for sx, sy, sz, col in shape(bloom=1):
        ax.plot_surface(sx, sy, sz, color=col, shade=True, linewidth=0, antialiased=True)

    fx, fy, fz, fs = snowflakes(160, 0)
    snow_plot = ax.scatter(fx, fy, fz, s=fs, c='#ffffff', alpha=0.85, marker='*', linewidths=0)

    def update(frame):
        t = frame * 0.08
        nx, ny, nz, _ = snowflakes(160, t)
        snow_plot._offsets3d = (nx, ny, nz)
        ax.view_init(elev=18 + 4 * sin(0.4 * t), azim=-75 + frame * 0.6)
        return (snow_plot,)

    ani = FuncAnimation(fig, update, frames=360, interval=40, blit=False)
    plt.show()
