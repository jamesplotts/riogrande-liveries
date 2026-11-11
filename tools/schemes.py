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


def passenger_gold_silver(pos, used, waist=2.2, roof=4.05):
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
