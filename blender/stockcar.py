"""Builds the D&RGW 39000-series stock car (built 1937) from its folio diagram (D&RGW Freight
Car and Caboose Folio, F-65, page 61), for Railroader.

    blender -b -P stockcar.py -- <out_dir>

Metres, +Y forward (the B end, with the hand brake), +Z up, rail top at z = 0, the car centred
on its origin. Diagram dimensions: 39'-5" over end sills, 41'-0" over the roof, 9'-6" over the
eaves, 8'-9 3/8" over the side sills, top of floor 3'-8 3/4", eaves 12'-11", 13'-4" overall,
door opening 5'-0" x 8'-1". The side posts, braces and lettering boards are placed as scaled
off the side view (the car is symmetrical about its middle); the end posts and V braces off the
end view. Writes stockcar.obj with a material per paint area (paint_body, roof, frame) and
preview renders.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)

FT = 0.3048
END_SILL = 39 * FT + 5 * 0.0254          # over end sills
HALF = END_SILL / 2                      # 6.007
ROOF_HALF_LEN = 41 * FT / 2              # 6.25
EAVE_HALF = 9.5 * FT / 2                 # 1.448
SILL_HALF = (8 * FT + 9.375 * 0.0254) / 2  # 1.339
FLOOR = 3 * FT + 8.75 * 0.0254           # 1.137
EAVE = 12 * FT + 11 * 0.0254             # 3.937
TOP = 13 * FT + 4 * 0.0254               # 4.064 (running board)
DOOR_HALF = 2.5 * FT                     # the opening, 5'-0" wide
DOOR_TOP = FLOOR + 8 * FT + 1 * 0.0254   # 8'-1" high

PLATE = 3.50          # top of the slatted side, under the side plate
SLAT_PLANE = (1.27, 1.32)   # slats, just inside the posts
POST_PLANE = (1.30, 1.40)   # posts and braces, outside the slats
BOARD_PLANE = (1.40, 1.43)  # lettering boards, outermost
SLAT, PITCH = 0.115, 0.155  # slat depth and spacing up the side
POST_W = 0.13
POSTS = [0.79, 2.65, 4.48, 5.93]   # each side of the middle; 0.79 the door posts, 5.93 the corners
# Braces: (top y, bottom y) for the panels on the +Y half; the -Y half mirrors them.
BRACES = [(2.65, 0.79), (4.48, 2.65), (4.48, 5.93)]
# Lettering boards on the +X side, as the diagram's side view: (y0, y1, z0, z1). The -X side
# has them mirrored end for end.
BOARDS = [(-4.56, -1.38, 1.91, 2.25), (-3.73, -2.25, 1.54, 1.71), (2.58, 5.23, 2.68, 3.05)]

parts = {"paint_body": [], "roof": [], "frame": []}


def box(mat, x0, x1, y0, y1, z0, z1):
    me = bpy.data.meshes.new("b")
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(vs, [], fs)
    ob = bpy.data.objects.new("b", me)
    bpy.context.collection.objects.link(ob)
    parts[mat].append(ob)
    return ob


def beam_yz(mat, x0, x1, a, b, width):
    """A beam in the car's side plane from a = (y, z) to b = (y, z), `width` across."""
    d = Vector((b[0] - a[0], b[1] - a[1]))
    n = Vector((-d.y, d.x)).normalized() * (width / 2)
    corners = [Vector(a) + n, Vector(b) + n, Vector(b) - n, Vector(a) - n]
    me = bpy.data.meshes.new("beam")
    vs = [(x, c.x, c.y) for x in (x0, x1) for c in corners]
    fs = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me.from_pydata(vs, [], fs)
    ob = bpy.data.objects.new("beam", me)
    bpy.context.collection.objects.link(ob)
    parts[mat].append(ob)


def beam_xz(mat, y0, y1, a, b, width):
    """A beam in an end's plane from a = (x, z) to b = (x, z)."""
    d = Vector((b[0] - a[0], b[1] - a[1]))
    n = Vector((-d.y, d.x)).normalized() * (width / 2)
    corners = [Vector(a) + n, Vector(b) + n, Vector(b) - n, Vector(a) - n]
    me = bpy.data.meshes.new("beam")
    vs = [(c.x, y, c.y) for y in (y0, y1) for c in corners]
    fs = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    me.from_pydata(vs, [], fs)
    ob = bpy.data.objects.new("beam", me)
    bpy.context.collection.objects.link(ob)
    parts[mat].append(ob)


