"""fx.py: cartoon effects for Animated Facts, drawn in the same style as everything else (ink outlines, 3-tone cel
shading), so they never look like the soft blurry stock effects of AI videos. Built 10 Dec 2026.

All functions draw onto an RGBA frame (1080x1920) on small local canvases (cheap). `a` is the age in seconds since the
event started; each effect fades out by itself. Coordinates are frame pixels; `s` scales the whole effect.

    import fx as FX
    FX.explosion(img, x, y, a, s=1.0, ground=None)   # fireball -> smoke, flash, sparks, debris (falls to `ground` y)
    FX.dust_burst(img, x, y, a, s=1.0, col="dust", life=4.5)  # a collapse / impact: dust billows up, rolls out, settles
    FX.smoke_plume(img, x, y, t, s=1.0, col="dark", age=None)  # continuous smoke column (t = time; age = since it started,
                                                      # so it grows up from the ground instead of popping in)
    FX.debris(img, x, y, a, n=24, s=1.0, ground=None, kind="concrete")   # chunky outlined pieces that spin, fall, bounce
    FX.ground_shock(img, x, y, a, s=1.0)              # shockwave along the ground: flattened ring of dust + speed lines
    FX.fire(img, x, y, t, s=1.0)                      # a cartoon flame that flickers (t = time)
    FX.splash(img, x, y, a, s=1.0)                    # a big water splash (impact on water)
    FX.flood_wave(img, front_x, y, h, t, s=1.0, direction=1)   # a rushing wall of water (flood / dam break / molasses)
    img = FX.impact_frame(img, a, cx, cy)             # 3-4 frames of raw ink-on-paper at THE impact (once per video)
Colours: "dust" (concrete), "dark" (oil/fire smoke), "white" (steam), "sand", "grey"; or pass 3 tones yourself.

Rules (tested 10 Dec 2026 on Hyatt shots and an explosion demo; 90-110 ms per effect on top of the set):
- Use these instead of SV.shockwave rings, blurry grey puffs and confetti-size shards for every impact, collapse,
  explosion, fire and splash. Glass shards from the story file are fine alongside.
- Keep a dust cloud smaller than the thing that fell (s 0.5-0.7 indoors, 0.8-1.2 outdoors) and give it a short `life`
  (2.5-3 s in a 3 s shot) so the wreck is seen again before the cut.
- Draw effects before people in front of them (crowds, characters), after the set and the props behind them.
- Never put an effect in the caption zone's middle (y 1250-1480) for more than a moment.
"""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw
import severity as SV
from severity import W, H, INK, glow, clamp, ease, mix

TONES = {  # (shadow, base, highlight)
    "dust": ((150, 136, 118), (204, 190, 168), (240, 232, 216)),
    "dark": ((40, 38, 42), (78, 74, 78), (124, 118, 120)),
    "white": ((168, 176, 188), (222, 228, 236), (252, 252, 255)),
    "sand": ((168, 132, 86), (214, 182, 128), (244, 222, 178)),
    "grey": ((96, 98, 106), (146, 148, 156), (200, 202, 208)),
}
FIRE = ((196, 40, 20), (250, 118, 30), (255, 214, 90))   # (dark red, orange, yellow)
_INK = INK + (255,)


def _canvas(blobs, pad=24):
    """bounding box of a list of (x, y, r)"""
    x0 = min(b[0] - b[2] for b in blobs) - pad; y0 = min(b[1] - b[2] for b in blobs) - pad
    x1 = max(b[0] + b[2] for b in blobs) + pad; y1 = max(b[1] + b[2] for b in blobs) + pad
    return int(x0), int(y0), int(x1 - x0) + 1, int(y1 - y0) + 1


def _tones(col):
    """A colour name from TONES, or 3 tones (shadow, base, highlight) passed directly, as the docstring promises."""
    return TONES[col] if isinstance(col, str) else col


