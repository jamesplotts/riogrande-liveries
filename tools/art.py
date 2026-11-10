"""Draws the decal images into RioGrande/Images.

Original drawings after the D&RGW's heralds of each era. One-colour pieces (the wordmarks)
are drawn white so a scheme can tint them; the badges are drawn in full colour and the
schemes leave their tint white. Drawn at 4x and scaled down for smooth edges.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "..", "RioGrande", "Images")
FONTS = "/usr/share/fonts/truetype/dejavu/"
OBLIQUE = FONTS + "DejaVuSansCondensed-BoldOblique.ttf"
SANS = FONTS + "DejaVuSansCondensed-Bold.ttf"
SERIF = FONTS + "DejaVuSerifCondensed-Bold.ttf"
SS = 4

WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)
INK = (24, 24, 26, 255)
TRI_BLUE = (36, 134, 182, 255)
TRI_RED = (206, 52, 56, 255)
GOLD = (242, 166, 26, 255)
SKY = (58, 124, 190, 255)
SLATE = (46, 50, 60, 255)


def canvas(w, h):
    img = Image.new("RGBA", (w * SS, h * SS), CLEAR)
    return img, ImageDraw.Draw(img)


def save(img, name):
    w, h = img.size
    img = img.crop(img.getbbox()) if img.getbbox() else img
    pad = 8 * SS
    framed = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), CLEAR)
    framed.paste(img, (pad, pad))
    framed = framed.resize((framed.width // SS, framed.height // SS), Image.LANCZOS)
    framed.save(os.path.join(OUT, name + ".png"))
    print(name, framed.size)


def font(path, px):
    return ImageFont.truetype(path, int(px))


def fit(path, s, width, height=None):
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    size = 600 * SS
    while size > 8:
        f = font(path, size)
        l, t, r, b = probe.textbbox((0, 0), s, font=f)
        if r - l <= width and (height is None or b - t <= height):
            return f
        size = int(size * 0.96)
    return font(path, 8)


def text_at(d, centre, s, f, fill):
    l, t, r, b = d.textbbox((0, 0), s, font=f)
    d.text((centre[0] - (l + r) / 2, centre[1] - (t + b) / 2), s, font=f, fill=fill)
    return (centre[0] - (r - l) / 2, centre[1] - (b - t) / 2, centre[0] + (r - l) / 2, centre[1] + (b - t) / 2)


# Letters set around a circle. top=True reads clockwise over the top; otherwise it reads
# left to right along the bottom with the letters standing upright.
def arc_text(img, centre, radius, s, f, fill, span_deg, top=True):
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    widths = [probe.textlength(ch, font=f) for ch in s]
    total = sum(widths)
    per_px = span_deg / total
    angle = 90 + span_deg / 2 if top else 270 - span_deg / 2
    for ch, w in zip(s, widths):
        step = w * per_px
        mid = angle - step / 2 if top else angle + step / 2
        angle = angle - step if top else angle + step
        if ch == " ":
            continue
        size = int(f.size * 1.6)
        tile = Image.new("RGBA", (size, size), CLEAR)
        text_at(ImageDraw.Draw(tile), (size / 2, size / 2), ch, f, fill)
        rot = mid - 90 if top else mid - 270
        tile = tile.rotate(rot, resample=Image.BICUBIC)
        a = math.radians(mid)
        x = centre[0] + radius * math.cos(a)
        y = centre[1] - radius * math.sin(a)
        img.alpha_composite(tile, (int(x - size / 2), int(y - size / 2)))


def wedge(d, x0, x1, y, thick0, thick1, fill, slant=0.0):
    """A bar from x0 to x1 along y whose thickness runs from thick0 to thick1, leaning like italics."""
    d.polygon([(x0 + slant * thick0, y - thick0 / 2), (x1 + slant * thick1, y - thick1 / 2),
               (x1 - slant * thick1, y + thick1 / 2), (x0 - slant * thick0, y + thick0 / 2)], fill=fill)


# The 1926 badge outline: a round top on a straight-sided panel with a shallow point at
# the foot, and a pointed wing out each side where they meet (like a smokebox front).
def badge_shape(d, c, R, panel_top, panel_h, grow, fill):
    cx, cy = c
    g = grow
    d.ellipse([cx - R - g, cy - R - g, cx + R + g, cy + R + g], fill=fill)
    pw = R * 0.92 + g
    bottom = panel_top + panel_h + g
    d.polygon([(cx - pw, panel_top - g), (cx + pw, panel_top - g), (cx + pw, bottom - panel_h * 0.25),
               (cx, bottom + panel_h * 0.12), (cx - pw, bottom - panel_h * 0.25)], fill=fill)
    wy = panel_top - R * 0.05
    wl = R * 1.18 + g
    d.polygon([(cx - wl, wy), (cx - R * 0.8, wy - R * 0.08 - g), (cx - R * 0.8, wy + R * 0.08 + g)], fill=fill)
    d.polygon([(cx + wl, wy), (cx + R * 0.8, wy - R * 0.08 - g), (cx + R * 0.8, wy + R * 0.08 + g)], fill=fill)


def badge(name, ring_text, ring_font, centre_lines, centre_font, ring_fill, centre_fill, centre_ink, panel_lines, panel_fill):
    S = 1024
    img, d = canvas(S, S + 160)
    c = (S * SS / 2, S * SS * 0.44)
    R = S * SS * 0.36
    panel_top = c[1] + R * 0.62
    panel_h = R * 0.5
    badge_shape(d, c, R, panel_top, panel_h, 14 * SS, INK)
    badge_shape(d, c, R, panel_top, panel_h, 6 * SS, WHITE)
    badge_shape(d, c, R, panel_top, panel_h, 0, ring_fill)
    # Centre disc, with a white rule between it and the ring.
    r_in = R * 0.66
    d.ellipse([c[0] - r_in - 6 * SS, c[1] - r_in - 6 * SS, c[0] + r_in + 6 * SS, c[1] + r_in + 6 * SS], fill=WHITE)
    d.ellipse([c[0] - r_in, c[1] - r_in, c[0] + r_in, c[1] + r_in], fill=centre_fill)
    arc_text(img, c, (R + r_in) / 2, ring_text, ring_font, WHITE, 230)
    # The panel in front of the disc's foot.
    pw = R * 0.92
    d.rectangle([c[0] - pw, panel_top, c[0] + pw, panel_top + 5 * SS], fill=WHITE)
    lines_h = r_in * 1.2
    for i, (s, f) in enumerate(centre_lines):
        y = c[1] - lines_h / 2 + lines_h * (i + 0.5) / len(centre_lines) - r_in * 0.12
        if s == "-":
            d.rectangle([c[0] - r_in * 0.7, y - 4 * SS, c[0] + r_in * 0.7, y + 4 * SS], fill=centre_ink)
        else:
            text_at(d, (c[0], y), s, f, centre_ink)
    # Panel face redrawn over the disc so it sits in front.
    face = Image.new("RGBA", img.size, CLEAR)
    fd = ImageDraw.Draw(face)
    bottom = panel_top + panel_h
    pts = [(c[0] - pw, panel_top), (c[0] + pw, panel_top), (c[0] + pw, bottom - panel_h * 0.25), (c[0], bottom + panel_h * 0.12), (c[0] - pw, bottom - panel_h * 0.25)]
    fd.polygon(pts, fill=WHITE)
    inset = 7 * SS
    fd.polygon([(c[0] - pw + inset, panel_top + inset), (c[0] + pw - inset, panel_top + inset), (c[0] + pw - inset, bottom - panel_h * 0.25 - inset * 0.4),
                (c[0], bottom + panel_h * 0.12 - inset * 1.4), (c[0] - pw + inset, bottom - panel_h * 0.25 - inset * 0.4)], fill=panel_fill)
    for i, (s, f) in enumerate(panel_lines):
        y = panel_top + panel_h * (0.42 + 0.36 * i) - (panel_h * 0.12 if len(panel_lines) > 1 else 0)
        text_at(fd, (c[0], y), s, f, WHITE)
    img.alpha_composite(face)
    save(img, name)


# 1926 "tricolor": blue ring lettered D & R G W R R, red centre, SCENIC LINE panel.
def tricolor():
    R = 1024 * SS * 0.36
    ring_f = font(SANS, R * 0.24)
    serif = fit(SERIF, "GORGE", R * 0.85, R * 0.22)
    panel_f = fit(SANS, "SCENIC LINE", R * 1.55, R * 0.28)
    badge("rgw-1926-tricolor", "D & R G W R R", ring_f,
          [("ROYAL", serif), ("GORGE", serif), ("ROUTE", serif)], serif,
          TRI_BLUE, TRI_RED, WHITE, [("SCENIC LINE", panel_f)], TRI_BLUE)


# 1936: the same badge with RIO GRANDE in the ring and both routes on a white centre.
def royal_moffat():
    R = 1024 * SS * 0.36
    ring_f = font(SANS, R * 0.22)
    centre_f = fit(SANS, "MOFFAT TUNNEL", R * 1.1, R * 0.2)
    panel_f = fit(SANS, "SCENIC LINE", R * 1.3, R * 0.2)
    small_f = fit(SANS, "OF THE WORLD", R * 0.9, R * 0.12)
    badge("rgw-1936-royal-moffat", "RIO GRANDE", ring_f,
          [("ROYAL GORGE", centre_f), ("-", None), ("MOFFAT TUNNEL", centre_f)], centre_f,
          TRI_BLUE, WHITE, TRI_RED, [("SCENIC LINE", panel_f), ("OF THE WORLD", small_f)], TRI_RED)


# 1939 "flying" Rio Grande: leaning letters with a stroke streaming left off the top of
# the R and another off the top of the d.
def flying_1939():
    W, H = 1600, 420
    img, d = canvas(W, H)
    f = fit(OBLIQUE, "Rio Grande", W * SS * 0.8, H * SS * 0.7)
    l, t, r, b = d.textbbox((0, 0), "Rio Grande", font=f)
    x = W * SS - (r - l) - 20 * SS - l
    y = H * SS * 0.56 - (t + b) / 2
    d.text((x, y), "Rio Grande", font=f, fill=WHITE)
    top = y + t
    th = (b - t) * 0.12
    wedge(d, 20 * SS, x + l + (b - t) * 0.22, top + th / 2, th * 0.2, th, WHITE, 0.25)
    dl = x + d.textbbox((0, 0), "Rio Gran", font=f)[2]
    wedge(d, x + d.textbbox((0, 0), "Rio G", font=f)[2], dl + (b - t) * 0.28, top + th / 2, th * 0.2, th, WHITE, 0.25)
    save(img, "rgw-1939-flying")


# The big-G speed lettering of the diesel years: small "Rio" riding a swoosh into a big
# leaning "Grande", with a wedge streaming back off the top of the d.
def speed_wordmark(d, x, y, w):
    f = fit(OBLIQUE, "Grande", w * 0.74)
    l, t, r, b = d.textbbox((0, 0), "Grande", font=f)
    h = b - t
    gx = x + w - (r - l) - l
    gy = y + h * 0.42 - t
    d.text((gx, gy), "Grande", font=f, fill=WHITE)
    top = gy + t
    # Swoosh from the far left into the top of the G.
    wedge(d, x, gx + l + h * 0.32, top + h * 0.1, h * 0.03, h * 0.19, WHITE, 0.3)
    # "Rio" sitting on the swoosh.
    rf = font(OBLIQUE, h * 0.42)
    rl, rt, rr, rb = d.textbbox((0, 0), "Rio", font=rf)
    d.text((gx + l - (rr - rl) * 0.85 - rl, top + h * 0.03 - rb), "Rio", font=rf, fill=WHITE)
    # Wedge off the top of the d, thick at the d and thinning back over the "an".
    d_right = gx + d.textbbox((0, 0), "Grand", font=f)[2]
    a_left = gx + d.textbbox((0, 0), "Gr", font=f)[2]
    wedge(d, a_left, d_right + h * 0.05, top + h * 0.08, h * 0.02, h * 0.2, WHITE, 0.3)
    return top - h * 0.45, top + h


def speed_lettering():
    W, H = 1600, 640
    img, d = canvas(W, H)
    speed_wordmark(d, 20 * SS, 40 * SS, (W - 40) * SS)
    save(img, "rgw-speed-lettering")


# 1967 "the ACTION road": the speed lettering and slogan inside a leaning parallelogram,
# the way it was stencilled on cabooses.
def action_road():
    W, H = 1600, 760
    img, d = canvas(W, H)
    lean = 150 * SS
    m = 26 * SS
    outer = [(lean + m, m), (W * SS - m, m), (W * SS - lean - m, H * SS - m), (m, H * SS - m)]
    d.polygon(outer, fill=WHITE)
    t = 22 * SS
    inner = [(lean + m + t * 1.6, m + t), (W * SS - m - t * 1.2, m + t), (W * SS - lean - m - t * 1.6, H * SS - m - t), (m + t * 1.2, H * SS - m - t)]
    d.polygon(inner, fill=CLEAR)
    speed_wordmark(d, lean * 0.9, 70 * SS, (W * SS - lean * 1.9 - 60 * SS))
    tag = fit(OBLIQUE, "the ACTION road", W * SS * 0.5, H * SS * 0.15)
    box = text_at(d, (W * SS * 0.47, H * SS * 0.76), "the ACTION road", tag, WHITE)
    # Underline under ACTION, tapering off to the left.
    a0 = box[0] + d.textlength("the ", font=tag)
    a1 = a0 + d.textlength("ACTION", font=tag)
    wedge(d, a0 - 40 * SS, a1, box[3] + 16 * SS, 2 * SS, 12 * SS, WHITE, 0.3)
    save(img, "rgw-1967-action-road")


# 1948 "Main Line Thru the Rockies": two rings crossed by a black bar carrying the flying
# Rio Grande, snowcapped peaks above it, MAIN LINE over the top and THRU THE ROCKIES below.
def main_line():
    S = 1024
    img, d = canvas(S, S)
    c = (S * SS / 2, S * SS / 2)
    R = S * SS * 0.47
    r_in = R * 0.66
    d.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], fill=INK)
    d.ellipse([c[0] - R + 10 * SS, c[1] - R + 10 * SS, c[0] + R - 10 * SS, c[1] + R - 10 * SS], fill=GOLD)
    d.ellipse([c[0] - r_in - 8 * SS, c[1] - r_in - 8 * SS, c[0] + r_in + 8 * SS, c[1] + r_in + 8 * SS], fill=INK)
    d.ellipse([c[0] - r_in, c[1] - r_in, c[0] + r_in, c[1] + r_in], fill=SKY)
    ring_f = font(SANS, (R - r_in) * 0.5)
    arc_text(img, c, (R + r_in) / 2, "MAIN LINE", ring_f, INK, 110)
    arc_text(img, c, (R + r_in) / 2 + (R - r_in) * 0.06, "THRU THE ROCKIES", font(SANS, (R - r_in) * 0.4), INK, 150, top=False)
    # Five peaks standing on the bar, the two tallest snowcapped, cut to the inner disc.
    bar_h = R * 0.3
    bar_top = c[1] - bar_h * 0.35
    pic = Image.new("RGBA", img.size, CLEAR)
    pd = ImageDraw.Draw(pic)
    peaks = [(-0.95, 0.55), (-0.62, 0.25), (-0.3, 0.62), (0.02, 0.05), (0.38, 0.45), (0.66, 0.22), (0.98, 0.6)]
    base_y = bar_top
    top_y = c[1] - r_in * 0.8
    pts = [(c[0] - r_in, base_y)] + [(c[0] + r_in * px, top_y + (base_y - top_y) * py) for px, py in peaks] + [(c[0] + r_in, base_y)]
    pd.polygon(pts, fill=SLATE)
    for px, py in ((-0.62, 0.25), (0.02, 0.05)):
        x, y = c[0] + r_in * px, top_y + (base_y - top_y) * py
        s = r_in * 0.13
        pd.polygon([(x, y), (x - s, y + s * 0.85), (x - s * 0.35, y + s * 0.55), (x + s * 0.05, y + s * 0.9), (x + s * 0.45, y + s * 0.55), (x + s, y + s * 0.85)], fill=WHITE)
    # Below the bar, gold to match the ring.
    pd.rectangle([c[0] - r_in, bar_top + bar_h, c[0] + r_in, c[1] + r_in], fill=GOLD)
    clip = Image.new("L", img.size, 0)
    ImageDraw.Draw(clip).ellipse([c[0] - r_in, c[1] - r_in, c[0] + r_in, c[1] + r_in], fill=255)
    pic.putalpha(Image.composite(pic.getchannel("A"), Image.new("L", img.size, 0), clip))
    img.alpha_composite(pic)
    # The bar runs out to the outer ring, with the flying Rio Grande on it in gold.
    d.rectangle([c[0] - R * 0.97, bar_top, c[0] + R * 0.97, bar_top + bar_h], fill=INK)
    wf = fit(OBLIQUE, "Rio Grande", R * 1.5, bar_h * 0.75)
    text_at(d, (c[0], bar_top + bar_h / 2), "Rio Grande", wf, GOLD)
    save(img, "rgw-1948-main-line")


# Three stripes the full length of a car, for the waist of a gold-and-silver car.
def stripes():
    W, H = 2048, 128
    img = Image.new("RGBA", (W * SS, H * SS), CLEAR)
    d = ImageDraw.Draw(img)
    h = H * SS
    for i in range(3):
        y0 = h * (0.08 + i * 0.32)
        d.rectangle([0, y0, W * SS, y0 + h * 0.2], fill=WHITE)
    img.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "rgw-stripes.png"))
    print("rgw-stripes", (W, H))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        os.remove(os.path.join(OUT, old))
    tricolor()
    royal_moffat()
    flying_1939()
    main_line()
    action_road()
    speed_lettering()
    stripes()
