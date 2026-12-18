"""QUIET VOID — lowkey dark-space triptych, 3840x1080. 100% procedural."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plates")
os.makedirs(OUT, exist_ok=True)

W, H = 3840, 1080
PW, PH = 1920, 1080
S = 2

CYAN    = (0, 190, 230)
VIOLET  = (120, 80, 200)
MAGENTA = (200, 60, 160)
WARM    = (230, 150, 100)

random.seed(23)
np.random.seed(23)

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def new_canvas(w, h, top_col, bot_col, horizon=0.60):
    top = np.array(top_col, np.float32)
    bot = np.array(bot_col, np.float32)
    yy = np.linspace(0, 1, h)[:, None, None]
    g = top[None, None, :] + (bot - top)[None, None, :] * np.clip(yy / horizon, 0, 1)
    below = np.clip((yy - horizon) / (1 - horizon), 0, 1)
    g = g * (1 - below * 0.4)
    g = np.broadcast_to(g, (h, w, 3)).copy()
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)), int(horizon * h)

def add_glow(img, glow_layer, radius, amount, dim=0.30):
    g = ImageEnhance.Brightness(glow_layer).enhance(dim)
    g = g.filter(ImageFilter.GaussianBlur(radius))
    return ImageChops.screen(img, ImageEnhance.Brightness(g).enhance(amount))

def nebula(img, cx, cy, rx, ry, col, blur=260, amount=0.55, dim=0.5):
    """Soft colored wash blob."""
    layer = Image.new("RGB", img.size, (0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return ImageChops.screen(img, ImageEnhance.Brightness(layer).enhance(amount))

def faint_stars(img, n=130, ymax=0.85, bright_max=150):
    a = np.asarray(img).astype(np.float32)
    h, w = a.shape[:2]
    rng = np.random.default_rng(random.randint(0, 9999))
    for _ in range(n):
        x = rng.integers(0, w); y = rng.integers(0, int(h * ymax))
        b = rng.uniform(30, bright_max)
        a[y, x] = np.minimum(255, a[y, x] + b)
        if rng.random() < 0.06:  # tiny cross glow on a few
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                xx, yyy = x+dx, y+dy
                if 0 <= xx < w and 0 <= yyy < h:
                    a[yyy, xx] = np.minimum(255, a[yyy, xx] + b * 0.4)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------- LEFT: near-empty void, violet nebula whisper ----------
def panel_void_left():
    img, hy = new_canvas(PW * S, PH * S, (2, 3, 8), (7, 5, 15), horizon=0.72)
    img = nebula(img, int(PW * S * 0.34), int(PH * S * 0.30),
                 520 * S // 2, 300 * S // 2, (26, 16, 52), blur=300, amount=0.9)
    img = nebula(img, int(PW * S * 0.75), int(PH * S * 0.55),
                 420 * S // 2, 240 * S // 2, (10, 20, 44), blur=280, amount=0.8)
    img = faint_stars(img, n=150, bright_max=140)
    # one faint drifting streak (satellite) diagonal upper area
    d = ImageDraw.Draw(img)
    d.line([(int(PW*S*0.55), int(PH*S*0.18)), (int(PW*S*0.72), int(PH*S*0.235))],
           fill=(90, 100, 130), width=2)
    return img

# ---------- CENTER: whisper waveform crest on the seam ----------
def panel_void_wave():
    img, hy = new_canvas(PW * S, PH * S, (2, 3, 9), (6, 7, 16), horizon=0.46)
    img = nebula(img, int(PW * S * 0.5), int(PH * S * 0.30),
                 500 * S // 2, 220 * S // 2, (8, 16, 38), blur=300, amount=0.85)
    d = ImageDraw.Draw(img)
    # hairline horizon
    d.line([(0, hy), (PW * S, hy)], fill=(38, 48, 74), width=2)
    cx = PW * S // 2
    R = 10
    step = 7 * S
    glow = Image.new("RGB", img.size, (0, 0, 0))
    g = ImageDraw.Draw(glow)
    for r in range(R):
        t = r / (R - 1)
        ybase = hy + (PH * S - hy) * (t ** 1.55) * 0.98
        amp = (PH * S) * (0.008 + 0.055 * t)
        pts = []
        for x in range(0, PW * S + step, step):
            w1 = math.sin(x / (150.0 * S) + r * 0.55)
            w2 = math.sin(x / (47.0 * S) + r * 1.31)
            yv = ybase + (w1 * 0.62 + w2 * 0.38) * amp
            bump = math.exp(-((x - cx) / (430.0 * S)) ** 2)
            yv -= bump * (PH * S) * (0.035 + 0.095 * t)
            pts.append((x, yv))
        base_col = lerp(VIOLET, MAGENTA, t)
        if t > 0.55:
            base_col = lerp(MAGENTA, CYAN, (t - 0.55) / 0.45)
        c = tuple(int(v * (0.30 + 0.45 * t)) for v in base_col)
        d.line(pts, fill=c, width=max(2, int(1.8 * S)))
        gc = tuple(int(v * (0.45 + 0.5 * t)) for v in base_col)
        g.line(pts, fill=gc, width=max(3, int(2.6 * S)))
    # whisper crest highlight
    peak = [(x, hy - (PH * S) * 0.11 * math.exp(-((x - cx) / (330.0 * S)) ** 2))
            for x in range(0, PW * S, 6)]
    d.line(peak, fill=(150, 205, 235), width=2 * S)
    g.line(peak, fill=(90, 170, 220), width=4 * S)
    img = add_glow(img, glow, 26, 0.75, dim=0.5)
    img = add_glow(img, glow, 7, 0.4, dim=0.2)
    img = faint_stars(img, n=110, ymax=0.42, bright_max=130)
    return img

# ---------- RIGHT: deep dark + one warm ember orb accent ----------
def panel_void_core():
    img, hy = new_canvas(PW * S, PH * S, (2, 3, 8), (6, 5, 13), horizon=0.5)
    img = nebula(img, int(PW * S * 0.72), int(PH * S * 0.26),
                 480 * S // 2, 260 * S // 2, (22, 12, 40), blur=300, amount=0.85)
    d = ImageDraw.Draw(img)
    ccx, ccy = int(PW * S * 0.56), int(PH * S * 0.52)
    # warm ember core, small and dim
    glow = Image.new("RGB", img.size, (0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([ccx - 46, ccy - 46, ccx + 46, ccy + 46], fill=WARM)
    d.ellipse([ccx - 9, ccy - 9, ccx + 9, ccy + 9], fill=(255, 205, 160))
    # hairline rings
    for rad, col, wdt in [(150, (70, 55, 60), 2), (260, (40, 52, 74), 2)]:
        d.ellipse([ccx - rad, ccy - rad, ccx + rad, ccy + rad],
                  outline=col, width=wdt)
        g.ellipse([ccx - rad, ccy - rad, ccx + rad, ccy + rad],
                  outline=tuple(int(v * 1.4) for v in col), width=3)
    # faint cyan counter-accent: tiny distant companion star
    sx, sy = int(PW * S * 0.82), int(PH * S * 0.33)
    d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(140, 200, 230))
    g.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(30, 90, 130))
    img = add_glow(img, glow, 24, 0.9, dim=0.35)
    img = add_glow(img, glow, 7, 0.5, dim=0.2)
    img = faint_stars(img, n=150, bright_max=140)
    return img

# ---------- assembly ----------
def shrink(p):
    return p.resize((PW, PH), Image.LANCZOS)

LX0, CX0, CX1, RX0, RX1 = 0, 1160, 2680, 2360, 3840
SEAM = 340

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

def join_shade(img, pairs, amount=0.10):
    a = np.asarray(img).astype(np.float32)
    xs = np.arange(W, dtype=np.float32)
    prof = np.zeros_like(xs)
    for cx, sg in pairs:
        prof = prof + np.exp(-((xs - cx) / sg) ** 2)
    prof = np.clip(prof * amount, 0, 0.6)[None, :, None]
    a *= (1.0 - prof)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def aberration(img, ab=1):
    a = np.asarray(img).astype(np.float32)
    a[:, :, 0] = np.roll(a[:, :, 0], -ab, axis=1)
    a[:, :, 2] = np.roll(a[:, :, 2],  ab, axis=1)
    a[:, -ab:, 0] = a[:, -ab - 1:-ab, 0]
    a[:, :ab, 2] = a[:, ab:ab + 1, 2]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def scrims(img, top=0.30, bottom=0.38):
    a = np.asarray(img).astype(np.float32)
    h = a.shape[0]
    yy = np.linspace(0, 1, h)[:, None, None]
    m = np.maximum(np.clip((0.30 - yy) / 0.30, 0, 1) * top,
                   np.clip((yy - 0.66) / 0.34, 0, 1) * bottom)
    col = np.array((1, 2, 4), np.float32)[None, None, :] / 255.0
    a = a * (1 - m) + col * 255.0 * m
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

plates = [shrink(panel_void_left()), shrink(panel_void_wave()), shrink(panel_void_core())]
slots = [LX0, (W - PW) // 2, RX1 - PW]
base = crossfade(plates, slots)
base = join_shade(base, [(1570, 190), (2290, 190)], amount=0.10)
base = aberration(base, ab=1)
base = scrims(base)
path = os.path.join(OUT, "lumosea-r8-quiet-void.jpg")
base.save(path, quality=93, subsampling=1)
print("wrote", path, base.size)