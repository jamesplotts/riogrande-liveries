"""Paint-map rules for tools/paintmap.py. Each takes the baked texel positions (game axes:
X to the right side, Y up, Z toward the front) and returns a zone per texel: 0 base colour,
1 color1, 2 color2, 3 color3.
"""
import numpy as np


def _frame(pos, used):
    p = pos[used]
    xmid = (p[:, 0].min() + p[:, 0].max()) / 2
    x = np.abs(pos[..., 0] - xmid)
    half = np.percentile(x[used], 99.5)
    y, z = pos[..., 1], pos[..., 2]
    # Where the flat side ends and the nose begins: the frontmost point still at full width.
    side = used & (x > half - 0.06)
    nose_start = np.percentile(z[side], 99.0)
    return x, y, z, half, nose_start


def _bands(y, centre, count, width, gap):
    """Stripes `width` thick with `gap` between, the group centred on `centre`."""
    total = count * width + (count - 1) * gap
    top = centre + total / 2
    out = np.zeros(y.shape, bool)
    for i in range(count):
        t = top - i * (width + gap)
        out |= (y <= t) & (y > t - width)
    return out


def freight_black_gold(pos, used, lower=1.72, rise=1.25):
    """Black carbody; three thin gold stripes along the lower sides that sweep up across the
    nose into a point under the headlight. Zone 1 is the gold."""
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    # On the nose the stripes climb toward the centreline.
    on_nose = z > nose_start
    k = np.clip(1 - x / half, 0, 1)
    centre = np.where(on_nose, lower + rise * np.sqrt(k), lower)
    zone[used & _bands(y - centre + lower, lower, 3, 0.07, 0.06)] = 1
    return zone


def passenger_gold_silver(pos, used, waist=2.2, roof=3.75):
    """Aspen gold carbody, silver roof (color1), four black stripes at the waist that wrap
    around the nose (color2)."""
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    zone[used & (y > roof)] = 1
    zone[used & _bands(y, waist, 4, 0.06, 0.05)] = 2
    return zone


def freight_black_gold_b(pos, used):
    """The B unit has no nose: the stripes run straight along its sides."""
    return freight_black_gold(pos, used, rise=0)


# The D&RGW black and orange freight F-units, as on Broadway Limited's 5561 (F7A) and its
# B unit. Heights in metres on the F7B model, scaled off the reference and checked in game:
# the top stripe starts just under the portholes' frames, and the louvre trim lines sit just outside
# the grille openings (3.04 to 3.68 m, found as gaps in the B unit's side).
# Lowered 0.07 m from the reference scaling so the top stripe clears the porthole's frame.
ORANGE_BANDS = [(2.18, 2.33), (1.99, 2.12), (1.81, 1.93), (1.45, 1.60)]
LOUVER_TRIM = (3.00, 3.72)
# On the nose: the black wing that carries the number boxes, from the top stripe up this far,
# and three thin black whiskers where the stripe gaps run onto the orange.
WING_TOP = 3.01
WHISKERS = [(2.12, 2.18), (1.93, 1.99), (1.75, 1.81)]
# The gold field behind the A unit's cab door that the "Rio Grande" lettering sits in: the
# three upper stripes filled in solid, half a metre behind the cab door ladder rail and rearward.
GOLD_FIELD = (0.94, 3.84)


def _in(y, bands):
    out = np.zeros(y.shape, bool)
    for lo, hi in bands:
        out |= (y >= lo) & (y < hi)
    return out


def _sides(y):
    trim = _in(y, [(t - 0.018, t + 0.018) for t in LOUVER_TRIM])
    return _in(y, ORANGE_BANDS) | trim


def bumblebee_b(pos, used):
    """B unit: black, the orange stripes and louvre trim along both sides. Zone 1 is orange."""
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    zone[used & _sides(y) & (x > half - 0.25)] = 1
    return zone


def bumblebee_a(pos, used, cab_rear=4.69, droop_from=6.19, droop=0.6, wing_droop=0.9, door=0.35, box=0.55):
    """A unit: as the B unit back to the cab door, with a solid gold field behind it for the
    lettering; the cab and nose orange, with a black wing
    under the windshield carrying the number boxes and narrowing toward the front, and three
    thin black whiskers that droop toward the front. Zone 1 is orange."""
    x, y, z, half, nose_start = _frame(pos, used)
    tip = z[used].max()
    t = np.clip((z - droop_from) / (tip - droop_from), 0, 1)
    u = y + droop * t * t
    zone = np.zeros(y.shape, np.uint8)
    body = used & (z <= cab_rear)
    zone[body & _sides(y) & (x > half - 0.25)] = 1
    field = body & (x > half - 0.25) & (z >= GOLD_FIELD[0]) & (z <= GOLD_FIELD[1]) \
        & (y >= ORANGE_BANDS[2][0]) & (y < ORANGE_BANDS[0][1])
    zone[field] = 1
    nose = used & (z > cab_rear)
    wing = (u >= ORANGE_BANDS[0][1]) & (y + wing_droop * t * t < WING_TOP) & (x > box)
    black = wing | (_in(u, WHISKERS) & (x > door))
    zone[nose & ~black] = 1
    return zone
