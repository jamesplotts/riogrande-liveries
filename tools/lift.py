"""Lifts painted lettering off a reference photo into a clean white-on-transparent decal.

Straightens the patch with a four-point perspective warp, thresholds the paint against
the car body, keeps only pieces big enough to be lettering, and smooths the edges.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter


def coeffs(src, dst):
    # Perspective coefficients mapping output (dst) points back to input (src) points.
    a = []
    for (x, y), (u, v) in zip(dst, src):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    b = np.array(src).reshape(8)
    return np.linalg.solve(np.array(a, dtype=float), b)


def components(mask, min_px):
    # Flood-fill labelling; drop specks smaller than min_px.
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    keep = np.zeros_like(mask, dtype=bool)
    for y0 in range(h):
        for x0 in range(w):
            if not mask[y0, x0] or seen[y0, x0]:
                continue
            stack = [(y0, x0)]
            seen[y0, x0] = True
            pix = []
            while stack:
                y, x = stack.pop()
                pix.append((y, x))
                for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(pix) >= min_px:
                ys, xs = zip(*pix)
                keep[list(ys), list(xs)] = True
    return keep


def directional_close(mask, n, axis):
    grown = mask.copy()
    for k in range(1, n // 2 + 1):
        grown |= np.roll(mask, k, axis) | np.roll(mask, -k, axis)
    shrunk = grown.copy()
    for k in range(1, n // 2 + 1):
        shrunk &= np.roll(grown, k, axis) & np.roll(grown, -k, axis)
    return shrunk | mask


def lift(photo, quad, size, threshold, min_px, out, light=True, upscale=4, blur=2.2, close=0, mode="light", seams=0):
    im = Image.open(photo).convert("RGB")
    w, h = size
    c = coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)])
    patch = np.asarray(im.transform((w, h), Image.PERSPECTIVE, tuple(c), Image.BICUBIC), dtype=float)
    if mode == "yellow":
        # Gold or yellow paint: strong red and green, little blue. Grey grime scores near 0.
        a = (patch[..., 0] + patch[..., 1]) / 2 - patch[..., 2]
    else:
        a = patch @ [0.299, 0.587, 0.114]
    mask = a > threshold if light else a < threshold
    if close:
        # Fill thin things in front of the paint (handrails, stanchions): dilate, then erode.
        m = Image.fromarray((mask * 255).astype(np.uint8))
        m = m.filter(ImageFilter.MaxFilter(close)).filter(ImageFilter.MinFilter(close))
        mask = np.asarray(m) > 127
    if seams:
        # Bridge thin straight gaps (body panel seams) one direction at a time, so small
        # round counters inside letters stay open.
        mask = directional_close(directional_close(mask, seams, 1), seams, 0)
    mask = components(mask, min_px)
    big = Image.fromarray((mask * 255).astype(np.uint8)).resize((w * upscale, h * upscale), Image.BICUBIC)
    big = big.filter(ImageFilter.GaussianBlur(blur * upscale / 2))
    alpha = big.point(lambda v: 0 if v < 110 else (255 if v > 146 else (v - 110) * 7))
    img = Image.new("RGBA", big.size, (255, 255, 255, 0))
    img.putalpha(alpha)
    img = img.crop(img.getbbox())
    pad = 16
    framed = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (255, 255, 255, 0))
    framed.paste(img, (pad, pad))
    framed.save(out)
    return framed.size


if __name__ == "__main__":
    print(lift(*sys.argv[1:]))
