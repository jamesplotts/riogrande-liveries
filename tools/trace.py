"""Redraws a lifted decal mask as smooth outlines, the way a sign painter would.

potrace fits Bezier curves and sharp corners through the bumpy edge of a photo lift,
dropping specks; the outline is then filled back in at high resolution. Run with the
venv's python (.venv/bin/python), which has potracer.
"""
import sys
import numpy as np
import potrace
from PIL import Image, ImageChops, ImageDraw


def bezier(p0, p1, p2, p3, n=24):
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        yield (u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
               u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1])


def trace(src, out, work_width=1400, scale=3, turdsize=40, alphamax=1.1, opttolerance=0.3):
    im = Image.open(src)
    alpha = im.getchannel("A") if im.mode == "RGBA" else im.convert("L")
    w = work_width
    h = round(alpha.height * w / alpha.width)
    alpha = alpha.resize((w, h), Image.LANCZOS)
    # This port traces the False pixels, so hand it the background as True.
    bm = potrace.Bitmap(np.asarray(alpha) <= 127)
    plist = bm.trace(turdsize=turdsize, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY,
                     alphamax=alphamax, opticurve=True, opttolerance=opttolerance)
    fill = Image.new("1", (w * scale, h * scale), 0)
    for curve in plist:
        pts = []
        cur = (curve.start_point.x * scale, curve.start_point.y * scale)
        pts.append(cur)
        for seg in curve.segments:
            end = (seg.end_point.x * scale, seg.end_point.y * scale)
            if seg.is_corner:
                pts.append((seg.c.x * scale, seg.c.y * scale))
                pts.append(end)
            else:
                pts.extend(bezier(cur, (seg.c1.x * scale, seg.c1.y * scale), (seg.c2.x * scale, seg.c2.y * scale), end))
            cur = end
        shape = Image.new("1", fill.size, 0)
        ImageDraw.Draw(shape).polygon(pts, fill=1)
        # Outlines nest (letters, then their holes), so each one flips what it covers.
        fill = ImageChops.logical_xor(fill, shape)
    a = fill.convert("L").resize((w * scale // 2, h * scale // 2), Image.LANCZOS)
    img = Image.new("RGBA", a.size, (255, 255, 255, 0))
    img.putalpha(a)
    img.save(out)
    return img.size


if __name__ == "__main__":
    print(trace(sys.argv[1], sys.argv[2]))
