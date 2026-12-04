"""Lays out the herald (and, on boxcars, the waist stripes) for each freight car and writes
the mod's per-car decal data, its Data.rl and the cars each paint scheme offers itself to.

    python3 tools/placements.py

Car sizes come from tools/sideview.py renders of the game's own models: the top of the
side, the end of the body, and where the side sits (the X of the car's own lettering
decals). The herald goes clear of the car's lettering decals on the same side.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..", "RioGrande")
PACKS = os.path.expanduser("~/.local/share/Steam/steamapps/common/Railroader/Railroader_Data/"
                           "StreamingAssets/AssetPacks")
RIGHT = [0, 0.707106769, 0, -0.707106769]  # facing +X
LEFT = [0, 0.707106769, 0, 0.707106769]    # facing -X
FRONT = [0, 1, 0, 0]                       # facing +Z
REAR = [0, 0, 0, 1]                        # facing -Z

# pack dir: (identifier, kind, top of side, half length of body, door half width)
# pack dir: (identifier, sill, eave, half length of body, door half width). Sill and eave are
# the bottom and top of the side sheathing, measured from the model's outward-facing side faces.
BOXCARS = {
    "xm-1937-aar-40ft": ("rr/xm-1937-aar-40ft", 0.95, 4.10, 6.54, 1.0),
    "xm-boxcar01": ("rr/xm-boxcar01", 0.86, 4.18, 8.17, 1.3),
    "xm-boxcar02": ("rr/xm-boxcar02", 0.97, 3.88, 6.56, 1.0),
    "xm-boxcar03": ("rr/xm-boxcar03", 0.88, 3.69, 6.47, 1.0),
    "xm-boxcar04": ("rr/xm-boxcar04", 0.85, 4.01, 6.41, 1.0),
    "xm-boxcar05": ("rr/xm-boxcar05", 1.02, 3.50, 5.78, 0.9),
    "xm-sou-class-su-36ft": ("rr/xm-sou-class-su-36ft", 0.72, 3.66, 5.95, 0.9),
}
# Open cars: the flying Rio Grande centred along the side, clear of the lettering.
OPEN_CARS = {
    "gb-gondola01": ("rr/gb-gondola1", 2.22, 8.64),
    "gb-gondola02": ("rr/gb-gondola02", 2.40, 6.34),
    "gb-gondola03": ("rr/gb-gondola3", 2.16, 5.47),
    "gb-gondola04": ("rr/gb-gondola04", 2.18, 10.28),
    "gb-gondola05": ("rr/gb-gondola05", 2.30, 7.66),
    "gs-gondola06": ("rr/gs-gondola06", 2.59, 5.76),
    "hm-hopper02": ("rr/hm-hopper02", 3.50, 5.13),
    "hmr-hopper03": ("rr/hmr-hopper03", 3.55, 5.38),  # side top, below the roof edge
    "ht-hopper01": ("rr/ht-hopper01", 3.50, 6.66),
}
# Tank cars: the flying Rio Grande on the tank between the dome ladder and the end lettering,
# on the lettering's own band. (z, y, w, h) on the +X side, and the decal's X and depth, which
# follow the car's own decals (they project onto the round tank from inside it).
TANKS = {
    "tm-tankcar01": ("rr/tm-tankcar01", (1.62, 2.2, 2.0, 0.6), 0.88, 0.5),
    "tm-tankcar02": ("rr/tm-tankcar02", (2.2, 2.05, 3.0, 0.6), 0.98, 0.3),
    "tm-utccicc104": ("rr/tm-utccicc104", (1.98, 2.0, 2.7, 0.6), 1.01, 0.4),
}
# Cabooses: the flying Rio Grande takes the place of the game's railroad-name lettering (which
# the caboose scheme blanks), raised a little to clear the road number under it.
# pack: (identifier, (z, y, w, h) on the +X side, decal X)
CABOOSES = {
    "ne-caboose01": ("rr/ne-caboose01", (0.0, 1.95, 3.0, 0.6), 1.42),
    "ne-caboose02": ("rr/ne-caboose02", (0.0, 1.75, 2.6, 0.6), 1.48),
    # Its windows come down to just over the road number, so under the number.
    "ne-caboose03": ("rr/ne-caboose03", (0.0, 1.3, 2.4, 0.42), 1.48),
    # Under the windows, above the road numbers.
    "ne-usra-wood": ("rr/ne-usra-wood", (0.0, 1.7, 3.6, 0.5), 1.41),
}
# The Main Line cabooses' flying Rio Grande, clear of their stripes: (z, y, w, h).
CABOOSE_MAIN_HERALD = {
    "ne-caboose01": (0.0, 2.45, 3.0, 0.55),
    "ne-caboose02": (0.0, 2.1, 2.6, 0.5),
    "ne-caboose03": (0.0, 2.97, 2.2, 0.34),  # over the windows: the stripes are under the number
    "ne-usra-wood": (0.0, 2.88, 2.6, 0.36),  # the letterboard over the windows
}
# The Main Line cabooses' four stripes: (centre height, length). Under the windows and clear of
# the road number; on the late wooden caboose, whose windows come down low, under the number.
CABOOSE_STRIPES = {
    "ne-caboose01": (1.93, 7.28),
    "ne-caboose02": (1.62, 8.0),
    "ne-caboose03": (1.25, 8.24),
    "ne-usra-wood": (1.72, 7.24),
}
# Locomotives: the flying Rio Grande on the side between the portholes, in place of the
# game's railroad-name lettering. identifier: (pack dir, (z, y, w, h) on the +X side, decal X)
LOCOS = {
    # Centred between the portholes (at -3.81 and 2.59 m, the same on both sides): the A unit
    # isn't symmetric end to end, so its far side's herald isn't mirrored front to back.
    "rr/ld-f7a": ("ld-f7", (-0.61, 2.85, 4.8, 0.87), 1.5),
    "rr/ld-f7b": ("ld-f7", (0.96, 2.85, 2.5, 0.46), 1.52),  # between its middle and front portholes
}
# In the gold field just behind the cab door ladder rail (tools/schemes.py GOLD_FIELD), on both
# sides: the unit isn't symmetric end to end, so the far side isn't mirrored front to back.
BROADWAY_SCRIPT = {"rr/ld-f7a": (2.39, 2.07, 2.6, 0.47)}
# The Prospector's, in the same field but centred on its top three lines (tools/schemes.py
# PROSPECTOR_LINES), which the bottom line runs on under.
PROSPECTOR_SCRIPT = {"rr/ld-f7a": (2.39, 2.10, 2.6, 0.47)}
# The single stripe units' "Rio Grande", low on the side and down in the gold panel that breaks
# the stripe (tools/schemes.py SINGLE_STRIPE_FIELD), its front end just past the front
# porthole, about a door's width behind the cab door, as on 5544.
SINGLE_STRIPE_SCRIPT = {"rr/ld-f7a": (1.40, 2.02, 3.1, 0.56)}
# The side grilles above the portholes, from the rear to just behind the cab on the A unit and
# the full length on the B: (z centre, length). They're the same on both sides. The game has no
# style for them, so the Prospector blacks them with a decal.
GRILLES = {"rr/ld-f7a": (-1.55, 10.80), "rr/ld-f7b": (0.0, 13.90)}
GRILLE_Y, GRILLE_H, GRILLE_X = 3.353, 0.66, 1.55
# The GP9's early scheme: the flying "Rio Grande" on the long hood's orange panel (tools/schemes.py
# GP9_PANEL), on both sides at the same place, and across its short hood's orange front, under
# the number boards, and the same on the long hood's rear end. (z, y, w, h), the hood side's X,
# and the end scripts' (w, h, y, front z, rear z); the script's box is as wide as the picture
# at that height, or it is cut off.
GP9 = {"rr/ld-gp9": ("ld-gp9", (-2.3, 3.27, 3.2, 0.42), 0.93, (1.0, 0.17, 3.26, 7.28, -7.258))}
# The SD7's early scheme: same layout as the GP9, scaled to the SD7's hood (tools/schemes.py
# SD7_PANEL) and ends.
SD7 = {"rr/ld-sd7": ("ld-sd7", (-2.3, 3.19, 3.2, 0.42), 0.92, (0.96, 0.16, 3.23, 8.31, -8.31))}
# The SW1 switcher scheme, after NW2 100 in 1963: the flying "Rio Grande" a little behind the
# middle of the hood, "D&RGW" under the cab number, and the number low on the front, here on
# the step box under the hood's front. The number's text is blank in the car's base style, so
# only a scheme that asks for it (RioGrande/Patcher.cs StyleTextPatch) shows it. (z, y, w, h)
# on the hood side, the hood's X, the mark's (z, y, w, h) on the cab side, the cab's X, and the
# front number's (w, h, y, z).
# Passenger cars: a longer letterboard for the Rio Grande passenger scheme, whose extended
# "DENVER & RIO GRANDE WESTERN" is too small on the game's (5 m on the wood and steel coaches, 3 m
# on the baggage car). It shows only under that scheme; there the game's own letterboard decals
# (tagged rgwGameName) are blanked; the heavyweights list their components, which the game keys
# by their names slugged ("Left Lettering" is left-lettering). identifier: (pack dir, the game's letterboard decals, our
# length, height, y, side X): the y and X as the game's, the length close to the car's ends and
# the height about half again the game's, for bigger letters.
PASSENGER = {
    "rr/pb-pullman-lw-wood-19xx": ("pb-pullman-lw-wood-19xx", ("left-decal", "right-decal"), 19.0, 0.75, 3.189, 1.54),
    "rr/pb-pullman-heavyweight-early": ("pb-pullman-heavyweight-early", ("left-lettering", "right-lettering"), 22.0, 1.08, 3.159, 1.544),
    "rr/pbo-pullman-heavyweight-early": ("pb-pullman-heavyweight-early", ("left-lettering", "right-lettering"), 22.0, 1.08, 3.159, 1.544),
    "rr/pb-osgbrad-lightweight-steel-1915": ("pb-osgbrad-lightweight-steel-1915", ("left-decal-lettering", "right-decal-lettering"), 23.0, 0.66, 3.25, 1.555),
    "rr/cbs-baggage01": ("cbs-baggage01", ("lettering-1", "lettering"), 18.0, 0.54, 3.162, 1.519),
}
SW1 = {"rr/ld-sw1": ("ld-sw1", (0.6, 2.2, 2.3, 0.42), 1.05, (-3.06, 1.99, 0.8, 0.09), 1.5, (0.9, 0.46, 1.61, 4.88))}
# Covered hoppers lettered in the Action Road era: (z, y, w, h) on the +X side.
ACTION_ROAD = {"hmr-hopper03": (0.9, 2.7, 4.2, 1.45)}


def definition(pack):
    with open(os.path.join(PACKS, pack, "Definitions.json")) as f:
        for o in json.load(f)["objects"]:
            if "carType" in o["definition"]:
                return o["definition"]


def side_decals(d):
    comps = d["components"]
    comps = comps.values() if isinstance(comps, dict) else comps
    return [c for c in comps if c.get("kind") == "Decal" and abs(c["transform"]["position"][0]) > 0.9]


def side_x(d):
    xs = [abs(c["transform"]["position"][0]) for c in side_decals(d)]
    return max(xs)


def rects_right(d):
    """The car's own lettering on its +X side as (z0, z1, y0, y1)."""
    out = []
    for c in side_decals(d):
        x, y, z = c["transform"]["position"]
        if x > 0:
            w, h = c["size"][0], c["size"][1]
            out.append((z - w / 2, z + w / 2, y - h / 2, y + h / 2))
    return out