def toon_cloud(img, blobs, tones, alpha=1.0, outline=5, light=(-0.35, -0.45), emit=False):
    """Draw a cluster of circles (x, y, r) as ONE cel-shaded cartoon cloud: ink outline around the whole shape,
    a shadow tone on the lower-right of every puff, the base tone, and a highlight on the upper-left.
    tones = (shadow, base, highlight) or a list of tones per blob (for fireballs that cool from yellow to smoke)."""
    blobs = [b for b in blobs if b[2] > 1.5]
    if not blobs or alpha <= 0.01: return
    x0, y0, w, h = _canvas(blobs, outline + 4)
    if w > 3000 or h > 3000: return
    per = isinstance(tones, list)
    mask = np.zeros((h, w), np.uint8)
    for (x, y, r) in blobs: cv2.circle(mask, (int(x - x0), int(y - y0)), int(r), 255, -1, cv2.LINE_AA)
    col = np.zeros((h, w, 3), np.uint8)
    lx, ly = light
    for i, (x, y, r) in enumerate(blobs):        # each billow: shadow underneath, body lit from the top-left; back to front
        sh, base, hi = tones[i] if per else tones
        cx, cy = int(x - x0), int(y - y0)
        cv2.circle(col, (cx, cy), int(r), sh[::-1], -1, cv2.LINE_AA)
        cv2.circle(col, (int(cx + lx * r * 0.26), int(cy + ly * r * 0.26)), int(r * 0.80), base[::-1], -1, cv2.LINE_AA)
    # one light rim along the top-left edge of the WHOLE cloud (lit as one shape, not a pile of balls)
    rm = float(np.median([b[2] for b in blobs]))
    dsh = max(3, int(rm * 0.16))
    sm = np.zeros_like(mask)
    oy, ox = int(round(-ly * dsh)), int(round(-lx * dsh))          # copy of the cloud moved towards the light's opposite
    ys, xs = slice(max(0, oy), h + min(0, oy)), slice(max(0, ox), w + min(0, ox))
    yd, xd = slice(max(0, -oy), h + min(0, -oy)), slice(max(0, -ox), w + min(0, -ox))
    sm[ys, xs] = mask[yd, xd]
    rim = cv2.subtract(mask, sm)
    rim = cv2.GaussianBlur(rim, (0, 0), 1.0).astype(np.float32)[..., None] / 255
    col = (col * (1 - rim * 0.55) + 255 * rim * 0.55).astype(np.uint8)
    k = 2 * outline + 1
    ring = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = INK[::-1]; out[..., 3] = ring
    m = mask[..., None].astype(np.float32) / 255
    out[..., :3] = (col * m + out[..., :3] * (1 - m)).astype(np.uint8)
    if alpha < 1: out[..., 3] = (out[..., 3] * alpha).astype(np.uint8)
    lay = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGRA2RGBA), "RGBA")
    sx, sy = max(0, -x0), max(0, -y0)
    if sx >= w or sy >= h or x0 >= W or y0 >= H: return       # wholly off-frame (right/below) too
    img.alpha_composite(lay.crop((sx, sy, min(w, W - x0), min(h, H - y0))), (max(0, x0), max(0, y0)))
    SV.emit_alpha(out[..., 3], x0, y0, on=emit)        # fireballs mark the glow mask; smoke and dust in front clear it


def _puffs(seed, n, spread, rmin, rmax):
    r = random.Random(seed)
    return [(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(rmin, rmax), r.uniform(0.6, 1.2), r.uniform(0, 6.28)) for _ in range(n)]


def debris(img, x, y, a, n=24, s=1.0, ground=None, kind="concrete", seed=4, power=1.0):
    """Chunky outlined pieces flung out from (x, y): they spin, fall under gravity, bounce once on `ground` and settle."""
    if a < 0: return
    r = random.Random(seed); d = ImageDraw.Draw(img)
    cols = {"concrete": ((196, 186, 168), (130, 122, 112)), "steel": ((150, 160, 176), (88, 96, 110)),
            "wood": ((176, 124, 76), (112, 72, 40)), "glass": ((206, 234, 244), (130, 170, 190)), "rock": ((150, 140, 128), (92, 86, 80))}[kind]
    gy = ground if ground is not None else y + 600 * s
    for i in range(n):
        ang = r.uniform(-math.pi * 0.95, -math.pi * 0.05); sp = r.uniform(250, 900) * s * power
        vx, vy = math.cos(ang) * sp, math.sin(ang) * sp; g = 1900 * s
        px, py = x + vx * a, y + vy * a + 0.5 * g * a * a
        size = r.uniform(12, 36) * s; spin = r.uniform(-9, 9)
        if py > gy:                                                   # bounce once, then settle
            tb = (-vy + math.sqrt(max(0.0, vy * vy + 2 * g * (gy - y)))) / g
            ab = a - tb
            px = x + vx * tb + vx * 0.35 * min(ab, 0.5); py = gy - max(0.0, (-vy * 0.25) * ab - 0.5 * g * ab * ab) if ab < 0.4 else gy
            spin *= 0.2
        q = spin * min(a, 1.5) + i
        k = r.randint(4, 6)
        pts = [(px + size * r.uniform(0.6, 1.1) * math.cos(q + j * 6.283 / k), py + size * r.uniform(0.6, 1.1) * math.sin(q + j * 6.283 / k)) for j in range(k)]
        if py >= gy - 1: d.ellipse([px - size * 1.1, gy - size * 0.18 + 2, px + size * 1.1, gy + size * 0.22 + 2], fill=(0, 0, 0, 0) if False else mix(cols[1], (0, 0, 0), 0.6))
        d.polygon(pts, fill=cols[0], outline=INK, width=max(2, int(3 * s)))
        d.polygon([pts[0], pts[1], (px, py)], fill=mix(cols[0], (255, 255, 255), 0.35))
        d.polygon([pts[-1], pts[-2], (px, py)], fill=cols[1])


