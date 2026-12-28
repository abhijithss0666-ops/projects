"""Scene graph builder packing all six 3D episodes into one GPU-ready binary bundle."""

from __future__ import annotations

import importlib
import struct
from dataclasses import dataclass
from typing import Tuple

import numpy as np

import project

# Part IDs shared with the GLSL vertex shader (cinema/static/app.js).
PART_BOUQUET_ROSE = 0.0
PART_BOUQUET_LEAF = 1.0
PART_BOUQUET_BLOSSOM = 2.0
PART_BOUQUET_PAPER = 3.0
PART_BOUQUET_BOW = 4.0
PART_BOUQUET_TAIL = 5.0
PART_BOUQUET_FAIRY = 6.0
PART_BUTTERFLY_WING = 10.0
PART_WATCH = 11.0
PART_CHERRY_BLOOM = 12.0
PART_ASTRONAUT = 13.0
PART_HERO_ROSE_PETAL = 14.0

HEADER_STRUCT = struct.Struct("<II")


@dataclass(frozen=True)
class StagePlacement:
    """World-space placement for an episode sculpture in the amphitheater."""

    key: str
    module: str
    class_name: str
    anchor: Tuple[float, float, float]
    scale: float
    pitch_deg: float = 0.0
    yaw_deg: float = 0.0


# Grand IMAX amphitheater layout (WebGL Y-up coordinates).
STAGE: Tuple[StagePlacement, ...] = (
    StagePlacement("bouquet",   "episodes.bouquet",   "Bouquet",    ( 0.0, 0.55, -2.8), 1.08,   0.0,   0.0),
    StagePlacement("rose",      "episodes.rose",      "Rose",       (-4.5, 0.25,  2.2), 1.00,  10.0,  22.0),
    StagePlacement("butterfly", "episodes.butterfly", "Butterfly",  ( 0.0, 0.55,  3.2), 0.88, -56.0,   0.0),
    StagePlacement("watch",     "episodes.watch",     "Watch",      ( 4.5, 0.30,  2.2), 1.00,   0.0, -24.0),
    StagePlacement("cherry",    "episodes.cherry",    "CherryTree", (-5.0, 0.65, -2.2), 1.12,   0.0,  16.0),
    StagePlacement("astronaut", "episodes.astronaut", "Astronaut",  ( 5.0, 0.95, -2.2), 1.08,   6.0, -22.0),
)


def _hex_to_rgb(hex_color: str) -> np.ndarray:
    raw = hex_color.lstrip("#")
    return np.array([int(raw[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], dtype=np.float32)


def _compute_normals(pos: np.ndarray) -> np.ndarray:
    """Compute smooth per-vertex normals via central differences."""
    rows, cols, _ = pos.shape

    du = np.empty_like(pos)
    if rows > 2:
        du[1:-1] = pos[2:] - pos[:-2]
        du[0] = pos[1] - pos[0]
        du[-1] = pos[-1] - pos[-2]
    elif rows == 2:
        du[0] = du[1] = pos[1] - pos[0]
    else:
        du.fill(0.0)

    dv = np.empty_like(pos)
    if cols > 2:
        dv[:, 1:-1] = pos[:, 2:] - pos[:, :-2]
        dv[:, 0] = pos[:, 1] - pos[:, 0]
        dv[:, -1] = pos[:, -1] - pos[:, -2]
    elif cols == 2:
        dv[:, 0] = dv[:, 1] = pos[:, 1] - pos[:, 0]
    else:
        dv.fill(0.0)

    normals = np.cross(du, dv)
    length = np.linalg.norm(normals, axis=-1, keepdims=True)
    valid = length > 1e-8
    fallback = np.array([0.0, 0.0, 1.0], dtype=np.float32)
    return np.where(valid, normals / np.where(valid, length, 1.0), fallback)


def _zup_to_yup(coords: np.ndarray) -> np.ndarray:
    """Convert right-handed Z-up (Python episodes) to Y-up (WebGL)."""
    out = np.empty_like(coords)
    out[..., 0] = coords[..., 0]
    out[..., 1] = coords[..., 2]
    out[..., 2] = -coords[..., 1]
    return out


def _rotation_matrix(pitch_deg: float, yaw_deg: float) -> np.ndarray:
    pitch = np.deg2rad(pitch_deg)
    yaw = np.deg2rad(yaw_deg)
    cp, sp = np.cos(pitch), np.sin(pitch)
    cy, sy = np.cos(yaw), np.sin(yaw)
    rx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]], dtype=np.float32)
    ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]], dtype=np.float32)
    return ry @ rx