def overlap(a, b):
    dz = min(a[1], b[1]) - max(a[0], b[0])
    dy = min(a[3], b[3]) - max(a[2], b[2])
    return max(dz, 0) * max(dy, 0)


def boxcar_layout(sill, eave, half, door):
    """Herald between the door and the end, in the same proportions as on the 1937 car as
    approved in game: centred 63% of the way up the side, half the side's height tall; the
    1948 stripes 32% of the way up."""
    span = eave - sill
    zend, zdoor = half - 0.5, door + 0.25
    w = min(3.4, zend - zdoor)
    z = (zend + zdoor) / 2
    h = min(1.6, 0.51 * span)
    y = min(sill + 0.635 * span, eave - 0.3 - h / 2)
    stripes = (sill + 0.317 * span, 2 * half - 0.3)
    return (z, y, w, h), stripes


def open_layout(pack, top, half, d):
    w, h = min(4.0, 2 * half - 2.4), 0.8
    y = top - 0.7
    rects = rects_right(d)
    best = None
    steps = int((half - w / 2 - 0.6) * 10)
    for i in range(-steps, steps + 1):
        z = i / 10
        cost = sum(overlap((z - w / 2, z + w / 2, y - h / 2, y + h / 2), r) for r in rects)
        key = (round(cost, 3), abs(z))
        if best is None or key < best[0]:
            best = (key, z)
    return (best[1], y, w, h), None


