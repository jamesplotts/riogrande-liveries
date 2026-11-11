"""Draws paint maps for a game locomotive from rules written in metres on its body, not in
texture space.

    .venv/bin/python tools/paintmap.py <body.obj> <scheme> <out.png> [size]

The body comes from tools/export_body.py. Every texel is baked to the point on the body it
lands on (game axes: X to the right side, Y up, Z toward the front), and the scheme's rule
picks its zone there: 0 base colour, 1 red (color1), 2 green (color2), 3 blue (color3).
"""
import os
import sys

import numpy as np
from PIL import Image


def load_obj(path):
    v, vt, f = [], [], []
    with open(path) as fh:
        for line in fh:
            if line.startswith("v "):
                x, by, bz = map(float, line.split()[1:4])
                v.append((x, bz, by))  # back to game axes: X, Y up, Z forward
            elif line.startswith("vt "):
                vt.append(tuple(map(float, line.split()[1:3])))
            elif line.startswith("f "):
                f.append([int(p.split("/")[0]) - 1 for p in line.split()[1:4]])
    return np.array(v), np.array(vt), np.array(f)


def bake(obj, size):
    """Position of each texel on the body, and which texels the body uses."""
    cache = f"{obj}.{size}.npz"
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(obj):
        z = np.load(cache)
        return z["pos"], z["used"]
    v, vt, f = load_obj(obj)
    pos = np.zeros((size, size, 3), np.float32)
    used = np.zeros((size, size), bool)
    uv = vt * size
    uv[:, 1] = size - uv[:, 1]  # image rows run down
    for tri in f:
        p = uv[tri]
        x0, y0 = np.floor(p.min(axis=0)).astype(int)
        x1, y1 = np.ceil(p.max(axis=0)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, size - 1), min(y1, size - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = p
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        w2 = 1 - w0 - w1
        # A little slack so seams between triangles are covered.
        inside = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if not inside.any():
            continue
        pts = (w0[..., None] * v[tri[0]] + w1[..., None] * v[tri[1]] + w2[..., None] * v[tri[2]])
        iy, ix = np.nonzero(inside)
        pos[y0 + iy, x0 + ix] = pts[iy, ix]
        used[y0 + iy, x0 + ix] = True
    np.savez_compressed(cache, pos=pos, used=used)
    return pos, used


def write(zone, used, out):
    img = np.zeros(zone.shape + (4,), np.uint8)
    img[..., 3] = 255
    for k, ch in ((1, 0), (2, 1), (3, 2)):
        img[..., ch][zone == k] = 255
    Image.fromarray(img).save(out)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import schemes
    obj, scheme, out = sys.argv[1:4]
    size = int(sys.argv[4]) if len(sys.argv) > 4 else 2048
    pos, used = bake(obj, size)
    zone = getattr(schemes, scheme)(pos, used)
    write(zone, used, out)
    print(out, "zones", [int((zone == k).sum()) for k in range(4)])
