"""Joins body OBJs from tools/export_body.py into one, for a paint map that also covers a car's
optional parts (the GP9's detail models: its other short hoods, dynamics removed and so on each
paint their own part of the same map).

    .venv/bin/python tools/merge_bodies.py <out.obj> <main.obj> <part.obj>...

The parts are written first and the main body last, so where a part shares texels with the
main body, the bake (tools/paintmap.py, later triangles win) keeps the main body's.
"""
import sys


def read(path):
    v, vt, f = [], [], []
    with open(path) as fh:
        for line in fh:
            if line.startswith("v "):
                v.append(line)
            elif line.startswith("vt "):
                vt.append(line)
            elif line.startswith("f "):
                f.append([tuple(int(i) for i in p.split("/")) for p in line.split()[1:]])
    return v, vt, f


def main(out, main_obj, *parts):
    v_all, vt_all, f_all = [], [], []
    for path in list(parts) + [main_obj]:
        v, vt, f = read(path)
        nv, nt = len(v_all), len(vt_all)
        v_all += v
        vt_all += vt
        f_all += [[(a + nv, b + nt) for a, b in face] for face in f]
    with open(out, "w") as fh:
        fh.writelines(v_all)
        fh.writelines(vt_all)
        for face in f_all:
            fh.write("f " + " ".join(f"{a}/{b}" for a, b in face) + "\n")
    print(out, len(v_all), "vertices", len(f_all), "triangles")


if __name__ == "__main__":
    main(*sys.argv[1:])