def slat_levels(z0, z1):
    z = z0 + 0.02
    while z + SLAT <= z1:
        yield z, z + SLAT
        z += PITCH


def underframe():
    # Side and end sills, the floor, the centre sill and the body bolsters (on the trucks'
    # bolsters at 0.99 m, the game's Andrews trucks).
    for s in (1, -1):
        box("frame", *sorted((s * (SILL_HALF - 0.12), s * SILL_HALF)), -HALF, HALF, 0.86, FLOOR)
        box("frame", -SILL_HALF - 0.02, SILL_HALF + 0.02, *sorted((s * (HALF - 0.08), s * HALF)), 0.85, FLOOR)
        box("frame", -1.2, 1.2, s * 4.48 - 0.2, s * 4.48 + 0.2, 0.99, FLOOR - 0.06)
    box("frame", -SILL_HALF + 0.12, SILL_HALF - 0.12, -HALF + 0.08, HALF - 0.08, FLOOR - 0.07, FLOOR)
    box("frame", -0.22, 0.22, -HALF, HALF, 0.74, FLOOR - 0.07)


def side(s):
    """One side: s = +1 the +X side, -1 the -X side."""
    def x(plane):
        a, b = plane
        return sorted((s * a, s * b))
    # Slats between the corner posts, gapped at the door opening.
    for z0, z1 in slat_levels(FLOOR, PLATE):
        box("paint_body", *x(SLAT_PLANE), -HALF + 0.08, -DOOR_HALF, z0, z1)
        box("paint_body", *x(SLAT_PLANE), DOOR_HALF, HALF - 0.08, z0, z1)
    # Side plate and the solid fascia up to the eaves.
    box("paint_body", *x((1.27, 1.40)), -HALF, HALF, PLATE, PLATE + 0.12)
    box("paint_body", *x((1.30, 1.38)), -HALF, HALF, PLATE + 0.12, EAVE - 0.02)
    # Posts, from the side sill to the plate.
    for p in POSTS:
        for sign in (1, -1):
            w = 0.10 if p < 1 else POST_W
            y = sign * p
            box("paint_body", *x(POST_PLANE), y - w / 2, y + w / 2, 0.88, PLATE + 0.05)
    # Diagonal braces.
    for top, bottom in BRACES:
        for sign in (1, -1):
            beam_yz("paint_body", *x(POST_PLANE), (sign * top, PLATE - 0.05), (sign * bottom, FLOOR - 0.05), POST_W)
    # Lettering boards (mirrored end for end on the -X side).
    for y0, y1, z0, z1 in BOARDS:
        if s < 0:
            y0, y1 = -y1, -y0
        box("paint_body", *x(BOARD_PLANE), y0, y1, z0, z1)
    # The sliding door, closed over the opening: a frame round slats, hung from a track.
    dx = x((1.40, 1.45))
    box("paint_body", *dx, -DOOR_HALF - 0.06, -DOOR_HALF + 0.06, FLOOR, DOOR_TOP)
    box("paint_body", *dx, DOOR_HALF - 0.06, DOOR_HALF + 0.06, FLOOR, DOOR_TOP)
    box("paint_body", *dx, -DOOR_HALF, DOOR_HALF, DOOR_TOP - 0.10, DOOR_TOP)
    box("paint_body", *dx, -DOOR_HALF, DOOR_HALF, FLOOR, FLOOR + 0.10)
    for z0, z1 in slat_levels(FLOOR + 0.10, DOOR_TOP - 0.10):
        box("paint_body", *x((1.41, 1.44)), -DOOR_HALF, DOOR_HALF, z0, z1)
    box("frame", *x((1.40, 1.47)), -DOOR_HALF - 0.2, DOOR_HALF + 1.7, DOOR_TOP + 0.02, DOOR_TOP + 0.08)
    # Grab irons at the A end, a ladder at the B end.
    gx = x((1.40, 1.46))
    for z in (1.5, 1.9):
        box("frame", *gx, -5.75, -5.15, z, z + 0.03)
    for yy in (5.40, 5.82):
        box("frame", *gx, yy, yy + 0.04, 0.95, 3.55)
    for z in [1.2 + 0.4 * i for i in range(6)]:
        box("frame", *gx, 5.40, 5.86, z, z + 0.03)


