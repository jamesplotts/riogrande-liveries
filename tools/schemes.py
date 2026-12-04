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
# The black porthole band's top edge, where it runs on to the number boxes on the nose.
WING_TOP = 2.99  # level with the grille trim line's bottom edge as it reads in game
WHISKERS = [(2.12, 2.18), (1.93, 1.99)]  # the thin black lines between the top three stripes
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


def bumblebee_a(pos, used, cab_rear=4.69, lines=((7.51, 2.0), (7.38, 1.67)), stripe_from=7.25, corner=1.2, box=0.8):
    """A unit: as the B unit back to the cab door, with a solid gold field behind it for the
    lettering; forward of the door, gold, with the black porthole band running straight on to
    a rounded end around each number box, the three thin black lines and the wide black stripe
    curving down in arcs (all about one centre) to end on the bottom gold stripe, and that
    stripe running on across the nose with black below it. Zone 1 is gold."""
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    body = used & (z <= cab_rear)
    zone[body & _sides(y) & (x > half - 0.25)] = 1
    field = body & (x > half - 0.25) & (z >= GOLD_FIELD[0]) & (z <= GOLD_FIELD[1]) \
        & (y >= ORANGE_BANDS[2][0]) & (y < ORANGE_BANDS[0][1])
    zone[field] = 1

    nose = used & (z > cab_rear)
    bottom_lo, bottom_hi = ORANGE_BANDS[3]
    black = y < bottom_lo
    # The porthole band: straight on, with a rounded end around the number box.
    band_lo, band_hi = ORANGE_BANDS[0][1], WING_TOP
    mid, r = (band_lo + band_hi) / 2, (band_hi - band_lo) / 2
    cap = r - np.sqrt(np.clip(r * r - (y - mid) ** 2, 0, None))
    black |= (y >= band_lo) & (y < band_hi) & (x > box + cap)
    # The lines and the wide stripe curve down in arcs measured around the nose: along the side,
    # then across the front from where it turns (the front is nearly flat, so length alone can't
    # place anything on it). The thin lines land on the bottom stripe just outside the hatch's
    # handrails (the lower one, curving down from the same place, ends further out, so it
    # is steeper); the wide stripe ends on the side of the nose.
    p = z + np.clip(corner - x, 0, None)
    # (where the arc ends less its drop, stretch): the top thin line sweeps twice as wide as it drops.
    arcs = [(lo, hi, start, stretch) for (lo, hi), (start, stretch) in zip(WHISKERS, lines)] + [(bottom_hi, ORANGE_BANDS[2][0], stripe_from, 1.0)]
    for lo, hi, start, stretch in arcs:
        r = hi - bottom_hi
        d = np.clip(p - (start + r - stretch * r), 0, None) / stretch
        top = bottom_hi + np.sqrt(np.clip((hi - bottom_hi) ** 2 - d * d, 0, None))
        low = bottom_hi + np.sqrt(np.clip((lo - bottom_hi) ** 2 - d * d, 0, None))
        black |= (y >= low) & (y < top)
    zone[nose & ~black] = 1
    return zone


# The D&RGW "Prospector" passenger F-units (as on 5521 at Glenwood Springs): aspen gold
# sides, silver roof and lower sides, four black lines under the portholes that run down the
# nose to meet in a point on its centreline. Zones: 0 gold, 1 silver, 2 black, 3 the grilles (flat black).
PROSPECTOR_CENTRES = [2.30, 2.10, 1.90, 1.70]
PROSPECTOR_WIDTH = 0.09
PROSPECTOR_LINES = [(c - PROSPECTOR_WIDTH / 2, c + PROSPECTOR_WIDTH / 2) for c in PROSPECTOR_CENTRES]
PROSPECTOR_SILVER_TOP = PROSPECTOR_LINES[-1][0]  # the silver runs up to the bottom line
PROSPECTOR_ROOF = 3.72  # the grille openings' top edge; the grilles are black decals
PROSPECTOR_BORDER = 0.035  # the thin black line between the gold and the silver roof
# The side grilles' openings, along the car as the black grille decals cover them
# (tools/placements.py GRILLES: centre and length). The decals fade out on the louvres'
# slanted slats, so the slats and the louvres set back behind them are painted here too, in
# zone 3 (color3), which the scheme sets to a flat black apart from the glossy black lines.
PROSPECTOR_GRILLES = {"a": (-1.55, 10.80), "b": (0.0, 13.90)}
PROSPECTOR_GRILLE_Y = (3.03, 3.69)


