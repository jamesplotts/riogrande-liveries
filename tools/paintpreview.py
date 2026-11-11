"""Renders a paint map on a car body exported by tools/export_body.py, the way the game's
paint-map shader colours it: red, green and blue areas take color1-3, the rest the base
colour.

    blender -b -P tools/paintpreview.py -- <body.obj> <paintmap.png> <out prefix> <base> <c1> <c2> <c3>

Colours are hex (no #). Several bodies and maps may be given comma-separated, in pairs. Writes <out prefix>-side.png, -front.png, -rear.png and -nose.png (straight on).
"""
import math
import sys

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
OBJ, MAP, OUT = args[0], args[1], args[2]
COLOURS = [tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) for h in args[3:7]]


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1,)


bpy.ops.wm.read_factory_settings(use_empty=True)


def paint(body, map_path):
    m = bpy.data.materials.new("paint")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.5
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(map_path)
    tex.image.colorspace_settings.name = "Non-Color"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex.outputs["Color"], sep.inputs["Color"])
    # base, then lay each zone colour over it by its channel.
    prev = nt.nodes.new("ShaderNodeRGB")
    prev.outputs[0].default_value = lin(COLOURS[0])
    prev_out = prev.outputs[0]
    for i, ch in enumerate(("Red", "Green", "Blue")):
        rgb = nt.nodes.new("ShaderNodeRGB")
        rgb.outputs[0].default_value = lin(COLOURS[i + 1])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(sep.outputs[ch], mix.inputs["Factor"])
        nt.links.new(prev_out, mix.inputs[6])
        nt.links.new(rgb.outputs[0], mix.inputs[7])
        prev_out = mix.outputs[2]
    nt.links.new(prev_out, bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    body.data.materials.clear()
    body.data.materials.append(m)
    for p in body.data.polygons:
        p.use_smooth = True


bodies = []
for obj, map_path in zip(OBJ.split(","), MAP.split(",")):
    bpy.ops.wm.obj_import(filepath=obj, forward_axis="Y", up_axis="Z")
    bodies.append(bpy.context.selected_objects[0])
    paint(bodies[-1], map_path)
body = bodies[0]

w = bpy.data.worlds.new("w")
bpy.context.scene.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.85, 0.92, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
bpy.context.collection.objects.link(sun)
sun.rotation_euler = (math.radians(55), math.radians(15), math.radians(60))
sun.data.energy = 3.0
s = bpy.context.scene
s.render.engine = "BLENDER_EEVEE"
s.render.resolution_x, s.render.resolution_y = 1600, 700

lo = Vector([min(v.co[i] for v in body.data.vertices) for i in range(3)])
hi = Vector([max(v.co[i] for v in body.data.vertices) for i in range(3)])
mid = (lo + hi) / 2


def shoot(name, loc, target, lens=35):
    cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    cam.data.lens = lens
    bpy.context.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.camera = cam
    s.render.filepath = f"{OUT}-{name}.png"
    bpy.ops.render.render(write_still=True)


# The car runs along Blender Y (game Z, front at +Y); its right side faces +X.
shoot("side", (mid.x + 22, mid.y, mid.z + 1.0), mid, 40)
shoot("front", (mid.x + 9, hi.y + 9, mid.z + 2.5), (mid.x, hi.y - 3, mid.z), 35)
shoot("rear", (mid.x - 9, lo.y - 9, mid.z + 2.5), (mid.x, lo.y + 3, mid.z), 35)
shoot("nose", (mid.x, hi.y + 14, mid.z + 0.3), (mid.x, hi.y, mid.z), 50)