def end(s):
    """One end: s = +1 the B end (+Y), -1 the A end."""
    def y(a, b):
        return sorted((s * a, s * b))
    for z0, z1 in slat_levels(FLOOR, PLATE):
        box("paint_body", -1.27, 1.27, *y(HALF - 0.06, HALF - 0.02), z0, z1)
    box("paint_body", -1.40, 1.40, *y(HALF - 0.08, HALF), PLATE, EAVE - 0.02)
    # Corner and centre posts, and the V braces from the top corners to the centre posts' feet.
    for xx in (-1.33, 1.33, -0.40, 0.40):
        box("paint_body", xx - 0.08, xx + 0.08, *y(HALF - 0.02, HALF + 0.06), 0.88, PLATE + 0.05)
    for sign in (1, -1):
        beam_xz("paint_body", *y(HALF - 0.02, HALF + 0.06), (sign * 1.22, PLATE - 0.05), (sign * 0.42, FLOOR - 0.05), POST_W)
    if s > 0:
        # Hand brake: staff, wheel and step, toward the -X side of the B end.
        box("frame", -0.66, -0.62, HALF + 0.10, HALF + 0.14, 1.0, PLATE + 0.10)
        bpy.ops.mesh.primitive_torus_add(location=(-0.64, HALF + 0.16, PLATE + 0.10), rotation=(math.pi / 2, 0, 0),
                                         major_radius=0.27, minor_radius=0.02, major_segments=24, minor_segments=6)
        parts["frame"].append(bpy.context.active_object)
        box("frame", -0.95, -0.35, HALF + 0.06, HALF + 0.30, 2.60, 2.64)


def roof():
    # Murphy pressed-steel roof: two pitched panels with seams across, and the running board.
    ridge = TOP - 0.07
    for sign in (1, -1):
        beam_xz("roof", -ROOF_HALF_LEN, ROOF_HALF_LEN, (sign * EAVE_HALF, EAVE - 0.01), (0.0, ridge), 0.03)
    n = 14
    for i in range(1, n):
        yy = -ROOF_HALF_LEN + 2 * ROOF_HALF_LEN * i / n
        for sign in (1, -1):
            beam_xz("roof", yy - 0.025, yy + 0.025, (sign * EAVE_HALF, EAVE + 0.01), (0.0, ridge + 0.02), 0.03)
    box("roof", -0.33, 0.33, -ROOF_HALF_LEN, ROOF_HALF_LEN, ridge, TOP)


def join(obs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.active_object
    ob.name = name
    return ob


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    underframe()
    side(1)
    side(-1)
    end(1)
    end(-1)
    roof()
    mats = {}
    for name, obs in parts.items():
        m = bpy.data.materials.new(name)
        mats[name] = m
        for ob in obs:
            ob.data.materials.clear()
            ob.data.materials.append(m)
    car = join([ob for obs in parts.values() for ob in obs], "stockcar")
    bpy.ops.object.select_all(action="DESELECT")
    car.select_set(True)
    bpy.context.view_layer.objects.active = car
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    lo = Vector([min(v.co[i] for v in car.data.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for v in car.data.vertices) for i in range(3)])
    print("CAR length", round(hi.y - lo.y, 3), "width", round(hi.x - lo.x, 3), "height", round(hi.z, 3),
          "tris", sum(len(p.vertices) - 2 for p in car.data.polygons))
    bpy.ops.wm.obj_export(filepath=os.path.join(OUT, "stockcar.obj"), export_selected_objects=True,
                          export_materials=True, export_uv=False, export_normals=True,
                          forward_axis="Y", up_axis="Z", export_triangulated_mesh=True, apply_transform=False)
    return car


def preview(car):
    colours = {"paint_body": (0.03, 0.03, 0.03), "roof": (0.02, 0.02, 0.02), "frame": (0.015, 0.015, 0.015)}
    for m in car.data.materials:
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*colours[m.name], 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.7
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.78, 0.84, 0.92, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.4
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(60))
    sun.data.energy = 4
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = 1800, 900
    for name, loc, target in (("side", (20, 0, 2.2), (0, 0, 2.2)), ("q", (11, 13, 5), (0, 1, 2.0)),
                              ("bend", (4, 12, 3), (0, 6, 2.3))):
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        cam.data.lens = 40
        bpy.context.collection.objects.link(cam)
        cam.location = loc
        cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        s.camera = cam
        s.render.filepath = os.path.join(OUT, "stockcar-" + name + ".png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    preview(build())
