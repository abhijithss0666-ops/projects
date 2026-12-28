"""Bouquet episode wrapping the user's project.py rose bouquet."""
import numpy as np
import project


class Bouquet:
    name = "bouquet"
    title = "Rose Bouquet"
    center = np.array([0.0, 0.0, 0.72], dtype=np.float32)
    cam_dist = 6.2
    fov_scale = 0.92
    particle_kind = "snow"

    def shape(self, t=0.0):
        return project.shape(bloom=1.0, t=t)

    def particles(self, t=0.0):
        x, y, z, s = project.snowflakes(150, t=t)
        return x, y, z, s, (255, 248, 245, 210)