def sparks(img, x, y, a, n=26, s=1.0, seed=7, col=(255, 220, 120)):
    if a < 0 or a > 0.9: return
    r = random.Random(seed); d = ImageDraw.Draw(img); fade = 1 - a / 0.9
    for i in range(n):
        ang = r.uniform(0, 6.283); sp = r.uniform(500, 1400) * s
        px, py = x + math.cos(ang) * sp * a, y + math.sin(ang) * sp * a + 900 * s * a * a
        L = (30 + 60 * fade) * s
        d.line([(px, py), (px - math.cos(ang) * L, py - math.sin(ang) * L + 20 * a)], fill=mix((255, 255, 255), col, a), width=max(2, int(5 * s * fade + 1)))
        SV.emit_circle(px - math.cos(ang) * L / 2, py - math.sin(ang) * L / 2, L * 0.6)


def _starburst(img, x, y, R, n=14, seed=1, col=(255, 250, 220)):
    r = random.Random(seed); pts = []
    for k in range(2 * n):
        rr = R * (1.0 if k % 2 == 0 else r.uniform(0.35, 0.55)); a_ = k * math.pi / n + r.uniform(-0.08, 0.08)
        pts.append((x + rr * math.cos(a_), y + rr * math.sin(a_)))
    d = ImageDraw.Draw(img); d.polygon(pts, fill=col, outline=(255, 190, 90)); SV.emit_circle(x, y, R)


def explosion(img, x, y, a, s=1.0, ground=None, seed=3, smoke="dark"):
    """A cartoon explosion: white starburst flash, a cel-shaded fireball that boils outward and cools from yellow through
    orange and red into dark smoke that rises, sparks, and outlined debris. About 2.5 s long (smoke lingers to 4 s)."""
    if a < 0 or a > 4.0: return
    if a < 0.5: glow(img, x, y, 900 * s * (1 - a / 0.5) + 200 * s, (255, 200, 120), 0.9 * (1 - a / 0.5))
    if a < 0.09: _starburst(img, x, y, 360 * s * (0.6 + a / 0.09 * 0.6), seed=seed)
    P = _puffs(seed, 26, 1, 0.55, 1.0)
    k = 1 - math.exp(-a * 7)
    rise = 200 * s * max(0.0, a - 0.35) ** 1.25
    blobs, tones = [], []
    for i, (u, v, rr, sp, ph) in enumerate(P):
        dist = 230 * s * k * sp
        bx = x + u * dist + 10 * s * math.sin(a * 3 + ph)
        by = y + v * dist * 0.8 - rise * (0.6 + 0.4 * (-v))
        rad = 120 * s * rr * (0.35 + 0.9 * k) * (1 + 0.12 * max(0.0, a - 0.8))
        heat = clamp(1 - a / (0.9 + 0.5 * (1 - abs(u))) )   # centre puffs stay hot longer
        if heat > 0.66: tn = (FIRE[1], FIRE[2], (255, 250, 220))
        elif heat > 0.33: tn = (FIRE[0], FIRE[1], FIRE[2])
        elif heat > 0.12: tn = (TONES[smoke][0], mix(TONES[smoke][1], FIRE[0], 0.5), FIRE[1])     # smoke still glowing red
        else: tn = TONES[smoke]
        blobs.append((bx, by, rad)); tones.append(tn)
    order = sorted(range(len(blobs)), key=lambda i: -blobs[i][2])     # big smoke behind, small hot puffs in front
    fade = clamp((4.0 - a) / 1.2)                                     # the smoke breaks up: puffs shrink away one by one
    if fade <= 0: return
    keep = []
    for j, i in enumerate(order):
        bx, by, rad = blobs[i]
        k = clamp(fade * 1.6 - (j % 5) * 0.15)
        if k > 0.08: keep.append(((bx, by - 40 * s * (1 - fade), rad * (0.45 + 0.55 * k)), tones[i]))
    if keep: toon_cloud(img, [b for b, _ in keep], [tn for _, tn in keep], alpha=1.0, outline=max(3, int(6 * s)), emit=True)
    sparks(img, x, y, a, n=30, s=s, seed=seed + 1)
    debris(img, x, y, a, n=22, s=s, ground=ground, kind="concrete", seed=seed + 2)
    if ground is not None and a < 1.4:
        glow(img, x, ground, 500 * s, (255, 150, 60), 0.5 * (1 - a / 1.4))


