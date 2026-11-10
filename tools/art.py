"""Draws the decal images into RioGrande/Images.

Everything is drawn white on transparent: each paint scheme tints a decal with its own
colour, so one image serves a yellow herald on a black car and a black one on a gold car.
Drawn at 4x and scaled down for smooth edges.
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..", "RioGrande", "Images")
SANS_OBLIQUE = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-BoldOblique.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Bold.ttf"
WHITE = (255, 255, 255, 255)
CLEAR = (255, 255, 255, 0)
SS = 4


def canvas(w, h):
    img = Image.new("RGBA", (w * SS, h * SS), CLEAR)
    return img, ImageDraw.Draw(img)


def save(img, name):
    w, h = img.size
    img = img.resize((w // SS, h // SS), Image.LANCZOS)
    img.save(os.path.join(OUT, name + ".png"))
    print(name, img.size)


def text_centre(d, xy, s, font):
    l, t, r, b = d.textbbox((0, 0), s, font=font)
    d.text((xy[0] - (l + r) / 2, xy[1] - (t + b) / 2), s, font=font, fill=WHITE)


def fit_font(path, s, width, d):
    size = 400
    while size > 10:
        f = ImageFont.truetype(path, size * SS)
        l, _, r, _ = d.textbbox((0, 0), s, font=f)
        if r - l <= width:
            return f
        size -= 4
    return ImageFont.truetype(path, 10 * SS)


# "Rio Grande" in leaning block letters with speed lines trailing off the R.
def flying():
    W, H = 1536, 512
    img, d = canvas(W, H)
    font = fit_font(SANS_OBLIQUE, "Rio Grande", W * SS * 0.78, d)
    l, t, r, b = d.textbbox((0, 0), "Rio Grande", font=font)
    x = W * SS - (r - l) - 40 * SS - l
    y = H * SS / 2 - (t + b) / 2
    d.text((x, y), "Rio Grande", font=font, fill=WHITE)
    # Three lines streaming back from the R, slanted to match the letters.
    top, bot = y + t, y + b
    for i, frac in enumerate((0.3, 0.5, 0.7)):
        cy = top + (bot - top) * frac
        th = (bot - top) * 0.07
        x1 = x + l - 30 * SS + (bot - cy) * 0.2
        x0 = 30 * SS + i * 90 * SS
        d.polygon([(x0, cy - th), (x1, cy - th), (x1 - th * 0.4, cy + th), (x0 + th * 2, cy + th)], fill=WHITE)
    save(img, "rgw-flying")


# A round herald: double ring, "RIO GRANDE" across the top, the route name on a band
# through the middle, and a picture below.
def round_herald(name, route, picture):
    S = 1024
    img, d = canvas(S, S)
    c = S * SS / 2
    R = c - 12 * SS
    ring = 34 * SS
    d.ellipse([c - R, c - R, c + R, c + R], fill=WHITE)
    d.ellipse([c - R + ring, c - R + ring, c + R - ring, c + R - ring], fill=CLEAR)
    inner = R - ring - 22 * SS
    d.ellipse([c - inner, c - inner, c + inner, c + inner], outline=WHITE, width=10 * SS)

    font = fit_font(SERIF, "RIO GRANDE", inner * 1.5, d)
    text_centre(d, (c, c - inner * 0.48), "RIO GRANDE", font)

    # Route band across the middle, cut out so the words show in the car's own colour.
    bh = inner * 0.28
    d.rectangle([c - R + ring / 2, c - bh / 2, c + R - ring / 2, c + bh / 2], fill=WHITE)
    band = Image.new("L", img.size, 0)
    bd = ImageDraw.Draw(band)
    f2 = fit_font(SANS, route, inner * 1.7, bd)
    l, t, r, b = bd.textbbox((0, 0), route, font=f2)
    scale = min(1.0, (bh * 0.62) / (b - t))
    if scale < 1.0:
        f2 = ImageFont.truetype(SANS, int(f2.size * scale))
        l, t, r, b = bd.textbbox((0, 0), route, font=f2)
    bd.text((c - (l + r) / 2, c - (t + b) / 2), route, font=f2, fill=255)
    img.putalpha(Image.composite(Image.new("L", img.size, 0), img.getchannel("A"), band))

    # The picture is drawn on its own layer and kept inside the inner ring.
    pic = Image.new("RGBA", img.size, CLEAR)
    picture(ImageDraw.Draw(pic), c, inner)
    clip = Image.new("L", img.size, 0)
    gap = inner - 22 * SS
    ImageDraw.Draw(clip).ellipse([c - gap, c - gap, c + gap, c + gap], fill=255)
    pic.putalpha(Image.composite(pic.getchannel("A"), Image.new("L", img.size, 0), clip))
    img.alpha_composite(pic)
    save(img, name)


# Mountains with a tunnel portal at their foot and track running into it.
def moffat(d, c, inner):
    base = c + inner * 0.62
    top = c + inner * 0.2
    peaks = [(-0.78, 0.55), (-0.45, 0.05), (-0.2, 0.35), (0.12, 0.0), (0.42, 0.3), (0.78, 0.55)]
    pts = [(c + inner * 0.82 * -1, base)] + [(c + inner * px, top + (base - top) * py) for px, py in peaks] + [(c + inner * 0.82, base)]
    d.polygon(pts, fill=WHITE)
    # Snow line left clear on the two tall peaks.
    for px, py in ((-0.45, 0.05), (0.12, 0.0)):
        x, y = c + inner * px, top + (base - top) * py
        s = inner * 0.09
        d.polygon([(x, y + 2 * SS), (x - s, y + s * 0.9), (x - s * 0.3, y + s * 0.6), (x, y + s), (x + s * 0.4, y + s * 0.6), (x + s, y + s * 0.9)], fill=CLEAR)
    # The portal: an arch cut into the mountain's foot.
    pw, ph = inner * 0.22, inner * 0.24
    d.rectangle([c - pw / 2, base - ph * 0.55, c + pw / 2, base], fill=CLEAR)
    d.ellipse([c - pw / 2, base - ph, c + pw / 2, base - ph * 0.1], fill=CLEAR)
    # Rails converging on the portal.
    d.polygon([(c - pw * 0.35, base), (c - pw * 0.15, base), (c - inner * 0.3, c + inner * 0.86), (c - inner * 0.42, c + inner * 0.86)], fill=WHITE)
    d.polygon([(c + pw * 0.15, base), (c + pw * 0.35, base), (c + inner * 0.42, c + inner * 0.86), (c + inner * 0.3, c + inner * 0.86)], fill=WHITE)


# Sheer canyon walls with the river at the bottom and the hanging bridge slung between them.
def royal_gorge(d, c, inner):
    top = c + inner * 0.2
    bottom = c + inner * 0.9
    left = [(c - inner * 0.95, top), (c - inner * 0.28, top), (c - inner * 0.22, c + inner * 0.38), (c - inner * 0.3, c + inner * 0.52), (c - inner * 0.16, bottom), (c - inner * 0.95, bottom)]
    right = [(c + inner * 0.95, top), (c + inner * 0.3, top), (c + inner * 0.2, c + inner * 0.4), (c + inner * 0.28, c + inner * 0.6), (c + inner * 0.14, bottom), (c + inner * 0.95, bottom)]
    d.polygon(left, fill=WHITE)
    d.polygon(right, fill=WHITE)
    # River: three ripples between the walls.
    for i in range(3):
        y = bottom - inner * (0.05 + 0.07 * i)
        w = inner * (0.1 + 0.03 * i)
        d.line([(c - w, y), (c + w, y)], fill=WHITE, width=6 * SS)
    # The bridge deck and its hangers, low in the gorge.
    deck = c + inner * 0.62
    d.rectangle([c - inner * 0.27, deck, c + inner * 0.27, deck + 8 * SS], fill=WHITE)
    for k in range(-3, 4):
        x = c + inner * 0.07 * k
        d.line([(x, deck), (x, deck - inner * 0.12 - abs(k) * inner * 0.02)], fill=WHITE, width=4 * SS)


# Three stripes the full length of a car, for the waist of a Royal Gorge car.
def stripes():
    W, H = 2048, 128
    img, d = canvas(W, H)
    h = H * SS
    for i in range(3):
        y0 = h * (0.08 + i * 0.32)
        d.rectangle([0, y0, W * SS, y0 + h * 0.2], fill=WHITE)
    save(img, "rgw-stripes")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    flying()
    round_herald("rgw-moffat", "MOFFAT TUNNEL ROUTE", moffat)
    round_herald("rgw-royal-gorge", "ROYAL GORGE ROUTE", royal_gorge)
    stripes()
