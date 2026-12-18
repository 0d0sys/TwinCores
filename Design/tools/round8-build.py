"""Round 8 plate compositor - Lumosea triptychs, 3840x1080."""
import os
import numpy as np
from PIL import Image, ImageEnhance, ImageChops, ImageFilter

REPO   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # <repo>/Design
ASSETS = os.path.join(REPO, "assets")   # all r8 source photos live here now
OUT    = os.path.join(REPO, "plates")   # writes straight into the repo

W, H = 3840, 1080
# panel zones with generous overlaps; bezel line sits at x=1920 (middle of crest)
LX0, LX1 = 0,    1480
CX0, CX1 = 1160, 2680
RX0, RX1 = 2360, 3840
SEAM = 340

def load(p):
    if not os.path.exists(p) and os.path.exists(p + ".jpg"):
        p = p + ".jpg"
    return Image.open(p).convert("RGB")

def panel(img, fx=0.5, fy=0.5, zoom=1.0):
    """Crop to 1920x1080 aspect with focal bias, resize."""
    w, h = 1920, 1080
    sw, sh = img.size
    ar = w / h
    if sw / sh > ar:
        ch = sh; cw = int(sh * ar)
    else:
        cw = sw; ch = int(sw / ar)
    if zoom > 1.0:
        cw = int(cw / zoom); ch = int(ch / zoom)
    x = int((sw - cw) * fx); y = int((sh - ch) * fy)
    return img.crop((x, y, x + cw, y + ch)).resize((w, h), Image.LANCZOS)

def grade(img, brightness=1.0, contrast=1.0, color=1.0, tint_col=None, tint_amt=0.0, gains=None, blackpt=0):
    x = ImageEnhance.Brightness(img).enhance(brightness)
    x = ImageEnhance.Contrast(x).enhance(contrast)
    x = ImageEnhance.Color(x).enhance(color)
    if gains:
        a = np.asarray(x).astype(np.float32)
        a *= np.array(gains, np.float32)[None, None, :]
        x = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if blackpt > 0:
        a = np.asarray(x).astype(np.float32)
        a = (a - blackpt) * (255.0 / (255.0 - blackpt))
        x = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if tint_col and tint_amt > 0:
        col = Image.new("RGB", img.size, tint_col)
        inv = ImageChops.invert(x)                      # per-channel "remaining headroom"
        diff = ImageChops.multiply(inv, col)            # colored lift, never blows out
        x = Image.blend(x, ImageChops.add(x, diff), tint_amt)
    return x

def scanlines(img, period=4, strength=0.07):
    a = np.asarray(img).astype(np.float32)
    yy = np.arange(a.shape[0], dtype=np.float32)
    m = (0.5 + 0.5 * np.cos(2 * np.pi * yy / period))[:, None, None]
    a *= (1.0 - m * strength)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def glitch(img, n=2, seed=7):
    """n thin horizontal bands with RGB-split + horizontal displacement."""
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.float32)
    Hh, Ww = a.shape[:2]
    for _ in range(n):
        y = int(rng.integers(int(Hh * 0.18), int(Hh * 0.8)))
        bh = int(rng.integers(4, 14))
        dx = int(rng.integers(-26, 26)) or 17
        band = a[y:y + bh].copy()
        band[:, :, 0] = np.roll(band[:, :, 0], dx, axis=1)
        band[:, :, 2] = np.roll(band[:, :, 2], -dx, axis=1)
        a[y:y + bh] = band
        a[y + bh:y + bh + 2] = np.roll(a[y + bh:y + bh + 2], dx // 2, axis=1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def cyber(img, duo=None, duo_amt=0.5, bloom=0.5, bloom_col=(0, 190, 255), ab=3, sat=1.15, con=1.0, scan=0.0, glitch_n=0):
    """Digital/cyberpunk post pass: chromatic aberration, saturation, duotone
    gradient-map, neon bloom over highlights."""
    if ab:
        a = np.asarray(img).astype(np.float32)
        a[:, :, 0] = np.roll(a[:, :, 0], -ab, axis=1)
        a[:, :, 2] = np.roll(a[:, :, 2],  ab, axis=1)
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if con != 1.0:
        img = ImageEnhance.Contrast(img).enhance(con)
    img = ImageEnhance.Color(img).enhance(sat)
    if duo:
        lo, hi = duo
        a = np.asarray(img).astype(np.float32) / 255.0
        lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
        lo = np.array(lo, np.float32) / 255.0
        hi = np.array(hi, np.float32) / 255.0
        mapped = lo + lum * (hi - lo)
        out = a * (1 - duo_amt) + mapped * duo_amt
        img = Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8))
    if bloom > 0:
        a = np.asarray(img).astype(np.float32)
        lum = a.mean(2)
        mask = np.clip((lum - 140) / 115.0, 0, 1)[..., None]
        bright = Image.fromarray(np.clip(a * mask, 0, 255).astype(np.uint8))
        glow = bright.filter(ImageFilter.GaussianBlur(22))
        gc = Image.new("RGB", img.size, bloom_col)
        g = ImageChops.multiply(glow, gc)
        img = ImageChops.screen(img, ImageEnhance.Brightness(g).enhance(bloom))
    if scan > 0:
        img = scanlines(img, strength=scan)
    if glitch_n:
        img = glitch(img, n=glitch_n)
    return img