def dust_burst(img, x, y, a, s=1.0, col="dust", seed=5, width=1.0, life=4.5):
    """A collapse / heavy impact on a floor at y: a tall cel-shaded dust cloud billows up in the middle and rolls out
    along the floor, lower and smaller towards the edges, then thins out and settles over `life` seconds (default 4.5).
    Keep it smaller than the thing that collapsed (s about 0.5-0.7 indoors) and use a shorter life so the wreck shows again."""
    a = a * 4.5 / life
    if a < 0 or a > 5: return
    r = random.Random(seed)
    k = 1 - math.exp(-a * 3.0)
    thin = clamp((a - 2.2) / 2.6)                                    # 0 while billowing, 1 when gone
    blobs = []
    for i in range(44):
        u = r.uniform(-1, 1); u = math.copysign(abs(u) ** 0.8, u)    # more puffs near the middle
        edge = abs(u)
        dist = (40 + 700 * edge * width) * s * k * r.uniform(0.8, 1.1)
        hgt = (380 * (1 - edge) ** 1.6 + 60) * s * k * r.uniform(0.3, 1.0)
        bx = x + math.copysign(dist, u) + 10 * s * math.sin(a * 1.3 + i)
        by = y - hgt - 20 * s * a * (1 - edge)
        rad = (70 + 150 * (1 - edge) ** 1.2) * s * (0.35 + 0.75 * k) * r.uniform(0.75, 1.15) * (1 - 0.65 * thin)
        blobs.append((bx, by, rad))
    blobs.sort(key=lambda b: b[1])                                     # higher puffs behind, the rolling front in front
    toon_cloud(img, blobs, _tones(col), alpha=clamp((5 - a) / 0.4), outline=max(3, int(5 * s)))


def smoke_plume(img, x, y, t, s=1.0, col="dark", seed=9, wind=0.35, height=1100, age=None):
    """A continuous, billowing column of smoke rising from (x, y): irregular puffs are born at the base, grow, tumble,
    drift with the wind and thin out at the top. Works for any t. Pass age (seconds since the fire started) so the
    column grows up from the ground instead of popping in at full height."""
    blobs = []; n = 26; life = 3.6
    for i in range(n):
        r = random.Random(seed * 100 + i)
        ph = (t / life + i / n + r.uniform(-0.015, 0.015)) % 1.0       # 0 at the base, 1 at the top
        side = r.uniform(-1, 1)
        bx = x + wind * height * ph ** 1.5 * s + side * (20 + 160 * ph) * s + 22 * s * math.sin(t * 1.1 + i * 1.7) * ph
        by = y - height * ph * s + r.uniform(-30, 30) * s
        rad = (36 + 190 * ph ** 0.75) * s * r.uniform(0.7, 1.25) * (1 - 0.5 * clamp((ph - 0.8) / 0.2))
        if age is not None and ph * life > age: continue              # this puff has not risen that far yet
        blobs.append((bx, by, rad, ph))
    if not blobs: return
    blobs.sort(key=lambda b: -b[3])                                   # oldest (top) drawn first, new puffs in front
    toon_cloud(img, [(b[0], b[1], b[2]) for b in blobs if b[3] < 0.97], _tones(col), alpha=1.0, outline=max(3, int(5 * s)))


