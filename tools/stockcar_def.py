"""Writes the D&RGW 39000-series stock car into RioGrande/Definitions.json: the car itself and its
"Rio Grande" scheme. The body is blender/stockcar.py's, fitted by RioGrande.dll (StockCar.cs);
the car rides on the game's 1937 AAR 40 ft boxcar for its end gear, on Andrews trucks, both as
the folio diagram (F-65): trucks 29'-4 3/4" apart, 42'-11" over the couplers' pulling faces,
88,000 lb capacity, 39,200 lb light weight.

The lettering follows the photo of narrow gauge 5706 at Chama (1999): black, the flying
"Rio Grande" in white on the high lettering board toward the B end, "D & R G W" and the number
on the low boards toward the A end. The boards are the diagram's: (y0, y1, z0, z1) on the +X
side in blender/stockcar.py's frame (+Y the B end), mirrored end for end on the -X side.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DEFS = os.path.join(HERE, "..", "RioGrande", "Definitions.json")
CAR = "jamesplotts/rgw-stock-car"
SCHEME = "jamesplotts/rgw-stock-car-rio-grande"
FT = 0.3048
RIGHT = [0, 0.707106769, 0, -0.707106769]  # facing +X
LEFT = [0, 0.707106769, 0, 0.707106769]    # facing -X
BOARD_X = 1.43  # the lettering boards' faces

# (key, content, style class, board (y0, y1, z0, z1), the decal's size inside it)
LETTERING = [
    ("script", "Image", "rgwStockScript", (2.58, 5.23, 2.68, 3.05), (2.5, 0.34)),
    ("mark", "Text", "lettering, rgwStockMark", (-4.56, -1.38, 1.91, 2.25), (3.0, 0.30)),
    ("number", "RoadNumber", "lettering, roadNumber", (-3.73, -2.25, 1.54, 1.71), (1.4, 0.16)),
]

STYLES = {
    "Renderer.body": {"color": "141414", "customize-color": "Body"},
    "Renderer.roof": {"color": "141414", "customize-color": "Roof"},
    "Renderer.frame": {"color": "101010", "customize-color": "Frame"},
    "Decal.lettering": {"color": "F2F2F2", "font-family": "serif", "customize-color": "Lettering"},
    "Decal.rgwStockMark": {"text": "D & R G W", "customize-text": "Reporting Mark"},
    "Decal.rgwStockScript": {"image": "jamesplotts/rgw-1939-flying.png", "color": "F2F2F2"},
}


def decal(name, content, style_class, pos, size, rot):
    d = {"kind": "Decal", "size": [size[0], size[1], 0.3], "content": content, "styleClass": style_class,
         "name": name, "transform": {"position": pos, "rotation": rot, "scale": [1, 1, 1]},
         "parent": None, "enabled": True}
    if content == "Image":
        d["image"] = None
    return d


def components():
    comps = {}
    for key, content, cls, (y0, y1, z0, z1), size in LETTERING:
        y, z = (y0 + y1) / 2, (z0 + z1) / 2
        # Blender's +Y (the B end) is the game's +Z; its Z up is the game's Y.
        comps[f"rgw-stock-{key}-1"] = decal(f"Rio Grande Stock Car {key.title()} 1", content, cls,
                                            [BOARD_X, round(z, 3), round(y, 3)], list(size), RIGHT)
        comps[f"rgw-stock-{key}-2"] = decal(f"Rio Grande Stock Car {key.title()} 2", content, cls,
                                            [-BOARD_X, round(z, 3), round(-y, 3)], list(size), LEFT)
    return comps


def main():
    with open(DEFS) as f:
        defs = json.load(f)
    objects = [o for o in defs["objects"] if o["identifier"] not in (CAR, SCHEME)]
    objects.append({
        "identifier": CAR,
        "metadata": {"name": "D&RGW 39000 Stock Car", "description": "D&RGW 40 ft stock car of 1937 (39000-39099), after the folio diagram",
                     "tags": [], "credits": "Modelled from the D&RGW freight car folio (F-65) by jamesplotts"},
        "definition": {
            "kind": "Car", "modelIdentifier": "rr/xm-1937-aar-40ft", "carType": "XM",
            "visibleInPlacer": True, "basePrice": 900, "baseRoadNumber": "39000",
            "weightEmpty": 39200, "truckIdentifier": "rr/truck.andrews.type-a",
            "loadSlots": [{"maximumCapacity": 88000.0, "loadUnits": "Pounds", "requiredLoadIdentifier": ""}],
            "truckSeparation": round((29 * 12 + 4.75) * 0.0254, 3),
            "length": round((42 * 12 + 11) * 0.0254, 3),
            "couplerHeight": 0.88, "airHosePosition": [-0.3465, 0.9282, 0.06], "brakeAnimations": [],
            "maximumCurveDegrees": 40.0, "defaultProperties": {},
            "styles": STYLES, "components": components(),
        },
    })
    objects.append({
        "identifier": SCHEME,
        "metadata": {"name": "Rio Grande", "description": "Black with the flying Rio Grande, as 5706", "tags": [], "credits": "jamesplotts"},
        "definition": {"kind": "CarStyle", "name": "Rio Grande", "carIdentifiers": [CAR], "styles": STYLES},
    })
    defs["objects"] = objects
    with open(DEFS, "w") as f:
        json.dump(defs, f, indent=2)
        f.write("\n")
    print(DEFS, len(objects), "objects")


if __name__ == "__main__":
    main()