def _prospector_slats(zone, used, x, y, z, unit):
    centre, length = PROSPECTOR_GRILLES[unit]
    lo, hi = PROSPECTOR_GRILLE_Y
    zone[used & (x > 0.6) & (y > lo) & (y < hi) & (np.abs(z - centre) < length / 2)] = 3


def _prospector_roof(zone, used, x, y, z, cab=None, top=4.28, roof_zone=1):
    """The silver roof above the grilles, edged in a thin black line. On the A unit the gold
    cab roof comes back over it: `cab` is (z at the roof's centreline, z where it meets the
    grille line, the cab door's rear edge). The division runs in a straight line from each grille
    line up over the roof to a V on the centreline, measured over the roof from its top."""
    w = PROSPECTOR_BORDER
    if cab is None:
        behind, border = np.ones(y.shape, bool), np.zeros(y.shape, bool)
    else:
        centre, sides = cab
        around = x + (top - y)  # across, then down: about the distance over the curved roof
        whole = np.percentile(x[used & (np.abs(y - PROSPECTOR_ROOF) < 0.05)], 50) + top - PROSPECTOR_ROOF
        division = centre - (centre - sides) * np.clip(around / whole, 0, 1)
        ahead = (division - z) / np.sqrt(1 + ((centre - sides) / whole) ** 2)
        behind = ahead > 0
        border = behind & (ahead < w) & (y > PROSPECTOR_ROOF)
    border |= behind & (np.abs(y - PROSPECTOR_ROOF) < w / 2)
    zone[used & behind & (y > PROSPECTOR_ROOF)] = roof_zone
    zone[used & border] = 2


def prospector_b(pos, used, lines=PROSPECTOR_LINES, roof_zone=1):
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    _prospector_roof(zone, used, x, y, z, roof_zone=roof_zone)
    zone[used & (y < PROSPECTOR_SILVER_TOP)] = 1
    zone[used & _in(y, lines) & (x > half - 0.25)] = 2
    _prospector_slats(zone, used, x, y, z, "b")
    return zone


def prospector_a(pos, used, cab_rear=4.69, cab_roof=(4.85, 3.9), slope_from=5.6, drop=0.2, silver_end=7.15, belt=(1.40, 6.2), corner=1.2,
                 number=(6.99, 2.6), box=(0.42, 0.2), lines=PROSPECTOR_LINES, field=GOLD_FIELD, break_all=False,
                 field_line=0.0, roof_zone=1):
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    side = x > half - 0.25
    body = used & (z <= cab_rear)
    _prospector_roof(zone, used, x, y, z, cab_roof, roof_zone=roof_zone)
    zone[body & (y < PROSPECTOR_SILVER_TOP)] = 1
    field = (z >= field[0]) & (z <= field[1])
    # The herald's field breaks the top three lines; the bottom one runs on under it (unless
    # `break_all`, when the field breaks every line).
    broken = lines if break_all else lines[:-1]
    zone[body & side & _in(y, broken) & ~field] = 2
    zone[body & side & _in(y, lines[len(broken):])] = 2
    # A thin black line `field_line` deep along the top of the silver, under the field.
    zone[body & side & field & (y >= PROSPECTOR_SILVER_TOP) & (y < PROSPECTOR_SILVER_TOP + field_line)] = 2

    nose = used & (z > cab_rear)
    p = z + np.clip(corner - x, 0, None)  # measured around the nose: along the side, then across
    # The lines stay parallel and curve down toward the front, each meeting its mirror on the
    # centreline in a V, with a strip of gold left under the bottom one.
    tip = np.median(p[nose & (x < 0.05) & (y < 1.7)])
    t = np.clip((p - slope_from) / (tip - slope_from), 0, 1)
    fall = drop * t * t
    on_lines = _in(y + fall, lines)
    # The silver under them runs forward between the bottom line and the pilot's black belt to
    # a rounded end on the side of the nose.
    silver_top = PROSPECTOR_SILVER_TOP - fall
    belt_top, belt_from = belt
    centre = (silver_top + belt_top) / 2
    r = (silver_top - belt_top) / 2
    end = silver_end - r + np.sqrt(np.clip(r * r - (y - centre) ** 2, 0, None))
    zone[nose & (y < silver_top) & (y >= belt_top) & (p < end)] = 1
    # Under the belt's height the body is silver, then black where the belt (which starts at
    # 6.45 m) is carried back over the body's sloping foot to a square end.
    zone[nose & (y < belt_top)] = np.where(z[nose & (y < belt_top)] >= belt_from, 2, 1)
    zone[nose & on_lines] = 2
    # A black box behind each front number board.
    nz, ny = number
    zone[nose & (np.abs(z - nz) < box[0]) & (np.abs(y - ny) < box[1]) & (x > 0.9)] = 2
    _prospector_slats(zone, used, x, y, z, "a")
    return zone