def _flame_poly(bx, by, wdt, hgt, lean, wig, n=14):
    """A curved flame tongue: wide round base, S-curved sides, a sharp flicking tip."""
    left, right = [], []
    for k in range(n + 1):
        u = k / n                                                     # 0 at the base, 1 at the tip
        half = wdt * (1 - u) ** 0.85 * (0.55 + 0.45 * math.sin(math.pi * min(1, u * 1.6 + 0.2)))
        cx = bx + lean * u ** 1.6 + wig * math.sin(u * 5.5) * u
        cy = by - hgt * u
        left.append((cx - half, cy)); right.append((cx + half, cy))
    base = [(bx + wdt * math.cos(a_), by + wdt * 0.35 * math.sin(a_)) for a_ in np.linspace(0, math.pi, 7)]
    return np.array(left + right[::-1] + base, np.int32)


def fire(img, x, y, t, s=1.0, seed=2, n=6, w=170, embers=True):
    """A cartoon fire burning on a surface at (x, y): curved flame tongues in three nested colours (red outside,
    orange, yellow core) inside ONE ink outline, flickering on twos (12 drawings a second, like hand animation),
    with a warm glow and embers drifting up. w = half width at s=1."""
    tt = math.floor(t * 12) / 12                                      # hand-drawn timing
    r = random.Random(seed)
    tongues = []
    for i in range(n):
        u = (i + 0.5) / n - 0.5
        ph = r.uniform(0, 6.3); sp = r.uniform(7, 11)
        hgt = (230 - 150 * abs(u) * 1.6 + 60 * r.random()) * s * (0.8 + 0.25 * math.sin(tt * sp + ph))
        tongues.append((x + u * 2 * w * s * 0.85, y, (w * s / n) * 2.1, hgt, 30 * s * math.sin(tt * 5 + ph), 14 * s * math.sin(tt * 9 + ph)))
    x0, y0 = int(x - w * s * 1.6), int(y - 330 * s); x1, y1 = int(x + w * s * 1.6), int(y + 40 * s)
    cw, ch = x1 - x0, y1 - y0
    if cw < 4 or ch < 4: return
    glow(img, x, y - 90 * s, 300 * s, (255, 140, 50), 0.5 + 0.12 * math.sin(tt * 13))
    col = np.zeros((ch, cw, 3), np.uint8); mask = np.zeros((ch, cw), np.uint8)
    for li, (cc, k) in enumerate(((FIRE[0], 1.0), (FIRE[1], 0.72), (FIRE[2], 0.42), ((255, 246, 210), 0.2))):
        for (bx, by, wd, hg, ln, wg) in tongues:
            if li == 3 and abs(bx - x) > w * s * 0.5: continue
            p = _flame_poly(bx - x0, by - y0, wd * (0.6 + 0.4 * k) * (1.0 if li == 0 else 0.85), hg * k + (12 * s if li else 0), ln * k, wg * k)
            cv2.fillPoly(col, [p], cc[::-1], cv2.LINE_AA)
            if li == 0: cv2.fillPoly(mask, [p], 255, cv2.LINE_AA)
    ow = max(3, int(5 * s)); ring = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1)))
    out = np.zeros((ch, cw, 4), np.uint8); out[..., :3] = INK[::-1]; out[..., 3] = ring
    m = mask[..., None].astype(np.float32) / 255
    out[..., :3] = (col * m + out[..., :3] * (1 - m)).astype(np.uint8)
    out = cv2.cvtColor(out, cv2.COLOR_BGRA2RGBA)
    _paste_rgba(img, out, x0, y0)
    SV.emit_alpha(out[..., 3], x0, y0)
    if embers:
        d = ImageDraw.Draw(img)
        for i in range(14):
            rr = random.Random(seed * 50 + i); life = rr.uniform(1.2, 2.2)
            ph = ((t + rr.uniform(0, life)) % life) / life
            ex = x + rr.uniform(-w, w) * s * 0.7 + 40 * s * math.sin(t * 2 + i) * ph
            ey = y - 120 * s - 520 * s * ph
            er = (5 - 3 * ph) * s
            if er > 0.8: d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=mix((255, 230, 120), (255, 90, 30), ph))