def scrim(img, top=0.0, bottom=0.0, color=(2, 5, 7)):
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    yy = np.linspace(0, 1, h)[:, None, None]
    m = np.zeros((h, w, 1), np.float32)
    if top:    m = np.maximum(m, np.clip((0.30 - yy) / 0.30, 0, 1) * top)
    if bottom: m = np.maximum(m, np.clip((yy - 0.66) / 0.34, 0, 1) * bottom)
    col = np.array(color, np.float32)[None, None, :] / 255.0
    out = a * (1 - m) + col * 255.0 * m
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def join_shade(img, amount=0.16, extra=None):
    """Smooth dark valleys over the two panel joins to hide luminance mismatch."""
    a = np.asarray(img).astype(np.float32)
    xs = np.arange(W, dtype=np.float32)
    prof = np.exp(-((xs - 1570) / 190.0) ** 2) + np.exp(-((xs - 2290) / 190.0) ** 2)
    for ex, ew, ea in (extra or []):
        prof = prof + np.exp(-((xs - ex) / ew) ** 2) * ea
    prof = np.clip(prof * amount, 0, 0.6)[None, :, None]
    a *= (1.0 - prof)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def compose(panels, fname, global_grade=None, shade=0.16, extra=None, cy=None):
    base = Image.new("RGB", (W, H))
    layers = []
    for (path, fx, fy, zoom, gr) in panels:
        p = panel(load(path), fx, fy, zoom)
        if gr:
            p = grade(p, *gr[:3], tint_col=gr[3], tint_amt=gr[4],
                      gains=gr[5] if len(gr) > 5 else None,
                      blackpt=gr[6] if len(gr) > 6 else 0)
        layer = Image.new("RGB", (W, H))
        if len(layers) == 0:   layer.paste(p, (LX0, 0))
        elif len(layers) == 1: layer.paste(p, ((W - 1920) // 2, 0))
        else:                  layer.paste(p, (RX1 - 1920, 0))
        layers.append(layer)
    base = layers[0]
    for i in (1, 2):
        if i == 1:
            a, b, c, d = CX0, CX0 + SEAM, CX1 - SEAM, CX1
            hard_from = None
        else:
            a, b, c, d = RX0, RX0 + SEAM, RX1, RX1
            hard_from = RX0 + SEAM
        xs = np.arange(W)
        alpha = np.zeros(W, np.float32)
        alpha = np.maximum(alpha, np.where((xs >= b) & (xs <= c), 1.0, 0.0))
        r = np.clip((xs - a) / max(1, b - a), 0, 1)
        alpha = np.maximum(alpha, np.where((xs >= a) & (xs < b), r, 0.0))
        if hard_from is None:
            r = np.clip((d - xs) / max(1, d - c), 0, 1)
            alpha = np.maximum(alpha, np.where((xs > c) & (xs <= d), r, 0.0))
        else:
            alpha = np.where(xs >= hard_from, 1.0, alpha)
        m = np.zeros((H, W), np.uint8)
        m[:] = (alpha * 255).astype(np.uint8)[None, :]
        base = Image.composite(layers[i], base, Image.fromarray(m))
    if global_grade:
        g = global_grade
        base = grade(base, *g[:3], tint_col=g[3], tint_amt=g[4],
                     gains=g[5] if len(g) > 5 else None,
                     blackpt=g[6] if len(g) > 6 else 0)
    base = join_shade(base, shade, extra)
    if cy:
        base = cyber(base, **cy)
    base = scrim(base, top=0.34, bottom=0.42)
    base.save(os.path.join(OUT, fname), quality=92, subsampling=1)
    print("wrote", fname, base.size)

P = lambda n: os.path.join(ASSETS, n)
L = P  # house-library assets now live in the same folder as hunted sources

# NOTE: Tidewater Neon and Glacial Drift were combined into the fully-procedural
# NEON DRIFT plate after user feedback — see round8-neon-drift.py in this folder.
# Their photo sources remain in Design/assets for reference.

# ---------------- 1. EMBER TIDE (v3: void -> eruption -> magma, blacks+red) ----------------
compose([
    (P("void-Milky-Way-by-John-Fowler.jpg"), 0.5, 0.62, 1.0, (0.52, 1.20, 0.50, (70, 22, 26), 0.10, (1.04, 0.90, 0.92), 22)),
    (P("erupt-Eruption-at-Night-Flickr-incidencematrix.jpg"), 0.0, 0.10, 1.9, (1.04, 1.10, 1.24, (200, 70, 30), 0.10, (1.18, 0.88, 0.72), 30)),
    (P("lava2-Erta-ale-lac-de-lave-2001.jpg"), 0.45, 0.5, 1.05, (0.95, 1.28, 1.32, (205, 80, 35), 0.14, (1.22, 0.88, 0.66), 34)),
], "lumosea-r8-ember-tide.jpg", shade=0.10, extra=[(2560, 180, 1.0), (1480, 160, 0.5)],
global_grade=(0.96, 1.10, 1.22, (200, 60, 20), 0.08, (1.16, 0.90, 0.74), 28),
cy=dict(bloom=0.40, bloom_col=(255, 90, 25), ab=0, sat=1.05))

# ---------------- 4. MOONRISE TIDEWELL ----------------
compose([
    (P("nightforest-Krasnoyarsk-Reservoir-Lake-shore-at-dusk-Forest-trees-Russia.jpg"), 0.5, 0.5, 1.05, (0.90, 1.02, 1.00, (30, 55, 80), 0.14)),
    (L("pexels-19765197.jpg"),          0.5, 0.28, 1.0,  (0.94, 1.08, 0.78, (110, 150, 185), 0.18)),
    (L("pexels-10910952.jpg"),          0.55, 0.45, 1.05, (0.72, 1.08, 1.12, (70, 115, 155), 0.22)),
], "lumosea-r8-moonrise-tidewell.jpg")