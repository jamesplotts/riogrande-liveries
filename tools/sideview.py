"""Draws the right side of a game car (its +X side) from the car's own model, with its
lettering decals and any herald placements marked, to lay out heralds without guessing.

    .venv/bin/python tools/sideview.py <pack dir> <out.png> [placements.json]

placements.json maps car identifier -> {"herald": [z, y, w, h], "stripes": [y, length]}.
"""
import json
import os
import re
import sys

import numpy as np
import UnityPy
from PIL import Image, ImageDraw

PX = 80  # pixels per metre
RECESS = float(os.environ.get("RECESS", "0.12"))  # set back further than this (m) draws darker


def trs(t):
    """Local matrix of a Unity Transform."""
    p, q, s = t.m_LocalPosition, t.m_LocalRotation, t.m_LocalScale
    x, y, z, w = q.x, q.y, q.z, q.w
    r = np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m = np.eye(4)
    m[:3, :3] = r * np.array([s.x, s.y, s.z])
    m[:3, 3] = [p.x, p.y, p.z]
    return m


def mesh_triangles(mesh):
    verts, faces = [], []
    text = mesh.export()
    if not isinstance(text, str):
        return np.zeros((0, 3)), np.zeros((0, 3), int)
    for line in text.splitlines():
        if line.startswith("v "):
            x, y, z = map(float, line.split()[1:4])
            verts.append((-x, y, z))  # UnityPy's OBJ export mirrors X
        elif line.startswith("f "):
            faces.append([int(p.split("/")[0]) - 1 for p in line.split()[1:4]])
    return np.array(verts), np.array(faces)


def car_triangles(pack_dir, prefab):
    env = UnityPy.load(os.path.join(pack_dir, "Bundle"))
    root = None
    for o in env.objects:
        if o.type.name == "GameObject":
            g = o.read()
            if g.m_Name == prefab:
                tr = g.m_Transform.read() if hasattr(g, "m_Transform") else None
                if tr is None:
                    for c in g.m_Component:
                        cc = c.component.read() if hasattr(c, "component") else c.read()
                        if cc.object_reader.type.name == "Transform":
                            tr = cc
                if tr is not None and tr.m_Father.path_id == 0:
                    root = tr
                    break
    tris = []

    def walk(t, parent):
        m = parent @ trs(t)
        g = t.m_GameObject.read()
        name = g.m_Name
        active = getattr(g, "m_IsActive", True)
        if active and not re.search(r"LOD[1-9]|collider|Collider|shadow", name):
            for c in g.m_Components if hasattr(g, "m_Components") else g.m_Component:
                ptr = c.component if hasattr(c, "component") else c
                if ptr.type.name == "MeshFilter":
                    mf = ptr.read()
                    if mf.m_Mesh.path_id:
                        v, f = mesh_triangles(mf.m_Mesh.read())
                        if len(f):
                            vw = (m @ np.c_[v, np.ones(len(v))].T).T[:, :3]
                            tris.append(vw[f])
        for ch in t.m_Children:
            walk(ch.read(), m)

    walk(root, np.eye(4))
    return np.concatenate(tris) if tris else np.zeros((0, 3, 3))


def car_definition(pack_dir):
    with open(os.path.join(pack_dir, "Definitions.json")) as f:
        for o in json.load(f)["objects"]:
            if "carType" in o["definition"]:
                return o["identifier"], o["metadata"].get("name"), o["definition"]


def decals(d):
    comps = d["components"]
    comps = comps.values() if isinstance(comps, dict) else comps
    for c in comps:
        if c.get("kind") == "Decal" and c["transform"]["position"][0] > 0.5:
            yield c


def render(pack_dir, out, placements=None):
    ident, name, d = car_definition(pack_dir)
    tris = car_triangles(pack_dir, d["modelIdentifier"].lstrip("./"))
    zs, ys = tris[:, :, 2], tris[:, :, 1]
    zmin, zmax, ymax = zs.min(), zs.max(), ys.max()
    W, H = int((zmax - zmin + 1) * PX), int((ymax + 0.6) * PX)
    img = Image.new("RGB", (W, H), (205, 220, 235))
    dr = ImageDraw.Draw(img)

    def pt(z, y):
        # Looking at the +X side, the car's front (+Z) is on the left.
        return ((zmax + 0.5 - z) * PX, H - (y + 0.3) * PX)

    # Painter's order: nearest the viewer (largest X) last.
    order = np.argsort(tris[:, :, 0].mean(axis=1))
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    xs = tris[:, :, 0]
    side_x = np.percentile(xs[xs > 0], 98)
    # Shade by depth too, so window openings and door recesses read as dark.
    mean_x = xs.mean(axis=1)
    for i in order:
        t = tris[i]
        shade = 70 + 120 * abs(n[i, 0]) + 40 * max(n[i, 1], 0)
        depth = side_x - mean_x[i]
        shade *= 1.0 if depth < RECESS else max(0.3, 0.75 - depth)
        shade = int(shade)
        dr.polygon([pt(p[2], p[1]) for p in t], fill=(shade, max(shade - 20, 0), max(shade - 30, 0)))
    for c in decals(d):
        z, y = c["transform"]["position"][2], c["transform"]["position"][1]
        w, h = c["size"][0], c["size"][1]
        dr.rectangle([pt(z + w / 2, y + h / 2), pt(z - w / 2, y - h / 2)], outline=(255, 255, 0), width=2)
    p = (placements or {}).get(ident)
    if p:
        z, y, w, h = p["herald"]
        dr.rectangle([pt(z + w / 2, y + h / 2), pt(z - w / 2, y - h / 2)], outline=(255, 40, 40), width=3)
        if "stripes" in p:
            y, ln = p["stripes"]
            dr.rectangle([pt(ln / 2, y + 0.15), pt(-ln / 2, y - 0.15)], outline=(40, 40, 255), width=3)
    # Metre grid along the bottom and up the left edge.
    for zz in range(int(zmin), int(zmax) + 1):
        x0, _ = pt(zz, 0)
        dr.line([(x0, H - 12), (x0, H)], fill=(0, 0, 0), width=2 if zz == 0 else 1)
    for yy in range(0, int(ymax) + 1):
        _, y0 = pt(0, yy)
        dr.line([(0, y0), (12, y0)], fill=(0, 0, 0))
    dr.text((14, 4), f"{ident}  {name}  z {zmin:.2f}..{zmax:.2f}  top {ymax:.2f}  side x {side_x:.2f}", fill=(0, 0, 0))
    img.save(out)
    return ident, zmin, zmax, ymax, side_x


if __name__ == "__main__":
    pl = None
    if len(sys.argv) > 3:
        with open(sys.argv[3]) as f:
            pl = json.load(f)
    print(render(sys.argv[1], sys.argv[2], pl))