def _paste_rgba(img, arr, x0, y0):
    """Paste an RGBA numpy array onto the PIL frame at (x0, y0), clipped to the frame."""
    h, w = arr.shape[:2]
    sx, sy = max(0, -x0), max(0, -y0); ex, ey = min(w, W - x0), min(h, H - y0)
    if ex <= sx or ey <= sy: return
    img.alpha_composite(Image.fromarray(np.ascontiguousarray(arr[sy:ey, sx:ex]), "RGBA"), (x0 + sx, y0 + sy))


def ground_shock(img, x, y, a, s=1.0, seed=6):
    """A shockwave travelling along the ground: a flattened ring of dust puffs racing outward, plus speed lines."""
    if a < 0 or a > 1.4: return
    k = ease(min(1.0, a / 1.0)); R = (140 + 760 * k) * s
    r = random.Random(seed); blobs = []
    rad = (30 + 46 * k) * s
    n = int(min(140, max(24, 2 * math.pi * R / (rad * 0.9))))          # enough puffs that they always overlap
    for i in range(n):
        ang = i / n * 6.283
        if math.sin(ang) < -0.25: continue                 # the far side of the ring is hidden behind the ground line
        bx, by = x + R * math.cos(ang), y + R * 0.18 * math.sin(ang)
        blobs.append((bx, by - 16 * s, rad * r.uniform(0.8, 1.2)))
    blobs.sort(key=lambda b: b[1])
    toon_cloud(img, blobs, TONES["dust"], alpha=clamp((1.4 - a) / 0.6), outline=max(2, int(4 * s)))
    if a < 0.45:
        d = ImageDraw.Draw(img)
        for i in range(18):
            ang = r.uniform(-math.pi, 0); L0 = 120 * s + R * 0.6; L1 = L0 + 160 * s
            d.line([(x + L0 * math.cos(ang), y + L0 * math.sin(ang) * 0.55), (x + L1 * math.cos(ang), y + L1 * math.sin(ang) * 0.55)],
                   fill=(255, 250, 236), width=max(2, int(6 * s * (1 - a / 0.45))))


def splash(img, x, y, a, s=1.0, seed=8):
    """A big water splash at the water line y: a crown of water, flying drops, and white foam."""
    if a < 0 or a > 2.2: return
    r = random.Random(seed); d = ImageDraw.Draw(img)
    hgt = 520 * s * math.sin(min(math.pi, a / 1.3 * math.pi)) if a < 1.3 else 0
    w = 180 * s + 260 * s * ease(min(1, a / 0.8))
    if hgt > 4:
        for k, col in enumerate(((60, 130, 190), (150, 205, 240), (236, 248, 255))):
            sh = 1 - k * 0.25
            pts = [(x - w * sh, y)]
            for j in range(9):
                u = j / 8; px = x - w * sh + 2 * w * sh * u
                py = y - hgt * sh * (0.55 + 0.45 * math.sin(u * math.pi)) * (0.75 + 0.25 * math.sin(j * 2.3 + a * 6))
                pts.append((px, py))
            pts.append((x + w * sh, y))
            d.polygon(pts, fill=col, outline=INK if k == 0 else None)
    for i in range(36):
        ang = r.uniform(-math.pi * 0.92, -math.pi * 0.08); sp = r.uniform(400, 1100) * s
        px, py = x + math.cos(ang) * sp * a, y + math.sin(ang) * sp * a + 1500 * s * a * a
        if py > y: continue
        rr = r.uniform(5, 14) * s
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(226, 244, 255), outline=(40, 90, 140), width=2)
    foam = [(x + u * (w + 200 * s * a), y + r.uniform(-12, 6) * s, (26 + 30 * r.random()) * s) for u in np.linspace(-1, 1, 14)]
    toon_cloud(img, foam, TONES["white"], alpha=clamp((2.2 - a) / 0.8), outline=max(2, int(4 * s)))


# ---------------- water ----------------
WATER = ((34, 84, 140), (58, 132, 196), (150, 210, 244))          # deep, body, light
FOAM = ((176, 196, 214), (226, 238, 248), (255, 255, 255))