# The D&RGW's later single stripe F-units (as on 5544 and its B units): the Prospector with one
# deeper line in place of its four, so gold over silver split by one black stripe that runs down the nose to
# its V on the centreline, the same silver roof and nose ends, and black grilles. Under the
# "Rio Grande" on the A unit's sides a gold panel breaks the stripe, the script sitting down in
# it: the panel runs a little past the script's ends (tools/placements.py SINGLE_STRIPE_SCRIPT),
# with a thin black line along the top of the silver under it. The roof is black where the
# Prospector's is silver (zone 2, the stripe's black), and the top of the nose is silver.
# The stripe is twice the depth of a Prospector line: 0.17 m (scaled off the reference against
# the porthole), on the silver.
SINGLE_STRIPE = [(PROSPECTOR_SILVER_TOP, PROSPECTOR_SILVER_TOP + 0.17)]
SINGLE_STRIPE_FIELD = (-0.20, 3.00)
SINGLE_STRIPE_FIELD_LINE = 0.05


def single_stripe_a(pos, used):
    zone = prospector_a(pos, used, lines=SINGLE_STRIPE, field=SINGLE_STRIPE_FIELD, break_all=True,
                        field_line=SINGLE_STRIPE_FIELD_LINE, roof_zone=2)
    _nose_top_silver(zone, pos, used)
    return zone


def _nose_top_silver(zone, pos, used, start=5.85, cut=3.2, width=1.45, lamp=(3.25, 0.36, 7.1)):
    """The top of the nose silver: everything on it above `cut` from the windshields' foot
    forward, which, as the nose rounds off, curves back toward the cab at the sides and leaves
    a rim of gold along its edges; the top headlight's housing (centred `lamp[0]` up, `lamp[1]`
    round, forward of `lamp[2]`) stays gold."""
    x, y, z, half, nose_start = _frame(pos, used)
    housing = (np.hypot(x, y - lamp[0]) < lamp[1]) & (z > lamp[2])
    zone[used & (z > start) & (y > cut) & (y < 3.66) & (x < width) & ~housing] = 1


def single_stripe_b(pos, used):
    return prospector_b(pos, used, lines=SINGLE_STRIPE, roof_zone=2)


# The D&RGW GP9s' first scheme (5901 at Denver in 1959 and Salt Lake City in 1961): black, with
# three orange stripes split by thin black lines and an orange stripe along the hood's foot, two
# thin orange lines higher up, an orange panel for the "Rio Grande" on the long hood, and an
# orange short hood front that the black fields wrap on to and end in rounded ends. Heights in
# metres, scaled off the photos against the hood's height. Zone 1 is orange.
GP9_STRIPES = [(2.39, 2.51), (2.21, 2.35), (2.01, 2.16), (1.57, 1.74)]
GP9_LINES = [(3.24, 3.30), (3.73, 3.79)]
# The black between the orange that runs on to the short hood front: the field under the lower
# thin line, the two thin lines between the stripes and the band above the bottom stripe.
GP9_BLACK = [(2.51, 3.24), (2.35, 2.39), (2.16, 2.21), (1.74, 2.01)]
# z, y of the long hood's lettering panel: 2.9 m long, centred on the lower thin line.
GP9_PANEL = ((-3.75, -0.85), (2.995, 3.545))
GP9_CAB = (2.70, 4.74)  # the cab's rear and front walls


