"""Prepare transparent sticker PNGs + a halftone portrait for the portfolio.

Run from anywhere:
    python kidsite/tools/prepare_assets.py
"""
from __future__ import annotations

import os
from collections import deque

from PIL import Image, ImageDraw, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "images")
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

# name -> (output name, keying mode)
JOBS = {
    "download (3).jpg": ("cam", "silhouette"),
    "download (4).jpg": ("heart", "dark-heart"),
    "Download premium png of PNG Vintage eye torn paper illustration_ by Hein about eye png, eye, halftone eye, vintage eye, and black hole 17712510.jpg": ("eye", "dark"),
    "Download premium png of PNG Vintage hand holding pencil by Hein about pencil, hand pencil, collage, monochrome, and hand halftone 17712409.jpg": ("pencil", "white"),
    "Download premium png of PNG Vintage laptop illustration sticker_ by Hein about halftone, retro computer sticker, laptop halftone, laptop, and sticker 17874249.jpg": ("laptop", "dark"),
    "vintage loptap PNG  #loptap #png #pinterest.jpg": ("laptop-small", "silhouette"),
    "Vintage Magnifying Glass Sticker - Download Free Retro Hand Holding Magnifier.jpg": ("magnifier", "white"),
    "vintage stickers! follow for more!.jpg": ("cat", "dark"),
}


def lum(p):
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def key_silhouette(im):
    """Keep only the outer sticker silhouette (used for clean scans without
    a closed white border, where a plain flood fill leaks into the artwork)."""
    w, h = im.size
    px = im.load()
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    base = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
    tol = 16

    fg = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            p = px[x, y]
            if max(abs(p[i] - base[i]) for i in range(3)) > tol:
                fg[row + x] = 1

    # largest 4-connected component = the sticker
    seen = bytearray(w * h)
    best = []
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if not fg[i] or seen[i]:
                continue
            comp = []
            q = deque([(x, y)])
            seen[i] = 1
            while q:
                cx, cy = q.popleft()
                comp.append(cy * w + cx)
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        j = ny * w + nx
                        if fg[j] and not seen[j]:
                            seen[j] = 1
                            q.append((nx, ny))
            if len(comp) > len(best):
                best = comp

    mask = bytearray(w * h)
    for i in best:
        mask[i] = 1

    # fill holes: flood the outside of the mask from the image border
    outside = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            i = y * w + x
            if not mask[i] and not outside[i]:
                outside[i] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            i = y * w + x
            if not mask[i] and not outside[i]:
                outside[i] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                i = ny * w + nx
                if not mask[i] and not outside[i]:
                    outside[i] = 1
                    q.append((nx, ny))

    alpha = Image.new("L", (w, h), 255)
    ap = alpha.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            if outside[row + x]:
                ap[x, y] = 0
    return alpha


