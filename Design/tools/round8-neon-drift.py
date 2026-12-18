"""NEON DRIFT — fully procedural digital triptych, 3840x1080. No photo sources."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plates")
os.makedirs(OUT, exist_ok=True)

W, H = 3840, 1080
PW, PH = 1920, 1080
S = 2  # supersample

CYAN    = (0, 225, 255)
MAGENTA = (255, 60, 200)
VIOLET  = (150, 80, 255)
DEEP    = (10, 14, 30)

random.seed(11)
np.random.seed(11)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def new_canvas(w, h, top_col, bot_col, horizon=0.60):
    """Vertical two-stop gradient."""
    top = np.array(top_col, np.float32)
    bot = np.array(bot_col, np.float32)
    yy = np.linspace(0, 1, h)[:, None, None]
    g = top[None, None, :] + (bot - top)[None, None, :] * np.clip(yy / horizon, 0, 1)
    below = np.clip((yy - horizon) / (1 - horizon), 0, 1)
    g = g * (1 - below * 0.5)  # floor zone slightly darker
    g = np.broadcast_to(g, (h, w, 3)).copy()
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), int(horizon * h)

def add_glow(img, glow_layer, radius, amount, dim=0.30):
    g = ImageEnhance.Brightness(glow_layer).enhance(dim)
    g = g.filter(ImageFilter.GaussianBlur(radius))
    return ImageChops.screen(img, ImageEnhance.Brightness(g).enhance(amount))

def stars(draw, glow, w, hy, n=220):
    for _ in range(n):
        x = random.randint(0, w - 1)
        y = random.randint(0, int(hy * 0.92))
        b = random.random()
        if b < 0.75:
            draw.point((x, y), fill=(140, 160, 200))
        elif b < 0.95:
            r = 2
            draw.ellipse([x - r, y - r, x + r, y + r], fill=(190, 210, 255))
        else:
            r = random.randint(3, 5)
            c = random.choice([CYAN, MAGENTA, (200, 220, 255)])
            draw.ellipse([x - r, y - r, x + r, y + r], fill=c)
            glow.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=c)

def grid_floor(draw, glow, w, hy, vp_x, col, glow_col, n_fan=16, gap=300, rows=9):
    """Perspective grid floor from vanishing point."""
    for i in range(-n_fan, n_fan + 1):
        x0 = vp_x + i * 40
        x1 = vp_x + i * gap
        draw.line([(vp_x, hy), (x1, PH * S)], fill=col, width=2)
    for k in range(1, rows + 1):
        t = (k / rows) ** 2.0
        y = hy + (PH * S - hy) * t
        fade = 0.35 + 0.65 * t
        c = tuple(int(v * fade) for v in col)
        draw.line([(0, y), (w, y)], fill=c, width=2)
        gc = tuple(min(255, int(v * fade * 1.6)) for v in glow_col)
        glow.line([(0, y), (w, y)], fill=gc, width=3)

# ---------- LEFT PANEL: DATA FOREST ----------
def panel_forest():
    img, hy = new_canvas(PW * S, PH * S, (4, 5, 12), (16, 8, 30), horizon=0.62)
    glow = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(img)
    g = ImageDraw.Draw(glow)
    stars(d, g, PW * S, hy, n=160)
    grid_floor(d, g, PW * S, hy, PW * S // 2, (105, 38, 90), (200, 70, 150),
               gap=280, rows=8)
    # neon data towers
    cols_x = sorted(random.sample(range(60, PW * S - 60), 26))
    for x in cols_x:
        hgt = int(PH * S * random.uniform(0.22, 0.68))
        wpx = random.randint(4, 15) * 1
        col = random.choices([CYAN, VIOLET, MAGENTA], weights=[0.38, 0.28, 0.34])[0]
        dim = tuple(int(v * 0.75) for v in col)
        d.rectangle([x - wpx // 2, hy - hgt, x + wpx // 2, hy], fill=dim)
        g.rectangle([x - wpx // 2, hy - hgt, x + wpx // 2, hy], fill=col)
        # data tick marks
        for ty in range(hy - hgt + 20, hy - 10, random.randint(26, 60)):
            tw = wpx * random.randint(3, 8)
            d.line([(x - tw // 2, ty), (x + tw // 2, ty)],
                   fill=tuple(int(v * 0.5) for v in col), width=2)
        # node dot on top
        d.ellipse([x - 5, hy - hgt - 10, x + 5, hy - hgt], fill=col)
        g.ellipse([x - 14, hy - hgt - 19, x + 14, hy - hgt + 9], fill=col)
    img = add_glow(img, glow, 30, 1.15)
    img = add_glow(img, glow, 8, 0.6, dim=0.18)
    return img

# ---------- CENTER PANEL: WAVEFORM CREST ----------
def panel_wave():
    img, hy = new_canvas(PW * S, PH * S, (4, 6, 14), (10, 10, 34), horizon=0.42)
    glow = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(img)
    g = ImageDraw.Draw(glow)
    stars(d, g, PW * S, hy, n=140)
    cx = PW * S // 2
    R = 16
    step = 7 * S
    for r in range(R):
        t = r / (R - 1)
        ybase = hy + (PH * S - hy) * (t ** 1.55) * 0.98
        amp = (PH * S) * (0.012 + 0.085 * t)
        pts = []
        for x in range(0, PW * S + step, step):
            w1 = math.sin(x / (150.0 * S) + r * 0.55)
            w2 = math.sin(x / (47.0 * S) * 1.0 + r * 1.31)
            yv = ybase + (w1 * 0.62 + w2 * 0.38) * amp
            # crest bump peaking at cx (the monitor seam)
            bump = math.exp(-((x - cx) / (430.0 * S)) ** 2)
            yv -= bump * (PH * S) * (0.05 + 0.13 * t)
            pts.append((x, yv))
        col = lerp(VIOLET, MAGENTA, t)
        if t > 0.55:
            col = lerp(MAGENTA, CYAN, (t - 0.55) / 0.45)
        bright = 0.55 + 0.75 * t
        c = tuple(min(255, int(v * bright)) for v in col)
        d.line(pts, fill=c, width=max(2, int(2.4 * S * (0.5 + t))))
        gc = tuple(min(255, int(v * bright * 1.5)) for v in col)
        g.line(pts, fill=gc, width=max(3, int(3.4 * S * (0.5 + t))))
    # crest highlight: the seam itself burns brightest
    peak = [(x, hy - (PH * S) * 0.16 * math.exp(-((x - cx) / (330.0 * S)) ** 2))
            for x in range(0, PW * S, 6)]
    d.line(peak, fill=(255, 255, 255), width=3 * S)
    g.line(peak, fill=(180, 240, 255), width=6 * S)
    img = add_glow(img, glow, 30, 1.0)
    img = add_glow(img, glow, 7, 0.5, dim=0.15)
    return img

# ---------- RIGHT PANEL: ABYSS CORE ----------
def panel_core():
    img, hy = new_canvas(PW * S, PH * S, (3, 4, 10), (8, 6, 24), horizon=0.34)
    glow = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(img)
    g = ImageDraw.Draw(glow)
    stars(d, g, PW * S, hy, n=170)
    grid_floor(d, g, PW * S, hy, PW * S // 2, (30, 45, 90), (60, 90, 170),
               gap=340, rows=10)
    ccx, ccy = PW * S // 2, int(PH * S * 0.60)
    # radial core glow
    for rad, alpha in [(340, 70), (240, 110), (150, 170), (80, 230)]:
        c = lerp(MAGENTA, CYAN, 1 - rad / 340.0)
        c = tuple(min(255, int(v * alpha / 255 * 2)) for v in c)
        d.ellipse([ccx - rad, ccy - rad // 2, ccx + rad, ccy + rad // 2],
                  outline=c, width=max(2, rad // 40))
        g.ellipse([ccx - rad, ccy - rad // 2, ccx + rad, ccy + rad // 2],
                  outline=c, width=max(3, rad // 26))
    # core heart
    d.ellipse([ccx - 26, ccy - 13, ccx + 26, ccy + 13], fill=(230, 245, 255))
    g.ellipse([ccx - 60, ccy - 30, ccx + 60, ccy + 30], fill=(120, 220, 255))
    # vertical data shafts rising from the core
    for _ in range(14):
        x = ccx + random.randint(-360, 360) * 2
        top = ccy - random.randint(200, 620)
        col = random.choice([CYAN, MAGENTA, VIOLET])
        d.line([(x, ccy), (x, top)], fill=tuple(int(v * 0.4) for v in col), width=2)
        g.line([(x, ccy), (x, top)], fill=col, width=3)
    # drifting particles
    for _ in range(60):
        x = random.randint(0, PW * S - 1)
        y = random.randint(int(PH * S * 0.25), PH * S - 1)
        c = random.choice([CYAN, MAGENTA, (180, 200, 255)])
        d.point((x, y), fill=c)
    img = add_glow(img, glow, 30, 1.25)
    img = add_glow(img, glow, 8, 0.65, dim=0.20)
    return img

# ---------- ASSEMBLY (same contract as photo plates) ----------
def shrink(p):
    return p.resize((PW, PH), Image.LANCZOS)

LX0, CX0, CX1, RX0, RX1 = 0, 1160, 2680, 2360, 3840
SEAM = 340

def crossfade(layers):
    base = layers[0]
    for i, (a, b, c, dd, hard) in enumerate([
        (CX0, CX0 + SEAM, CX1 - SEAM, CX1, None),
        (RX0, RX0 + SEAM, RX1, RX1, RX0 + SEAM),
    ], start=1):
        xs = np.arange(W)
        alpha = np.zeros(W, np.float32)
        r = np.clip((xs - a) / max(1, b - a), 0, 1)
        alpha = np.where((xs >= a) & (xs < b), r, alpha)
        alpha = np.where((xs >= b) & (xs <= c), 1.0, alpha)
        if hard is None:
            r = np.clip((dd - xs) / max(1, dd - c), 0, 1)
            alpha = np.where((xs > c) & (xs <= dd), r, alpha)
        else:
            alpha = np.where(xs >= hard, 1.0, alpha)
        m = np.zeros((PH, W), np.uint8)
        m[:] = (alpha * 255).astype(np.uint8)[None, :]
        full = Image.new("RGB", (W, PH))
        full.paste(layers[i], ((W - PW) // 2 if i == 1 else RX1 - PW, 0))
        base = Image.composite(full, base, Image.fromarray(m))
    return base

def join_shade(img, pairs, amount=0.16):
    a = np.asarray(img).astype(np.float32)
    xs = np.arange(W, dtype=np.float32)
    prof = np.zeros_like(xs)
    for cx, sg in pairs:
        prof = prof + np.exp(-((xs - cx) / sg) ** 2)
    prof = np.clip(prof * amount, 0, 0.6)[None, :, None]
    a *= (1.0 - prof)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def aberration(img, ab=3):
    a = np.asarray(img).astype(np.float32)
    a[:, :, 0] = np.roll(a[:, :, 0], -ab, axis=1)
    a[:, :, 2] = np.roll(a[:, :, 2],  ab, axis=1)
    a[:, -ab:, 0] = a[:, -ab - 1:-ab, 0]   # kill wrap-around fringes at edges
    a[:, :ab, 2] = a[:, ab:ab + 1, 2]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def scanlines(img, period=4, strength=0.07):
    a = np.asarray(img).astype(np.float32)
    yy = np.arange(a.shape[0], dtype=np.float32)
    m = (0.5 + 0.5 * np.cos(2 * np.pi * yy / period))[:, None, None]
    a *= (1.0 - m * strength)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def glitch(img, n=2, seed=7):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.float32)
    for _ in range(n):
        y = int(rng.integers(int(PH * 0.18), int(PH * 0.8)))
        bh = int(rng.integers(4, 14))
        dx = int(rng.integers(-26, 26)) or 17
        band = a[y:y + bh].copy()
        band[:, :, 0] = np.roll(band[:, :, 0], dx, axis=1)
        band[:, :, 2] = np.roll(band[:, :, 2], -dx, axis=1)
        a[y:y + bh] = band
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def scrims(img, top=0.34, bottom=0.42):
    a = np.asarray(img).astype(np.float32)
    h = a.shape[0]
    yy = np.linspace(0, 1, h)[:, None, None]
    m = np.maximum(np.clip((0.30 - yy) / 0.30, 0, 1) * top,
                   np.clip((yy - 0.66) / 0.34, 0, 1) * bottom)
    col = np.array((2, 5, 7), np.float32)[None, None, :] / 255.0
    a = a * (1 - m) + col * 255.0 * m
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

plates = [shrink(panel_forest()), shrink(panel_wave()), shrink(panel_core())]
slots = [LX0, (W - PW) // 2, RX1 - PW]

def crossfade(plates, slots):
    base = Image.new("RGB", (W, PH))
    base.paste(plates[0], (slots[0], 0))
    for i in (1, 2):
        full = Image.new("RGB", (W, PH))
        full.paste(plates[i], (slots[i], 0))
        xs = np.arange(W)
        if i == 1:
            a, b, c, dd, hard = CX0, CX0 + SEAM, CX1 - SEAM, CX1, None
        else:
            a, b, c, dd, hard = RX0, RX0 + SEAM, RX1, RX1, RX0 + SEAM
        alpha = np.zeros(W, np.float32)
        r = np.clip((xs - a) / max(1, b - a), 0, 1)
        alpha = np.where((xs >= a) & (xs < b), r, alpha)
        alpha = np.where((xs >= b) & (xs <= c), 1.0, alpha)
        if hard is None:
            r = np.clip((dd - xs) / max(1, dd - c), 0, 1)
            alpha = np.where((xs > c) & (xs <= dd), r, alpha)
        else:
            alpha = np.where(xs >= hard, 1.0, alpha)
        m = np.zeros((PH, W), np.uint8)
        m[:] = (alpha * 255).astype(np.uint8)[None, :]
        base = Image.composite(full, base, Image.fromarray(m))
    return base

base = crossfade(plates, slots)
base = join_shade(base, [(1570, 190), (2290, 190)], amount=0.12)
base = aberration(base, ab=3)
base = scanlines(base, strength=0.08)
base = glitch(base, n=3)
base = scrims(base)
path = os.path.join(OUT, "lumosea-r8-neon-drift.jpg")
base.save(path, quality=92, subsampling=1)
print("wrote", path, base.size)