def _texel_reach(y, used):
    """Half of each texel's height on the body: how far past a band's edge it can still touch it."""
    dy = np.zeros(y.shape)
    for axis in (0, 1):
        d = np.abs(np.diff(y, axis=axis))
        ok = used & np.roll(used, -1, axis=axis)
        ok = ok[:-1, :] if axis == 0 else ok[:, :-1]
        d = np.where(ok & (d < 0.2), d, 0)  # not across a seam to another part of the body
        pad = ((0, 1), (0, 0)) if axis == 0 else ((0, 0), (0, 1))
        dy = np.maximum(dy, np.pad(d, pad))
    return dy / 2


# The GP9's orange is zone 2 (color2), not 1: with the game's Rio Grande frame map in use (so that
# its frame and end plates take our frame map, RioGrande.dll), the GP9 script paints the fuel
# tanks color1, which stays black.
GP9_ORANGE = 2
GP9_ENDS = (7.28, -7.258)  # the short hood's front face and the long hood's rear face
GP9_WALK = (2.15, 2.32)  # the height of the raised walkway's top beside the cab


def gp9_early(pos, used, corner_from=1.39, corner=0.95, face=0.20, wrap_end=0.6, face_top=3.48):
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    # Between its walls the cab is striped only on its sides; the walls themselves (the rear one
    # at 2.72 m, the front at 4.72 m) and their doors are striped across like the hoods.
    cab = (z > GP9_CAB[0] + 0.06) & (z < GP9_CAB[1] - 0.06)
    side = np.where(cab, x > 1.45, x > 0.85)
    # The thin lines are only a texel or two tall where the paint map is coarse (the middle of
    # the long hood), so they take every texel they touch, or they break up there.
    reach = _texel_reach(y, used)
    orange = _in(y, GP9_STRIPES) | _in(y, [(lo - reach, hi + reach) for lo, hi in GP9_LINES])
    (pz0, pz1), (py0, py1) = GP9_PANEL
    orange |= (z > pz0) & (z < pz1) & (y > py0) & (y < py1)
    zone[used & side & orange] = GP9_ORANGE

    # Both hood ends, the same: measured around the end from the centre of its face, along the
    # face and back along the side (to `corner_from`, round the corner). There it is orange below
    # a top edge that runs straight from under the number board's inner end (`face` out, at
    # `face_top`) down to the lower thin line at the corner (`corner` out), except for the black fields, which come round the corner
    # and end in rounded ends.
    top = GP9_LINES[0][1] + (face_top - GP9_LINES[0][1]) * np.clip((corner - x) / (corner - face), 0, 1)
    for end, hood in ((GP9_ENDS[0], z > GP9_CAB[1]), (GP9_ENDS[1], z < GP9_PANEL[0][0])):
        q = x + np.clip(abs(end) - np.abs(z), 0, None)
        black = np.zeros(y.shape, bool)
        for lo, hi in GP9_BLACK:
            c, r = (lo + hi) / 2, (hi - lo) / 2
            black |= (y >= lo) & (y < hi) & (q > wrap_end + r - np.sqrt(np.clip(r * r - (y - c) ** 2, 0, None)))
        nose = used & hood & (x < 0.95) & (q < corner_from)
        zone[nose] = 0
        zone[nose & (y < top) & ~black] = GP9_ORANGE
        zone[nose & _in(y, GP9_STRIPES)] = GP9_ORANGE
    # The tops of the raised walkway each side of the cab (at 2.2 m) are black; only the stripes'
    # vertical faces are orange there.
    zone[_flat(pos, used) & (y > GP9_WALK[0]) & (y < GP9_WALK[1])] = 0
    return zone