def fill_heart_hole(im, alpha):
    """The heart-hands scan has a baked checkerboard inside the hand heart.

    Paint that enclosed area with paper white so it reads as a clean cut-out
    instead of a fake transparency pattern.
    """
    w, h = im.size
    rgb = im.load()
    grey = ImageOps.grayscale(im).load()
    out = im.copy()
    op = out.load()

    # The white sticker border encloses the checkerboard, so a fill from the
    # centre stops exactly at the inside edge of the hands.
    seed = (w // 2, h // 2)
    if grey[seed] > 170:
        seed = (int(w * 0.45), int(h * 0.45))

    seen = bytearray(w * h)
    q = deque([seed])
    seen[seed[1] * w + seed[0]] = 1
    while q:
        x, y = q.popleft()
        op[x, y] = (255, 255, 255)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                i = ny * w + nx
                if not seen[i] and grey[nx, ny] < 165:
                    seen[i] = 1
                    q.append((nx, ny))
    return out


def key_image(path, mode):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()

    # average of the corners = background reference for flat scans
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    base = tuple(sum(c[i] for c in corners) // 4 for i in range(3))

    if mode == "silhouette":
        alpha = key_silhouette(im).filter(ImageFilter.GaussianBlur(0.7))
        rgba = im.convert("RGBA")
        rgba.putalpha(alpha)
        return finish(rgba, im.size)

    def accepted(p):
        if mode in ("dark", "dark-heart"):
            # dark checkerboard + baked shadow; white sticker border stops it
            return lum(p) < 150
        if mode == "white":
            # near-pure white paper; off-white sticker border survives
            return min(p) >= 246
        # flat grey scan (camera / small laptop)
        return max(abs(p[i] - base[i]) for i in range(3)) <= 16

    transparent = bytearray(w * h)
    q = deque()

    def push(x, y):
        idx = y * w + x
        if not transparent[idx] and accepted(px[x, y]):
            transparent[idx] = 1
            q.append((x, y))

    for x in range(w):
        push(x, 0)
        push(x, h - 1)
    for y in range(h):
        push(0, y)
        push(w - 1, y)

    while q:
        x, y = q.popleft()
        if x > 0:
            push(x - 1, y)
        if x < w - 1:
            push(x + 1, y)
        if y > 0:
            push(x, y - 1)
        if y < h - 1:
            push(x, y + 1)

    alpha = Image.new("L", (w, h), 255)
    ap = alpha.load()
    for y in range(h):
        row = y * w
        for x in range(w):
            if transparent[row + x]:
                ap[x, y] = 0

    # soften the cut a touch so JPEG edges do not look crunchy
    alpha = alpha.filter(ImageFilter.GaussianBlur(0.6))
    if mode == "dark-heart":
        im = fill_heart_hole(im, alpha)
    rgba = im.convert("RGBA")
    rgba.putalpha(alpha)
    return finish(rgba, (w, h))


def finish(rgba, size):
    """Trim, downscale and keep the stickers monochrome to save weight."""
    w, h = size
    bbox = rgba.getbbox()
    if bbox:
        pad = 6
        rgba = rgba.crop(
            (
                max(0, bbox[0] - pad),
                max(0, bbox[1] - pad),
                min(w, bbox[2] + pad),
                min(h, bbox[3] + pad),
            )
        )

    # keep files light but crisp enough for retina cards
    max_side = 820
    if max(rgba.size) > max_side:
        scale = max_side / max(rgba.size)
        rgba = rgba.resize(
            (round(rgba.width * scale), round(rgba.height * scale)), Image.LANCZOS
        )
    return rgba


def make_halftone(path, out_name, target_w=1000, cell=6):
    im = Image.open(path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)

    # portrait crop: keep head + shoulders
    w, h = im.size
    im = im.crop((0, 0, w, min(h, int(w * 1.22))))

    canvas = Image.new("RGBA", im.size, (255, 255, 255, 255))
    canvas.alpha_composite(im)
    g = ImageOps.grayscale(canvas)
    g = ImageOps.autocontrast(g, cutoff=1)
    g = g.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=3))

    scale = target_w / g.width
    gw, gh = target_w, round(g.height * scale)
    g = g.resize((gw, gh), Image.LANCZOS)
    alpha = im.split()[-1].resize((gw, gh), Image.LANCZOS)

    cols = gw // cell
    rows = gh // cell
    small = g.resize((cols, rows), Image.LANCZOS)
    small_a = alpha.resize((cols, rows), Image.LANCZOS)
    sp = small.load()
    sap = small_a.load()

    ss = 3  # supersample for smooth dots
    out = Image.new("RGBA", (cols * cell * ss, rows * cell * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    ink = (17, 16, 14, 255)
    max_r = cell * 0.66 * ss

    for y in range(rows):
        for x in range(cols):
            a = sap[x, y] / 255
            if a < 0.35:
                continue
            L = sp[x, y] / 255
            # darkness -> dot area; gamma keeps midtones from going muddy
            r = max_r * (1 - L) ** 0.78 * a
            if r < 0.35 * ss:
                continue
            cx = x * cell * ss + (cell * ss) / 2
            cy = y * cell * ss + (cell * ss) / 2
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ink)

    out = out.resize((cols * cell, rows * cell), Image.LANCZOS)
    out = out.crop(out.getbbox())
    path = os.path.join(OUT, out_name)
    out.save(path, "WEBP", quality=90, method=6)
    print("halftone:", out_name, out.size, os.path.getsize(path) // 1024, "KB")


def main():
    for name, (out_name, mode) in JOBS.items():
        src = os.path.join(SRC, name)
        if not os.path.exists(src):
            print("missing:", name)
            continue
        img = key_image(src, mode)
        dst = os.path.join(OUT, out_name + ".webp")
        img.save(dst, "WEBP", quality=88, method=6)
        print(f"{out_name:12s} {img.size}  {os.path.getsize(dst) // 1024} KB")

    portrait = os.path.join(os.path.dirname(ROOT), "images", "frontpic.png")
    if os.path.exists(portrait):
        make_halftone(portrait, "portrait-halftone.webp")
        # a small colour copy for the about section, downscaled
        p = Image.open(portrait).convert("RGBA")
        bbox = p.getbbox()
        if bbox:
            p = p.crop(bbox)
        p.thumbnail((520, 720), Image.LANCZOS)
        p.save(os.path.join(OUT, "portrait.webp"), "WEBP", quality=90, method=6)
        print("portrait copied:", p.size)


if __name__ == "__main__":
    main()