def decal(name, cls, size, pos, rot):
    return {"kind": "Decal", "size": size, "content": "Image", "image": None, "styleClass": cls,
            "name": name, "transform": {"position": pos, "rotation": rot, "scale": [1, 1, 1]},
            "parent": None, "enabled": True}


def components(x, herald, stripes):
    z, y, w, h = herald
    out = {
        "rgw-herald-1": decal("Rio Grande Herald 1", "rgwHerald", [round(w, 3), round(h, 3), 0.3],
                              [x, round(y, 3), round(z, 3)], RIGHT),
        "rgw-herald-2": decal("Rio Grande Herald 2", "rgwHerald", [round(w, 3), round(h, 3), 0.3],
                              [-x, round(y, 3), round(-z, 3)], LEFT),
    }
    if stripes:
        sy, ln = stripes
        out["rgw-stripes-1"] = decal("Rio Grande Stripes 1", "rgwStripes", [round(ln, 3), 0.3, 0.3], [x, round(sy, 3), 0], RIGHT)
        out["rgw-stripes-2"] = decal("Rio Grande Stripes 2", "rgwStripes", [round(ln, 3), 0.3, 0.3], [-x, round(sy, 3), 0], LEFT)
    return out


def main():
    data_dir = os.path.join(MOD, "Data")
    placements, merges = {}, []
    boxcars, open_cars = [], []
    for pack, (ident, sill, eave, half, door) in BOXCARS.items():
        d = definition(pack)
        herald, stripes = boxcar_layout(sill, eave, half, door)
        if ident == "rr/xm-1937-aar-40ft":
            herald, stripes = (3.6, 2.95, 3.4, 1.6), (1.95, 12.4)  # as approved in game
        placements[ident] = {"herald": herald, "stripes": stripes}
        boxcars.append((pack, ident, d, components(round(side_x(d), 3), herald, stripes)))
    for pack, (ident, top, half) in OPEN_CARS.items():
        d = definition(pack)
        herald, _ = open_layout(pack, top, half, d)
        placements[ident] = {"herald": herald}
        comps = components(round(side_x(d), 3), herald, None)
        if pack in ACTION_ROAD:
            # The covered hopper's own slot for the wordmark-over-slogan of the gray
            # Action Road scheme: toward the end away from the reporting marks.
            x = round(side_x(d), 3)
            z, y, w, h = ACTION_ROAD[pack]
            comps["rgw-action-1"] = decal("Rio Grande Action Road 1", "rgwActionHerald", [w, h, 0.3], [x, y, z], RIGHT)
            comps["rgw-action-2"] = decal("Rio Grande Action Road 2", "rgwActionHerald", [w, h, 0.3], [-x, y, -z], LEFT)
        open_cars.append((pack, ident, d, comps))
    tanks = []
    for pack, (ident, herald, x, depth) in TANKS.items():
        z, y, w, h = herald
        placements[ident] = {"herald": herald}
        tanks.append((pack, ident, None, {
            "rgw-herald-1": decal("Rio Grande Herald 1", "rgwHerald", [w, h, depth], [x, y, z], RIGHT),
            "rgw-herald-2": decal("Rio Grande Herald 2", "rgwHerald", [w, h, depth], [-x, y, -z], LEFT),
        }))
    for pack, (ident, herald, x) in CABOOSES.items():
        z, y, w, h = herald
        sy, ln = CABOOSE_STRIPES[pack]
        mz, my, mw, mh = CABOOSE_MAIN_HERALD[pack]
        placements[ident] = {"herald": herald, "stripes": (sy, ln)}
        comps = {
            "rgw-herald-1": decal("Rio Grande Herald 1", "rgwHerald", [w, h, 0.3], [x, y, z], RIGHT),
            "rgw-herald-2": decal("Rio Grande Herald 2", "rgwHerald", [w, h, 0.3], [-x, y, -z], LEFT),
            "rgw-main-herald-1": decal("Rio Grande Main Line Herald 1", "rgwCabooseHerald", [mw, mh, 0.3], [x, my, mz], RIGHT),
            "rgw-main-herald-2": decal("Rio Grande Main Line Herald 2", "rgwCabooseHerald", [mw, mh, 0.3], [-x, my, -mz], LEFT),
            "rgw-stripes-1": decal("Rio Grande Stripes 1", "rgwCabooseStripes", [ln, 0.36, 0.3], [x, sy, 0], RIGHT),
            "rgw-stripes-2": decal("Rio Grande Stripes 2", "rgwCabooseStripes", [ln, 0.36, 0.3], [-x, sy, 0], LEFT),
        }
        tanks.append((pack, ident, None, comps))
    for ident, (pack, herald, x) in LOCOS.items():
        z, y, w, h = herald
        placements[ident] = {"herald": herald}
        comps = {
            "rgw-herald-1": decal("Rio Grande Herald 1", "rgwHerald", [w, h, 0.3], [x, y, z], RIGHT),
            "rgw-herald-2": decal("Rio Grande Herald 2", "rgwHerald", [w, h, 0.3], [-x, y, z if ident == "rr/ld-f7a" else -z], LEFT),
        }
        gz, gl = GRILLES[ident]
        comps["rgw-grilles-1"] = decal("Rio Grande Grilles 1", "rgwGrilles", [gl, GRILLE_H, 0.3], [GRILLE_X, GRILLE_Y, gz], RIGHT)
        comps["rgw-grilles-2"] = decal("Rio Grande Grilles 2", "rgwGrilles", [gl, GRILLE_H, 0.3], [-GRILLE_X, GRILLE_Y, gz], LEFT)
        if ident in BROADWAY_SCRIPT:
            # The black and orange units' "Rio Grande" sits over the stripes toward the cab.
            z, y, w, h = BROADWAY_SCRIPT[ident]
            comps["rgw-stripe-script-1"] = decal("Rio Grande Stripe Script 1", "rgwStripeScript", [w, h, 0.3], [x, y, z], RIGHT)
            comps["rgw-stripe-script-2"] = decal("Rio Grande Stripe Script 2", "rgwStripeScript", [w, h, 0.3], [-x, y, z], LEFT)
            # And small on the nose, under the top headlight and just over the hatch, a little
            # wider than the hatch's handrails.
            comps["rgw-nose-script"] = decal("Rio Grande Nose Script", "rgwNoseScript", [1.1, 0.22, 0.4], [0, 2.86, 7.33], FRONT)
        if ident in PROSPECTOR_SCRIPT:
            z, y, w, h = PROSPECTOR_SCRIPT[ident]
            comps["rgw-prospector-script-1"] = decal("Rio Grande Prospector Script 1", "rgwProspectorScript", [w, h, 0.3], [x, y, z], RIGHT)
            comps["rgw-prospector-script-2"] = decal("Rio Grande Prospector Script 2", "rgwProspectorScript", [w, h, 0.3], [-x, y, z], LEFT)
        if ident in SINGLE_STRIPE_SCRIPT:
            z, y, w, h = SINGLE_STRIPE_SCRIPT[ident]
            comps["rgw-single-stripe-script-1"] = decal("Rio Grande Single Stripe Script 1", "rgwSingleStripeScript", [w, h, 0.3], [x, y, z], RIGHT)
            comps["rgw-single-stripe-script-2"] = decal("Rio Grande Single Stripe Script 2", "rgwSingleStripeScript", [w, h, 0.3], [-x, y, z], LEFT)
        tanks.append((pack, ident, None, comps))
    for ident, (pack, (z, y, w, h), x, (nw, nh, ny, nz, rz)) in GP9.items():
        tanks.append((pack, ident, None, {
            "rgw-gp9-script-1": decal("Rio Grande GP9 Script 1", "rgwGp9Script", [w, h, 0.3], [x, y, z], RIGHT),
            "rgw-gp9-script-2": decal("Rio Grande GP9 Script 2", "rgwGp9Script", [w, h, 0.3], [-x, y, z], LEFT),
            # The ends curve back toward their corners (0.2 m behind the face at the script's
            # ends), so the scripts project deep enough to reach.
            "rgw-gp9-nose-script": decal("Rio Grande GP9 Nose Script", "rgwGp9NoseScript", [nw, nh, 1.0], [0, ny, nz], FRONT),
            # The long hood's end has the short hood's front design too, script and all.
            "rgw-gp9-rear-script": decal("Rio Grande GP9 Rear Script", "rgwGp9NoseScript", [nw, nh, 1.0], [0, ny, rz], REAR),
        }))
    for ident, (pack, (z, y, w, h), x, (nw, nh, ny, nz, rz)) in SD7.items():
        tanks.append((pack, ident, None, {
            "rgw-sd7-script-1": decal("Rio Grande SD7 Script 1", "rgwSd7Script", [w, h, 0.3], [x, y, z], RIGHT),
            "rgw-sd7-script-2": decal("Rio Grande SD7 Script 2", "rgwSd7Script", [w, h, 0.3], [-x, y, z], LEFT),
            "rgw-sd7-nose-script": decal("Rio Grande SD7 Nose Script", "rgwSd7NoseScript", [nw, nh, 1.0], [0, ny, nz], FRONT),
            "rgw-sd7-rear-script": decal("Rio Grande SD7 Rear Script", "rgwSd7NoseScript", [nw, nh, 1.0], [0, ny, rz], REAR),
        }))
    base_styles = {}  # the car's own styles for our decals, under every scheme
    for ident, (pack, (z, y, w, h), x, (mz, my, mw, mh), cx, (nw, nh, ny, nz)) in SW1.items():
        number = decal("Rio Grande Front Number", "rgwFrontNumber", [nw, nh, 0.2], [0, ny, nz], FRONT)
        number["content"] = "RoadNumber"
        number["contentReference"] = number.pop("image")
        base_styles[ident] = {"Decal.rgwFrontNumber": {"text": ""}}
        tanks.append((pack, ident, None, {
            "rgw-sw1-front-number": number,
            "rgw-sw1-script-1": decal("Rio Grande SW1 Script 1", "rgwSw1Script", [w, h, 0.3], [x, y, z], RIGHT),
            "rgw-sw1-script-2": decal("Rio Grande SW1 Script 2", "rgwSw1Script", [w, h, 0.3], [-x, y, z], LEFT),
            "rgw-sw1-mark-1": decal("Rio Grande SW1 Mark 1", "rgwSw1Mark", [mw, mh, 0.1], [cx, my, mz], RIGHT),
            "rgw-sw1-mark-2": decal("Rio Grande SW1 Mark 2", "rgwSw1Mark", [mw, mh, 0.1], [-cx, my, mz], LEFT),
        }))
    for ident, (pack, game, length, h, y, x) in PASSENGER.items():
        comps = {}
        for side, key in ((-1, "rgw-letterboard-1"), (1, "rgw-letterboard-2")):
            board = decal("Rio Grande Letterboard " + key[-1], "lettering, rgwLetterboard", [length, h, 0.1],
                          [side * x, y, 0], RIGHT if side > 0 else LEFT)
            board["content"] = "RailroadName"
            board.pop("image")
            comps[key] = board
        for key in game:
            comps[key] = {"styleClass": "lettering, railroadName, rgwGameName"}
        base_styles[ident] = {"Decal.rgwLetterboard": {"text": ""}}
        tanks.append((pack, ident, None, comps))
    for pack, ident, d, comps in boxcars + open_cars + tanks:
        name = ident.split("/")[1]
        # Once loaded, every car's components are keyed by name (the game turns the older
        # cars' lists into the same shape), so a merge adds ours alongside.
        body = {"definition": {"components": comps}}
        if ident in base_styles:
            body["definition"]["styles"] = base_styles[ident]
        merges.append((ident, name))
        with open(os.path.join(data_dir, name + ".json"), "w") as f:
            json.dump(body, f, indent=2)
            f.write("\n")
    lines = ["import json", "",
             "// Adds the empty herald (and boxcar stripe) decals to each car. They show nothing",
             "// until a Rio Grande paint scheme gives them a picture.",
             "func modifyDefinitions(definitions) {"]
    for ident, name in merges:
        lines.append(f'    definitions.merge("{ident}", json.load("Data/{name}.json"))')
    lines += ["}", ""]
    with open(os.path.join(MOD, "Scripts", "Data.rl"), "w") as f:
        f.write("\n".join(lines))
    # Boxcar schemes go on every boxcar; the flying schemes also go on gondolas and hoppers.
    path = os.path.join(MOD, "Definitions.json")
    with open(path) as f:
        defs = json.load(f)
    box_ids = [b[1] for b in boxcars]
    open_ids = [o[1] for o in open_cars]
    for o in defs["objects"]:
        if not o["identifier"].startswith("jamesplotts/rgw-boxcar"):
            continue  # schemes for one kind of car keep their own list
        flying = o["identifier"] in ("jamesplotts/rgw-boxcar-1939", "jamesplotts/rgw-boxcar-speed")
        o["definition"]["carIdentifiers"] = box_ids + (open_ids if flying else [])
    with open(path, "w") as f:
        json.dump(defs, f, indent=2)
        f.write("\n")
    # A pack's script only sees definitions from the packs it requires.
    path = os.path.join(MOD, "Info.json")
    with open(path) as f:
        info = json.load(f)
    packs = []
    for pack in list(BOXCARS) + list(OPEN_CARS) + list(TANKS) + list(CABOOSES) + sorted({p for p, _, _ in LOCOS.values()} | {g[0] for g in GP9.values()} | {g[0] for g in SD7.values()} | {g[0] for g in SW1.values()} | {g[0] for g in PASSENGER.values()}):
        with open(os.path.join(PACKS, pack, "Info.json")) as f:
            packs.append(json.load(f)["identifier"])
    info["dependencies"]["required"] = ["rr/game >=0.6.0"] + packs
    with open(path, "w") as f:
        json.dump(info, f, indent=2)
        f.write("\n")
    with open(os.path.join(HERE, "..", "reference", "placements.json"), "w") as f:
        json.dump(placements, f, indent=1)
    for k, v in placements.items():
        print(k, [round(a, 2) for a in v["herald"]], v.get("stripes"))


if __name__ == "__main__":
    main()