def flood_wave(img, front_x, y, h, t, s=1.0, direction=1, col=WATER, foam=FOAM, seed=3, length=1500):
    """A wall of water (flood, dam break, tsunami; molasses or beer with col=) rushing along the ground at y, its
    leading edge at front_x, moving in `direction` (1 = to the right). Move front_x over time yourself.
    Cel-shaded body in hard bands (light top, deep bottom) with flow streaks, a churning surface that rises to a
    curling crest pitching forward, a thick foam line, and spray flying off the front. h = height in px. ~50 ms."""
    dr = direction; L = length * s
    xa = np.arange(-int(L), -int(h * 0.1) + 1, 4, dtype=np.float32)   # the back slope, front = 0
    u = np.clip(1 + xa / L, 0, 1)                                     # 0 at the back, 1 at the crest
    surf = h * (0.1 + 0.9 * u ** 2.4) + 18 * s * np.sin(xa / (70 * s) - t * 7) * u * (1 - u) * 4 + 8 * s * np.sin(xa / (23 * s) + t * 11) * u
    X = front_x + dr * xa; Y = y - surf
    wob = 0.03 * h * math.sin(t * 8)
    # crest -> overhanging lip -> curl tip -> concave front face -> toe on the ground (local (forward, up) in units of h)
    prof = [(-0.04, 1.0), (0.08, 1.02), (0.2, 0.97), (0.3, 0.86), (0.34, 0.74), (0.3, 0.66), (0.22, 0.68),
            (0.15, 0.6), (0.1, 0.45), (0.1, 0.28), (0.16, 0.12), (0.26, 0.0)]
    front = [(front_x + dr * (fx_ * h + (wob if fy_ > 0.6 else 0)), y - fy_ * h) for fx_, fy_ in prof]
    lip = front[:7]
    allx = np.concatenate([X, [p[0] for p in front]]); ally = np.concatenate([Y, [p[1] for p in front]])
    x0 = int(max(-80, allx.min())) - 60; x1 = int(min(W + 80, allx.max())) + 60
    y0 = int(ally.min() - 120); y1 = int(y + 20)
    cw, ch = x1 - x0, y1 - y0
    if cw < 8 or ch < 8: return
    body = np.array([(px - x0, py - y0) for px, py in zip(X, Y)] + [(px - x0, py - y0) for px, py in front] + [(X[0] - x0, y + 10 - y0)], np.int32)
    mask = np.zeros((ch, cw), np.uint8)
    cv2.fillPoly(mask, [body], 255, cv2.LINE_AA)
    # cel bands: distance below the surface decides the tone
    topline = np.full(cw, 1e6, np.float32)
    xi = (X - x0).astype(np.int32); ok = (xi >= 0) & (xi < cw)
    np.minimum.at(topline, xi[ok], (Y - y0)[ok])
    have = topline < 1e5
    if have.sum() > 2:
        idx = np.arange(cw); topline = np.interp(idx, idx[have], topline[have])
    rows = np.arange(ch, dtype=np.float32)[:, None]
    ground = y - y0
    hloc = np.maximum(ground - topline, 1)[None, :]                    # local water height per column
    frac = (ground - rows) / hloc                                      # 1 at the surface, 0 at the ground
    colr = np.empty((ch, cw, 3), np.uint8); colr[:] = col[1][::-1]
    colr[frac < 0.38] = col[0][::-1]                                   # deep band at the bottom
    colr[frac > 0.84] = mix(col[1], col[2], 0.55)[::-1]                # light band under the surface
    colr[frac > 1.0] = mix(col[1], col[2], 0.3)[::-1]                  # the lip (above the surface line)
    r = random.Random(seed)
    for i in range(16):                                               # flow streaks racing forward
        uu = r.uniform(0.05, 0.95); dd = r.uniform(0.08, 0.6)
        px = front_x + dr * (-(1 - uu) * L + ((t * 380 * s + i * 131) % (L * 0.25)))
        k_ = int(np.clip(px - x0, 0, cw - 1)); py = topline[k_] + h * dd * (0.4 + 0.6 * uu)
        ln = r.uniform(60, 200) * s
        cv2.line(colr, (int(px - x0), int(py)), (int(px - x0 - dr * ln), int(py)), (col[2] if dd < 0.3 else col[1])[::-1], max(3, int(7 * s * (1 - dd))), cv2.LINE_AA)
    colr[mask == 0] = 0
    ow = max(3, int(6 * s)); ring = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1)))
    out = np.zeros((ch, cw, 4), np.uint8); out[..., :3] = INK[::-1]; out[..., 3] = ring
    m = mask[..., None].astype(np.float32) / 255
    out[..., :3] = (colr * m + out[..., :3] * (1 - m)).astype(np.uint8)
    _paste_rgba(img, cv2.cvtColor(out, cv2.COLOR_BGRA2RGBA), x0, y0)
    # foam: scallops along the upper slope (with gaps), a boil on the crest and lip, a skirt at the toe
    fb = []
    for j in range(0, len(X), 5):
        if u[j] < 0.55 or r.random() < 0.25: continue
        fb.append((X[j], Y[j] + 6 * s, (10 + 34 * (u[j] - 0.55) / 0.45) * s * r.uniform(0.7, 1.3)))
    for k, (px, py) in enumerate(lip[:5]):
        fb.append((px, py + h * 0.02, h * (0.09 - 0.012 * k) * r.uniform(0.85, 1.15)))
    tx, ty = front[-1]
    for k in range(6):
        fb.append((tx + dr * r.uniform(-0.12, 0.12) * h, y - r.uniform(0, 0.08) * h, h * r.uniform(0.05, 0.09)))
    toon_cloud(img, fb, foam, alpha=1.0, outline=max(2, int(4 * s)))
    d = ImageDraw.Draw(img)
    for i in range(26):
        rr = random.Random(seed * 31 + i); life = rr.uniform(0.45, 0.9); ph = ((t + rr.uniform(0, life)) % life) / life
        sx, sy = lip[rr.randint(1, 5)]
        px = sx + dr * (rr.uniform(40, 260) * s * ph); py = sy - rr.uniform(60, 260) * s * ph + 700 * s * ph * ph
        rd = rr.uniform(5, 13) * s * (1 - 0.5 * ph)
        if py < y: d.ellipse([px - rd, py - rd, px + rd, py + rd], fill=foam[2], outline=mix(col[0], INK, 0.3), width=2)


