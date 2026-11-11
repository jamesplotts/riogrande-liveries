"""Writes a game car's paintable body (the submeshes using a given material) as an OBJ with
its texture coordinates, in the car's frame (as decals are placed), to preview paint maps on it in Blender.

    .venv/bin/python tools/export_body.py <pack dir> <prefab>[,<prefab>...] <material substring> <out.obj>

A material key starting with "=" must match the material's name exactly; otherwise any
material whose name contains it is taken. Only the most detailed LOD is kept. Further prefabs (the GP9's hood options, which the game hangs
on the car at its origin) are added in the same frame.
"""
import os
import re
import sys

import numpy as np
import UnityPy
from UnityPy.helpers.MeshHelper import MeshHandler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sideview import trs  # noqa: E402


def root_transform(env, prefab):
    for o in env.objects:
        if o.type.name != "GameObject":
            continue
        g = o.read()
        if g.m_Name != prefab:
            continue
        for c in g.m_Component:
            ptr = c.component if hasattr(c, "component") else c
            if ptr.type.name == "Transform":
                t = ptr.read()
                if t.m_Father.path_id == 0:
                    return t


def main(pack, prefab, material_key, out):
    env = UnityPy.load(os.path.join(pack, "Bundle"))
    if material_key.startswith("="):
        def wanted(name):
            return name == material_key[1:]
    else:
        def wanted(name):
            return material_key in name
    verts, uvs, faces = [], [], []

    def walk(t, parent):
        m = parent @ trs(t)
        g = t.m_GameObject.read()
        if not re.search(r"LOD[1-9]", g.m_Name):
            mesh, mats = None, []
            for c in g.m_Component:
                ptr = c.component if hasattr(c, "component") else c
                if ptr.type.name == "MeshFilter":
                    mf = ptr.read()
                    if mf.m_Mesh.path_id:
                        mesh = mf.m_Mesh.read()
                elif ptr.type.name == "MeshRenderer":
                    for mp in ptr.read().m_Materials:
                        try:
                            mats.append(mp.read().m_Name)
                        except Exception:
                            mats.append("")
            if mesh is not None and any(wanted(n) for n in mats):
                h = MeshHandler(mesh)
                h.process()
                v = np.array(h.m_Vertices, dtype=float).reshape(-1, 3)
                uv = np.array(h.m_UV0, dtype=float).reshape(-1, 2) if h.m_UV0 else np.zeros((len(v), 2))
                vw = (m @ np.c_[v, np.ones(len(v))].T).T[:, :3]
                base = len(verts)
                verts.extend(vw.tolist())
                uvs.extend(uv.tolist())
                for i, tris in enumerate(h.get_triangles()):
                    if i < len(mats) and wanted(mats[i]):
                        for tri in tris:
                            faces.append([base + k for k in tri])
        for ch in t.m_Children:
            walk(ch.read(), m)

    for name in prefab.split(","):
        root = root_transform(env, name)
        start = len(verts)
        walk(root, np.eye(4))
        # The game places a model at the car's origin whatever its root's own offset (the F7A's
        # root sits at (-5.28, 0.32, 0.81)), so drop it: positions are in the car's frame.
        p = root.m_LocalPosition
        verts[start:] = (np.array(verts[start:]) - [p.x, p.y, p.z]).tolist() if len(verts) > start else []
    with open(out, "w") as f:
        # Unity is left-handed (X right, Y up, Z forward); write Blender's right-handed
        # Z-up frame: x, z, y with the winding reversed.
        for x, y, z in verts:
            f.write(f"v {x:.5f} {z:.5f} {y:.5f}\n")
        for u, v in uvs:
            f.write(f"vt {u:.6f} {v:.6f}\n")
        for a, b, c in faces:
            f.write(f"f {a + 1}/{a + 1} {c + 1}/{c + 1} {b + 1}/{b + 1}\n")
    print(out, len(verts), "vertices", len(faces), "triangles")


if __name__ == "__main__":
    main(*sys.argv[1:5])