def _flat(pos, used, slope=0.95):
    """Texels on horizontal surfaces: the surface's normal, from how the baked position changes
    across neighbouring texels, points (nearly) straight up or down."""
    du = np.zeros_like(pos)
    dv = np.zeros_like(pos)
    du[:, :-1] = pos[:, 1:] - pos[:, :-1]
    dv[:-1] = pos[1:] - pos[:-1]
    ok = used.copy()
    ok[:, :-1] &= used[:, 1:]
    ok[:-1] &= used[1:]
    # Not across a seam to another part of the body.
    ok &= (np.linalg.norm(du, axis=-1) < 0.05) & (np.linalg.norm(dv, axis=-1) < 0.05)
    n = np.cross(du, dv)
    length = np.linalg.norm(n, axis=-1)
    ok &= length > 1e-9
    up = np.zeros(length.shape)
    up[ok] = n[ok][:, 1] / length[ok]
    return ok & (np.abs(up) > slope)


def gp9_frame(pos, used, end=7.15, deck=1.54):
    """The GP9's frame (its deck and underbody): black, the ends under the deck (whose top is at
    1.55 m) orange: the end plates and the step wells, zone 2 like the body's orange."""
    x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]
    zone = np.zeros(y.shape, np.uint8)
    zone[used & (np.abs(z) > end) & (y < deck)] = GP9_ORANGE
    return zone


# The D&RGW SD7s' first scheme (5300-5304, delivered May 1953), matching the GP9's Black and
# Orange scheme: black with three orange stripes split by thin black lines, an orange stripe
# along the hood's foot above the 1.60 m deck, two thin orange lines higher up, an orange panel
# for "Rio Grande" on the long hood, and orange hood ends with rounded black wraps. Both
# BodyColorable1 (long hood, cab, frame sill) and BodyColorable2 (short hood, battery boxes,
# ladders, details) take the same coordinate rule. Zone 2 is orange; zone 1 is black (used on
# BodyColorable1-Underbody below the walkway, whose zone 0 takes the orange underframe colour).
SD7_STRIPES = [(2.35, 2.46), (2.18, 2.31), (2.00, 2.13), (1.61, 1.76)]
SD7_LINES = [(3.16, 3.22), (3.63, 3.69)]
SD7_BLACK = [(2.46, 3.16), (2.31, 2.35), (2.13, 2.18), (1.76, 2.00)]
# z, y of the long hood's lettering panel: 3.1 m long, centred on the long hood and the lower
# thin line, clear of the rear radiator overhang (z < -4.0) and winterization duct (z < -6.4).
SD7_PANEL = ((-3.85, -0.75), (2.92, 3.46))
SD7_CAB = (3.76, 5.77)  # the cab's rear and front walls
SD7_ENDS = (8.31, -8.31)  # the short hood's front face and the long hood's rear face
SD7_ORANGE = 2
SD7_WALK = (1.56, 2.32)  # horizontal walkway deck and raised battery-box tops stay black