# ---------------- impact frame (signature motif) ----------------
def impact_frame(img, a, cx=540, cy=900, seed=4, dur=0.12, hot_r=520):
    """The hand-drawn 'impact frame': for 3-4 frames at the moment of impact the whole picture turns into raw ink on
    paper (black shapes on cream, the hottest parts red) with speed lines bursting from (cx, cy). A classic 2D
    animation trick for a hit; it looks drawn, not filmed. Use ONCE per video, at the main impact, just before the
    blackout (a in [0, dur)). With FX.explosion, pass the explosion's age minus 0.1 so the fireball is already big. hot_r: radius around (cx, cy) where fire colours stay red. Full-frame but only for a few frames (~40 ms). Returns the new image."""
    if a < 0 or a >= dur: return img
    rgb = np.asarray(img.convert("RGB"))
    lum = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    k = int(a / dur * 3)                                               # 3 drawings
    paper = np.array((236, 228, 210), np.uint8); ink = np.array(INK, np.uint8); red = np.array((214, 40, 32), np.uint8)
    small = cv2.resize(lum, (W // 2, H // 2))
    thr = float(np.percentile(small, (18, 12, 24)[k]))                 # only the darkest shapes become solid ink
    edges = cv2.dilate(cv2.Canny(cv2.GaussianBlur(small, (5, 5), 0), 40, 110), np.ones((2, 2), np.uint8))
    edges = cv2.resize(edges, (W, H), interpolation=cv2.INTER_NEAREST) > 0
    solid = lum < thr
    out = np.empty_like(rgb); out[:] = paper
    yy, xx = np.ogrid[0:H, 0:W]
    near = (xx - cx) ** 2 + (yy - cy) ** 2 < hot_r ** 2                  # only the fire at the impact turns red
    hot = (rgb[..., 0] > 200) & (rgb[..., 2] < 80) & (rgb[..., 1] < 210) & near
    out[hot] = red
    out[solid | edges] = ink
    if k == 1:                                                         # one inverted drawing in the middle
        inv = np.empty_like(rgb); inv[:] = ink; inv[solid | edges] = paper; inv[hot] = red; out = inv
    r = random.Random(seed + k)
    for i in range(70):
        ang = r.uniform(0, 2 * math.pi); r0 = r.uniform(260, 520); L = r.uniform(400, 1400)
        p0 = (int(cx + r0 * math.cos(ang)), int(cy + r0 * math.sin(ang)))
        p1 = (int(cx + (r0 + L) * math.cos(ang)), int(cy + (r0 + L) * math.sin(ang)))
        cv2.line(out, p0, p1, (ink if k != 1 else paper).tolist(), r.choice((3, 5, 8, 12)), cv2.LINE_AA)
    return Image.fromarray(out).convert("RGBA")