def _classify_surface(
    ep_name: str,
    surf_idx: int,
    color: str,
    rows: int,
    cols: int,
    p1_local: np.ndarray,
    scale: float,
    ep_idx: int,
) -> Tuple[float, np.ndarray, float, float]:
    """Return (part_id, param_grid, phase, emissive) for GPU vertex animation."""
    part_id = PART_BOUQUET_ROSE
    param = np.broadcast_to(
        np.linspace(0.0, 1.0, rows, dtype=np.float32)[:, None],
        (rows, cols),
    )
    phase = float(ep_idx * 1.1 + surf_idx * 0.21)
    emissive = 0.0
    col_lower = color.lower()

    if ep_name == "bouquet":
        if surf_idx < 240:
            part_id = PART_BOUQUET_ROSE
            phase = float((surf_idx // 24) * 0.7 + (surf_idx % 24) * 0.13)
        elif surf_idx < 256:
            part_id = PART_BOUQUET_LEAF
            phase = float((surf_idx - 240) * 0.55)
        elif surf_idx < 516:
            part_id = PART_BOUQUET_BLOSSOM
            param = np.ones((rows, cols), dtype=np.float32)
            emissive = 0.24
        elif surf_idx == 516:
            part_id = PART_BOUQUET_PAPER
        elif surf_idx == 517:
            part_id = PART_BOUQUET_BOW
        elif surf_idx in (518, 519):
            part_id = PART_BOUQUET_TAIL
            phase = -1.0 if surf_idx == 518 else 1.0
        else:
            part_id = PART_BOUQUET_FAIRY
            emissive = 1.05
    elif ep_name == "rose":
        if surf_idx < 30:
            part_id = PART_HERO_ROSE_PETAL
        elif col_lower == "#ffd27f":
            emissive = 0.95
    elif ep_name == "butterfly":
        if surf_idx >= 4:
            part_id = PART_BUTTERFLY_WING
            phase = -1.0 if float(np.mean(p1_local[..., 0])) < 0.0 else 1.0
            param = np.abs(p1_local[..., 0]) * scale
        if col_lower in ("#00c8ff", "#00b8f5", "#5f7cff"):
            emissive = 0.30
        elif col_lower == "#ffd77d":
            emissive = 0.70
    elif ep_name == "watch":
        part_id = PART_WATCH
        if col_lower in ("#ff4d6d", "#ffd27d", "#ffe0aa"):
            emissive = 0.52
    elif ep_name == "cherry":
        if col_lower.startswith("#ff"):
            part_id = PART_CHERRY_BLOOM
            emissive = 0.16
    elif ep_name == "astronaut":
        part_id = PART_ASTRONAUT
        if col_lower in ("#4fe8ff", "#79d8ff"):
            emissive = 1.05
        elif col_lower == "#ffba42":
            emissive = 0.28

    return part_id, param, phase, emissive


def build_scene_bundle() -> bytes:
    """Build a single binary mesh buffer containing all six episodes.

    Binary layout:
        uint32 vertex_count, uint32 index_count
        float32[vertex_count * 17]: pos0(3), delta(3), normal(3), rgb(3), emissive(1), meta(4)
        uint32[index_count]: triangle indices
    """
    importlib.reload(project)
    vert_chunks = []
    idx_chunks = []
    vertex_offset = 0

    for ep_idx, placement in enumerate(STAGE):
        if placement.key == "bouquet":
            surf0 = project.shape(bloom=0.0, t=0.0)
            surf1 = project.shape(bloom=1.0, t=0.0)
        else:
            module = importlib.import_module(placement.module)
            importlib.reload(module)
            episode = getattr(module, placement.class_name)()
            surf1 = episode.shape(t=0.0)
            surf0 = surf1

        rot = _rotation_matrix(placement.pitch_deg, placement.yaw_deg)
        anchor = np.asarray(placement.anchor, dtype=np.float32)

        for surf_idx, ((x0, y0, z0, color), (x1, y1, z1, _)) in enumerate(zip(surf0, surf1)):
            p0 = np.stack([x0, y0, z0], axis=-1).astype(np.float32)
            p1 = np.stack([x1, y1, z1], axis=-1).astype(np.float32)
            rows, cols, _ = p0.shape

            p0_local = _zup_to_yup(p0)
            p1_local = _zup_to_yup(p1)
            n_local = _zup_to_yup(_compute_normals(p1))

            p0_world = (p0_local * placement.scale) @ rot.T + anchor
            p1_world = (p1_local * placement.scale) @ rot.T + anchor
            delta_world = p1_world - p0_world
            n_world = n_local @ rot.T

            part_id, param, phase, emissive = _classify_surface(
                placement.key, surf_idx, color, rows, cols, p1_local, placement.scale, ep_idx
            )

            rgb = np.broadcast_to(_hex_to_rgb(color), (rows, cols, 3))
            em_arr = np.full((rows, cols, 1), emissive, dtype=np.float32)
            meta = np.stack([
                np.full((rows, cols), part_id, dtype=np.float32),
                param,
                np.full((rows, cols), phase, dtype=np.float32),
                np.full((rows, cols), float(ep_idx), dtype=np.float32),
            ], axis=-1)

            verts = np.concatenate(
                [p0_world, delta_world, n_world, rgb, em_arr, meta], axis=-1
            ).reshape(-1, 17)
            vert_chunks.append(verts)

            if rows >= 2 and cols >= 2:
                r = np.arange(rows - 1, dtype=np.uint32)[:, None]
                c = np.arange(cols - 1, dtype=np.uint32)[None, :]
                i0 = vertex_offset + r * cols + c
                i1 = i0 + 1
                i2 = i0 + cols
                i3 = i2 + 1
                tris = np.concatenate([
                    np.stack([i0, i2, i1], axis=-1),
                    np.stack([i1, i2, i3], axis=-1),
                ], axis=-1).reshape(-1)
                idx_chunks.append(tris)

            vertex_offset += rows * cols

    all_verts = np.concatenate(vert_chunks, axis=0).astype(np.float32, copy=False)
    all_idx = np.concatenate(idx_chunks, axis=0).astype(np.uint32, copy=False)
    header = HEADER_STRUCT.pack(all_verts.shape[0], all_idx.shape[0])
    return header + all_verts.tobytes() + all_idx.tobytes()
