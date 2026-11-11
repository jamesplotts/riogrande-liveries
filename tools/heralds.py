"""The 1926 "Royal Gorge Route / Scenic Line" herald, rebuilt to Robert L. Hundman's scale
drawing in Mainline Modeler (May 1985, D&RGW wood cabooses).

All measurements are in pixels of that drawing scanned at 1200 dpi (reference/models/mlm/
h1926-2.png), so `python3 tools/herald1926.py --check` can lay the rebuild over the scan.
Writes two pictures: the single-colour stencil freight cars carried, and the painted
tricolor (blue ring, red centre, white lettering) seen on restored equipment.
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "..", "RioGrande", "Images")
REF = os.path.join(HERE, "..", "reference", "models", "mlm", "h1926-2.png")
FRANKLIN = os.path.join(HERE, "fonts", "LibreFranklin[wght].ttf")
OSWALD = os.path.join(HERE, "fonts", "Oswald[wght].ttf")
ROMAN = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
ROMAN_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

SS = 3                     # supersampling over the drawing's pixels
CX, CY = 520, 560          # ring centre
R_OUT, R_IN = 343, 213     # centre lines of the outer ring and the inner circle
LINE = 16                  # line weight
PANEL = (224, 760, 831)    # panel left, top, right
FOOT = (880, 383, 912, 950)  # panel bottom, step x, step depth, point y
ARROW = (168, 872)         # arrow tips either side, on the panel's top line
RING_LETTERS = [("D", 201), ("&", 163), ("R", 133), ("G", 95), ("W", 55), ("R", 14), ("R", -21)]
WORDS = [("ROYAL", 440, 474), ("GORGE", 564, 599), ("ROUTE", 670, 703)]  # word, cap middle y, underline y

BLUE = (36, 134, 182, 255)
RED = (206, 52, 56, 255)
WHITE = (255, 255, 255, 255)
INK = (20, 20, 22, 255)
CLEAR = (0, 0, 0, 0)


def s(v):
    return v * SS


def font(path, px, weight=None):
    f = ImageFont.truetype(path, int(px * SS))
    if weight is not None:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def panel_outline(inset=0.0, foot=None):
    l, t, r = PANEL
    bottom, step_x, step_y, point_y = foot or FOOT
    i = inset
    return [(s(l + i), s(t + i)), (s(r - i), s(t + i)), (s(r - i), s(bottom - i)),
            (s(CX + (CX - step_x) - i), s(bottom - i)), (s(CX + (CX - step_x) - i), s(step_y - i)),
            (s(CX), s(point_y - i * 1.4)), (s(step_x + i), s(step_y - i)), (s(step_x + i), s(bottom - i)),
            (s(l + i), s(bottom - i))]


def ring_letter(img, ch, deg, f, fill):
    size = int(f.size * 1.8)
    tile = Image.new("RGBA", (size, size), CLEAR)
    d = ImageDraw.Draw(tile)
    l, t, r, b = d.textbbox((0, 0), ch, font=f)
    d.text((size / 2 - (l + r) / 2, size / 2 - (t + b) / 2), ch, font=f, fill=fill)
    # Letters stand on the inner circle, their tops toward the rim.
    tile = tile.rotate(deg - 90, resample=Image.BICUBIC)
    a = math.radians(deg)
    rad = (R_OUT + R_IN) / 2
    x, y = s(CX) + s(rad) * math.cos(a), s(CY) - s(rad) * math.sin(a)
    img.alpha_composite(tile, (int(x - size / 2), int(y - size / 2)))


def word(d, text, mid_y, line_y, fill):
    # A Roman with a tall initial; the underline runs from under the initial past the end
    # of the word and finishes in a short taper.
    big = font(ROMAN, 86)
    small = font(ROMAN, 66)
    w0 = d.textlength(text[0], font=big)
    w1 = d.textlength(text[1:], font=small)
    x = s(CX) - (w0 + w1) / 2
    base = s(line_y - 16)
    d.text((x, base), text[0], font=big, fill=fill, anchor="ls")
    d.text((x + w0, base), text[1:], font=small, fill=fill, anchor="ls")
    x0 = x + w0 * 0.55
    x1 = x + w0 + w1 + s(14)
    y = s(line_y)
    d.rectangle([x0, y, x1 - s(14), y + s(6)], fill=fill)
    d.polygon([(x1 - s(14), y), (x1 + s(6), y + s(2)), (x1 - s(14), y + s(6))], fill=fill)


def arrows(d, fill):
    t = PANEL[1]
    for tip, base in ((ARROW[0], PANEL[0]), (ARROW[1], PANEL[2])):
        d.rectangle([s(min(tip, base)), s(t - LINE / 2), s(max(tip, base)), s(t + LINE / 2)], fill=fill)
        head = 44 if tip < base else -44
        d.polygon([(s(tip), s(t)), (s(tip + head), s(t - 22)), (s(tip + head * 0.6), s(t)), (s(tip + head), s(t + 22))], fill=fill)


def spaced(d, text, f, mid_y, x0, x1, fill):
    # Letters spread evenly so the line runs from x0 to x1.
    widths = [d.textlength(ch, font=f) for ch in text]
    gap = (s(x1 - x0) - sum(widths)) / (len(text) - 1)
    x = s(x0)
    _, t, _, b = d.textbbox((0, 0), "SCENIC", font=f)
    for ch, w in zip(text, widths):
        d.text((x, s(mid_y) - (t + b) / 2), ch, font=f, fill=fill)
        x += w + gap


def draw(colour):
    W, H = 1040, 1000
    img = Image.new("RGBA", (s(W), s(H)), CLEAR)
    d = ImageDraw.Draw(img)
    ink = WHITE
    ro, ri = R_OUT + LINE / 2, R_IN - LINE / 2
    if colour:
        # Dark edge, white rule, blue ring; white rule, red centre.
        d.ellipse([s(CX - ro - 8), s(CY - ro - 8), s(CX + ro + 8), s(CY + ro + 8)], fill=INK)
        d.polygon(panel_outline(-8), fill=INK)
        d.ellipse([s(CX - ro), s(CY - ro), s(CX + ro), s(CY + ro)], fill=WHITE)
        d.ellipse([s(CX - ro + LINE), s(CY - ro + LINE), s(CX + ro - LINE), s(CY + ro - LINE)], fill=BLUE)
        d.ellipse([s(CX - R_IN - LINE / 2), s(CY - R_IN - LINE / 2), s(CX + R_IN + LINE / 2), s(CY + R_IN + LINE / 2)], fill=WHITE)
        d.ellipse([s(CX - ri), s(CY - ri), s(CX + ri), s(CY + ri)], fill=RED)
    else:
        d.ellipse([s(CX - ro), s(CY - ro), s(CX + ro), s(CY + ro)], outline=ink, width=s(LINE))
        d.ellipse([s(CX - R_IN - LINE / 2), s(CY - R_IN - LINE / 2), s(CX + R_IN + LINE / 2), s(CY + R_IN + LINE / 2)], outline=ink, width=s(LINE))
    ring_f = font(FRANKLIN, 92, 560)
    amp_f = font(ROMAN_BOLD, 96)
    for ch, deg in RING_LETTERS:
        ring_letter(img, ch, deg, amp_f if ch == "&" else ring_f, ink)
    for text, mid, line in WORDS:
        word(d, text, mid, line, ink)
    # The panel covers the foot of the ring.
    d.polygon(panel_outline(), fill=WHITE if colour else CLEAR)
    if colour:
        d.polygon(panel_outline(LINE), fill=BLUE)
    else:
        pts = panel_outline()
        d.line(pts + [pts[0]], fill=ink, width=s(LINE), joint="curve")
    arrows(d, ink if not colour else WHITE)
    # SCENIC LINE in a plain Gothic, spread across the panel as in the drawing.
    sf = font(FRANKLIN, 76, 600)
    spaced(d, "SCENIC LINE", sf, 822, 262, 778, WHITE if colour else ink)
    return img


def save(img, name):
    img = img.crop(img.getbbox())
    pad = 8 * SS
    framed = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), CLEAR)
    framed.paste(img, (pad, pad))
    framed = framed.resize((framed.width * 2 // SS, framed.height * 2 // SS), Image.LANCZOS)
    framed.save(os.path.join(OUT, name + ".png"))
    print(name, framed.size)


def check(path):
    ref = Image.open(REF).convert("RGB")
    mine = draw(False).resize((s(1040) // SS, s(1000) // SS), Image.LANCZOS)
    canvas = Image.new("RGB", ref.size, "white")
    canvas.paste(ref, (0, 0))
    tint = Image.new("RGB", mine.size, (230, 30, 30))
    a = mine.getchannel("A").point(lambda v: v * 0.55)
    canvas.paste(tint, (0, 0), a)
    canvas.crop((100, 150, 960, 1000)).save(path)


# 1936: the same outline with RIO GRANDE round the ring, both routes in the centre and a
# taller panel for SCENIC LINE OF THE WORLD. Laid out from the 1943 photo of a stencilled
# boxcar (Library of Congress / Wikimedia Commons, public domain); freight cars carried it
# as a one-colour stencil, so that is all this draws.
FOOT_1936 = (881, 332, 962, 1007)
RING_1936 = [("R", 212), ("I", 186), ("O", 160), ("G", 121), ("R", 96), ("A", 71), ("N", 46), ("D", 17), ("E", -16)]


def draw_1936():
    W, H = 1040, 1060
    img = Image.new("RGBA", (s(W), s(H)), CLEAR)
    d = ImageDraw.Draw(img)
    ink = WHITE
    ro = R_OUT + LINE / 2
    thin = 10
    d.ellipse([s(CX - ro), s(CY - ro), s(CX + ro), s(CY + ro)], outline=ink, width=s(thin))
    d.ellipse([s(CX - R_IN), s(CY - R_IN), s(CX + R_IN), s(CY + R_IN)], outline=ink, width=s(thin))
    ring_f = font(FRANKLIN, 116, 800)
    for ch, deg in RING_1936:
        ring_letter(img, ch, deg, ring_f, ink)
    centre = [("ROYAL", 460, 214, 600, 56), ("GORGE", 526, 284, 600, 56), ("MOFFAT", 616, 300, 700, 60), ("TUNNEL", 684, 290, 700, 60)]
    for text, y, width, weight, size in centre:
        spaced(d, text, font(FRANKLIN, size, weight), y, CX - width / 2, CX + width / 2, ink)
    d.rectangle([s(CX - 200), s(568), s(CX + 200), s(576)], fill=ink)
    d.polygon(panel_outline(foot=FOOT_1936), fill=CLEAR)
    pts = panel_outline(foot=FOOT_1936)
    d.line(pts + [pts[0]], fill=ink, width=s(thin), joint="curve")
    arrows(d, ink)
    spaced(d, "SCENIC LINE", font(FRANKLIN, 60, 650), 808, 256, 784, ink)
    of_the = font("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", 32)
    l, t, r, b = d.textbbox((0, 0), "OF THE", font=of_the)
    d.text((s(CX) - (l + r) / 2, s(856) - (t + b) / 2), "OF THE", font=of_the, fill=ink)
    spaced(d, "WORLD", font(FRANKLIN, 64, 750), 912, 362, 678, ink)
    return img


# 1948 "Main Line Thru the Rockies": laid out from Athearn's Genesis model of caboose 01500.
# The ring is left clear so the car's own orange shows through, as on the real cars; the
# flying Rio Grande in the bar is the one traced from 499's tender.
SKY = (190, 224, 240, 255)
ORANGE = (232, 146, 42, 255)
FLYING = os.path.join(OUT, "rgw-1939-flying.png")


def arc_word(img, text, f, radius, centre_deg, span_deg, fill, top=True):
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    widths = [probe.textlength(ch, font=f) for ch in text]
    per = span_deg / sum(widths)
    a = centre_deg + span_deg / 2 if top else centre_deg - span_deg / 2
    for ch, w in zip(text, widths):
        mid = a - w * per / 2 if top else a + w * per / 2
        a = a - w * per if top else a + w * per
        if ch == " ":
            continue
        size = int(f.size * 1.8)
        tile = Image.new("RGBA", (size, size), CLEAR)
        td = ImageDraw.Draw(tile)
        l, t, r, b = td.textbbox((0, 0), ch, font=f)
        td.text((size / 2 - (l + r) / 2, size / 2 - (t + b) / 2), ch, font=f, fill=fill)
        tile = tile.rotate(mid - 90 if top else mid + 90, resample=Image.BICUBIC)
        x = s(CX) + s(radius) * math.cos(math.radians(mid))
        y = s(CY) - s(radius) * math.sin(math.radians(mid))
        img.alpha_composite(tile, (int(x - size / 2), int(y - size / 2)))


def draw_1948():
    W, H = 1100, 1000
    r = R_OUT
    img = Image.new("RGBA", (s(W), s(H)), CLEAR)
    d = ImageDraw.Draw(img)
    d.ellipse([s(CX - r), s(CY - r), s(CX + r), s(CY + r)], outline=INK, width=s(14))
    ri = r * 0.60
    d.ellipse([s(CX - ri - 9), s(CY - ri - 9), s(CX + ri + 9), s(CY + ri + 9)], fill=INK)
    d.ellipse([s(CX - ri), s(CY - ri), s(CX + ri), s(CY + ri)], fill=SKY)
    # Mountains on the bar, clipped to the sky: a low peak each side of a tall snowy pair.
    bar_top = CY + r * 0.14 - r * 0.26
    pic = Image.new("RGBA", img.size, CLEAR)
    pd = ImageDraw.Draw(pic)
    rel = [(-1.0, 0.0), (-0.62, 0.22), (-0.42, 0.10), (-0.18, 0.62), (-0.06, 0.78), (0.02, 0.70), (0.12, 0.85), (0.28, 0.40), (0.48, 0.48), (0.66, 0.30), (1.0, 0.05)]
    peak_h = ri * 0.62
    pts = [(s(CX - ri), s(bar_top + 4))] + [(s(CX + ri * x), s(bar_top - peak_h * y)) for x, y in rel] + [(s(CX + ri), s(bar_top + 4))]
    pd.polygon(pts, fill=INK)
    snow = [(-0.27, 0.48), (-0.18, 0.62), (-0.06, 0.78), (0.02, 0.70), (0.12, 0.85), (0.21, 0.58), (0.12, 0.62), (0.04, 0.50), (-0.04, 0.60), (-0.12, 0.44)]
    pd.polygon([(s(CX + ri * x), s(bar_top - peak_h * y)) for x, y in snow], fill=WHITE)
    clip = Image.new("L", img.size, 0)
    ImageDraw.Draw(clip).ellipse([s(CX - ri), s(CY - ri), s(CX + ri), s(CY + ri)], fill=255)
    pic.putalpha(Image.composite(pic.getchannel("A"), Image.new("L", img.size, 0), clip))
    img.alpha_composite(pic)
    # The bar, wider than the emblem, carrying the flying Rio Grande in orange.
    half_w, half_h, bar_cy = r * 1.46, r * 0.26, CY + r * 0.14
    d.rectangle([s(CX - half_w), s(bar_cy - half_h), s(CX + half_w), s(bar_cy + half_h)], fill=INK)
    fly = Image.open(FLYING).getchannel("A")
    bw, bh = s(half_w * 2 * 0.92), s(half_h * 2 * 0.8)
    fly = fly.crop(fly.getbbox()).resize((int(bw), int(bh)), Image.LANCZOS)
    paint = Image.new("RGBA", fly.size, ORANGE)
    paint.putalpha(fly)
    img.alpha_composite(paint, (int(s(CX) - bw / 2), int(s(bar_cy) - bh / 2)))
    ring_mid = (r + ri) / 2 + 4
    arc_word(img, "MAIN LINE", font(FRANKLIN, 70, 800), ring_mid, 90, 104, INK)
    arc_word(img, "THRU THE ROCKIES", font(FRANKLIN, 50, 700), ring_mid, 270, 112, INK, top=False)
    return img


# 1967 "the ACTION road": the flying Rio Grande over the slogan inside a leaning dashed
# parallelogram, as stencilled on the cabooses.


def oblique_text(text, f, fill, slant=0.22):
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    l, t, r, b = probe.textbbox((0, 0), text, font=f)
    w, h = r - l + int((b - t) * slant) + 8, b - t + 8
    tile = Image.new("RGBA", (w, h), CLEAR)
    ImageDraw.Draw(tile).text((4 - l + int((b - t) * slant), 4 - t), text, font=f, fill=fill)
    return tile.transform(tile.size, Image.AFFINE, (1, slant, 0, 0, 1, 0), Image.BICUBIC)


def draw_1967(frame=True):
    """With frame=False: the wordmark over the slogan alone, as on the covered hoppers."""
    W, H = 1600, 660
    img = Image.new("RGBA", (s(W), s(H)), CLEAR)
    d = ImageDraw.Draw(img)
    lean, m, line = 150, 20, 18
    corners = [(lean + m, m), (W - m, m), (W - lean - m, H - m), (m, H - m)]
    # Dashed outline, the dashes running round each side.
    dash, gap = 62, 26
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]) if frame else ():
        length = math.hypot(x1 - x0, y1 - y0)
        pos = 0.0
        while pos < length:
            e = min(pos + dash, length)
            a, b = pos / length, e / length
            d.line([(s(x0 + (x1 - x0) * a), s(y0 + (y1 - y0) * a)), (s(x0 + (x1 - x0) * b), s(y0 + (y1 - y0) * b))], fill=WHITE, width=s(line))
            pos = e + gap
    word = Image.open(FLYING).getchannel("A")
    word = word.crop(word.getbbox())
    # Fit the flying lettering above the slogan, centred where the leaning frame is at that height.
    top, bottom = 70, H - 265
    k = min(s(W - 2 * lean - 120) / word.width, s(bottom - top) / word.height)
    word = word.resize((int(word.width * k), int(word.height * k)), Image.LANCZOS)
    paint = Image.new("RGBA", word.size, WHITE)
    paint.putalpha(word)
    yc = (top + bottom) / 2
    xc = s(W / 2 + lean * (0.5 - yc / H)) if frame else s(W / 2)
    img.alpha_composite(paint, (int(xc - word.width / 2), int(s(yc) - word.height / 2)))
    tag_f = font(FRANKLIN, 128, 750)
    the = oblique_text("the", font(FRANKLIN, 120, 600), WHITE)
    action = oblique_text("ACTION", tag_f, WHITE)
    road = oblique_text("road", font(FRANKLIN, 120, 600), WHITE)
    y = s(H - 225)
    x = s(W / 2) - (the.width + action.width + road.width + s(60)) / 2
    img.alpha_composite(the, (int(x), int(y + s(8))))
    ax = x + the.width + s(30)
    img.alpha_composite(action, (int(ax), int(y)))
    # Underline beneath ACTION, tapering off to the left.
    uy = y + action.height + s(4)
    d.polygon([(ax - s(30), uy + s(8)), (ax + action.width - s(16), uy), (ax + action.width - s(22), uy + s(14)), (ax - s(30), uy + s(11))], fill=WHITE)
    img.alpha_composite(road, (int(ax + action.width + s(30)), int(y + s(8))))
    return img


def stripes4():
    """Four stripes the length of a caboose, for the gold Main Line cabooses. The decal
    stretches it to the car, so only the stripes' spacing matters here."""
    W, H = 2048, 256
    img = Image.new("RGBA", (W, H), CLEAR)
    d = ImageDraw.Draw(img)
    for i in range(4):
        y0 = H * (0.06 + i * 0.24)
        d.rectangle([0, y0, W, y0 + H * 0.15], fill=WHITE)
    img.save(os.path.join(OUT, "rgw-stripes4.png"))
    print("rgw-stripes4", img.size)


def stripes_solid():
    """A solid block (it stretches to its decal, as the stripes do), for the black grilles on
    the Prospector F-units, which the game doesn't let a scheme colour."""
    img = Image.new("RGBA", (64, 64), WHITE)
    img.save(os.path.join(OUT, "rgw-stripes-solid.png"))
    print("rgw-stripes-solid", img.size)


def reporting_mark():
    """"D&RGW" in spaced Roman capitals, as under the cab number on the switchers."""
    f = font(ROMAN, 120)
    img = Image.new("RGBA", (s(900), s(200)), CLEAR)
    spaced(ImageDraw.Draw(img), "D&RGW", f, 100, 20, 880, WHITE)
    save(img, "rgw-reporting-mark")


if __name__ == "__main__":
    if "--check" in sys.argv:
        check(sys.argv[-1])
    else:
        save(draw(False), "rgw-1926-stencil")
        save(draw(True), "rgw-1926-tricolor")
        save(draw_1936(), "rgw-1936-royal-moffat")
        save(draw_1948(), "rgw-1948-main-line")
        save(draw_1967(), "rgw-1967-action-road")
        save(draw_1967(frame=False), "rgw-action-road-plain")
        stripes4()
        stripes_solid()
        reporting_mark()