def sd7_early(pos, used, corner_from=1.39, corner=0.95, face=0.20, wrap_end=0.6, face_top=3.43):
    x, y, z, half, nose_start = _frame(pos, used)
    zone = np.zeros(y.shape, np.uint8)
    # Between its walls the cab is striped only on its outer sides (excluding the protruding
    # sunshades past x=1.54); the walls themselves (rear at 3.76 m, front at 5.75 m) and their
    # doors are striped across like the hoods.
    cab = (z > SD7_CAB[0] + 0.06) & (z < SD7_CAB[1] - 0.06)
    side = np.where(cab, (x > 1.44) & (x < 1.54), x > 0.85)
    reach = _texel_reach(y, used)
    orange = _in(y, SD7_STRIPES) | _in(y, [(lo - reach, hi + reach) for lo, hi in SD7_LINES])
    (pz0, pz1), (py0, py1) = SD7_PANEL
    orange |= (z > pz0) & (z < pz1) & (y > py0) & (y < py1)
    zone[used & side & orange] = SD7_ORANGE

    # Both hood ends, the same as on the GP9: orange below a top edge running straight from
    # under the number boards (`face` out, at `face_top`) down to the lower thin line at the
    # corner (`corner` out), with the black fields wrapping round the corners in rounded ends.
    top = SD7_LINES[0][1] + (face_top - SD7_LINES[0][1]) * np.clip((corner - x) / (corner - face), 0, 1)
    for end, hood in ((SD7_ENDS[0], z > SD7_CAB[1]), (SD7_ENDS[1], z < SD7_PANEL[0][0])):
        q = x + np.clip(abs(end) - np.abs(z), 0, None)
        black = np.zeros(y.shape, bool)
        for lo, hi in SD7_BLACK:
            c, r = (lo + hi) / 2, (hi - lo) / 2
            black |= (y >= lo) & (y < hi) & (q > wrap_end + r - np.sqrt(np.clip(r * r - (y - c) ** 2, 0, None)))
        nose = used & hood & (x < 1.05) & (q < corner_from) & (y >= SD7_STRIPES[-1][0])
        zone[nose] = 0
        zone[nose & (y < top) & ~black] = SD7_ORANGE
        zone[nose & _in(y, SD7_STRIPES)] = SD7_ORANGE

    # Horizontal walkway tread and raised battery-box tops stay black; only their vertical faces
    # take the stripes.
    zone[_flat(pos, used) & (y > SD7_WALK[0]) & (y < SD7_WALK[1])] = 0
    # Everything below the 1.60 m walkway deck (including BodyColorable1-Underbody, whose zone 0
    # takes the orange Renderer.underframe colour) goes in zone 1 (black).
    zone[used & (y < 1.60)] = 1
    return zone


# SW1 switcher stripes, after NW2 100 in 1963: gold diagonals wrapping the hood's front
# corners and the cab's rear corners, falling away from each end at 45 degrees.
SW1_HOOD = (1.04, 4.31, 3.46)  # half-width, front face z, top
SW1_CAB = (1.49, -4.07, 4.23)  # half-width, rear face z, top
SW1_PITCH = 0.24  # one gold and one black stripe, measured up the side


def _end_stripes(x, y, z, half, end, top, band, face, sign, across_from=None):
    """Stripes on the corners of the end at `end` (sign +1 front, -1 rear), `band` back
    along the sides and `face` in across the end face; above `across_from` they run right
    across the end and its top, meeting at the centreline in Vs."""
    along = np.clip(sign * (end - z), 0, None)  # back along the side from the end
    across = np.clip(half - x, 0, None)  # in across the end face from the corner
    phase = (y + along + across) / SW1_PITCH
    stripe = (phase % 1) < 0.5
    # Not the low step boxes standing out past the end.
    wide = (across < face) if across_from is None else (across < face) | (y > across_from)
    near = (along < band) & wide & (sign * (z - end) < 0.03)
    return stripe & near


def sw1_rio(pos, used, band=(0.62, 0.36), face=(0.26, 0.22), grille_top=2.92):
    x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]
    hw, front, htop = SW1_HOOD
    cw, rear, ctop = SW1_CAB
    hood = z > -2.1
    gold = hood & _end_stripes(x, y, z, hw, front, htop + 0.02, band[0], face[0], 1, grille_top) & (y > 1.32)
    gold &= ~hood | (y < htop + 0.05)  # not the bell stand on the roof
    gold |= ~hood & _end_stripes(x, y, z, cw, rear, ctop, band[1], face[1], -1) & (y > 1.32)
    zone = np.zeros(x.shape, np.uint8)
    zone[used & gold] = 3
    return zone


def sw1_rio_frame(pos, used, sill=(0.85, 1.31)):
    """The frame's side sill and end beams gold."""
    x, y, z = np.abs(pos[..., 0]), pos[..., 1], pos[..., 2]
    outer = (x > 1.38) | (np.abs(z) > 6.15)
    zone = np.zeros(x.shape, np.uint8)
    zone[used & outer & (y > sill[0]) & (y < sill[1])] = 1
    return zone
