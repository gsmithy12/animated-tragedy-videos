"""atmos.py: living atmosphere for every shot (24 Dec 2026, "improve the animation").

Most of our shots were nearly still between the big moments: the set, the people and the props held their poses
for seconds. Hand-drawn films feel alive because the AIR moves. This adds weather and particles in three depth
layers (far = small, slow, faint; near = big, fast, soft), drawn in the channel's flat cartoon style:

    rain    slanted streaks, heavier near the camera, little splash ticks on the ground line
    snow    drifting, swaying flakes; near flakes are big soft blurs (depth)
    embers  glowing sparks rising and flickering (they keep their colour in the ink look)
    ash     grey flakes tumbling down slowly (after fires and explosions)
    motes   dust floating in the light, twinkling (interiors, sunlit or lamp-lit scenes)
    mist    two bands of soft fog scrolling at different speeds (night, sea, valleys, gas)
    storm   rain + wind + a lightning flash now and then
    firelight  warm light from the flames below that flickers over the whole scene (fires, burning ships)

USE (story.py; vidkit applies it to the shot before the look and the camera, so it shakes and parallaxes with
everything else):
    ATMOS = "rain"                                    # every story shot (never the map or the photo)
    ATMOS = {0: "storm", 2: ["snow", "mist"], "s_fire": ("embers", {"strength": 1.4})}   # per shot (index or name)
  options: strength (0.3-2, default 1), wind (-1..1, rain/snow/ash lean), ground (y of the ground line for rain
  splashes, default 1250), y0/y1 (mist band centres), tint (RGB for mist/motes).
Directly: img = AT.apply(img, "rain", t, strength=1.0). About 8-20 ms per frame.
"""
import math
import numpy as np
import cv2
from PIL import Image

W, H = 1080, 1920
_P, _TEX = {}, {}


def _parts(n, seed):
    k = (n, seed)
    if k not in _P:
        r = np.random.default_rng(seed)
        _P[k] = dict(x=r.uniform(0, 1, n), y=r.uniform(0, 1, n), z=np.sort(r.uniform(0, 1, n) ** 1.7),
                     ph=r.uniform(0, 6.283, n), s=r.uniform(0.8, 1.25, n))
    return _P[k]


def _blend(arr, col, m):
    """arr: HxWx3 uint8 (in place); col: colour or HxWx3; m: HxW uint8 alpha."""
    ys, xs = np.nonzero(m)                                           # only the touched pixels (particles are sparse)
    if len(ys) == 0: return
    a = m[ys, xs].astype(np.uint16)[:, None]
    c = np.array(col, np.uint16) if not hasattr(col, "shape") else col[ys, xs].astype(np.uint16)
    arr[ys, xs] = ((arr[ys, xs].astype(np.uint16) * (255 - a) + c * a) // 255).astype(np.uint8)


def _wrap(v, span, off=0.0):
    return (v % span) - off


def rain(arr, t, strength=1.0, wind=0.0, ground=1250, seed=1, **_):
    n = int(240 * strength)
    P = _parts(n, seed)
    z = P["z"]; vy = (1500 + 1700 * z) * P["s"]; vx = 90 + wind * 600
    span_y, span_x = H + 300, W + 400
    y = _wrap(P["y"] * span_y + vy * t, span_y, 150)
    x = _wrap(P["x"] * span_x + vx * t + y * (vx / vy), span_x, 200)
    L = (22 + 80 * z)
    nrm = np.hypot(vx / vy, 1.0); dx, dy = (vx / vy) / nrm, 1.0 / nrm
    far = np.zeros((H, W), np.uint8); near = np.zeros((H, W), np.uint8)
    for i in range(n):
        x1, y1 = x[i], y[i]; x0_, y0_ = x1 - dx[i] * L[i], y1 - dy[i] * L[i]
        m = near if z[i] > 0.62 else far
        cv2.line(m, (int(x0_), int(y0_)), (int(x1), int(y1)), int(110 + 140 * z[i]), 1 + int(z[i] > 0.62) + int(z[i] > 0.9), cv2.LINE_AA)
    _blend(arr, (196, 208, 226), (far.astype(np.uint16) * 6 // 10).astype(np.uint8))
    _blend(arr, (226, 234, 246), (near.astype(np.uint16) * 7 // 10).astype(np.uint8))
    if ground and 0 < ground < H:                                   # splash ticks on the ground line
        sp = np.zeros((H, W), np.uint8); r = np.random.default_rng(seed + 7)
        xs = r.uniform(0, W, int(26 * strength)); ph = r.uniform(0, 1, len(xs)); dpt = r.uniform(0, 1, len(xs))
        for xx, p, d in zip(xs, ph, dpt):
            a = (t * 3.2 + p) % 1.0
            if a > 0.45: continue
            gy = int(ground + d * 220); w_ = int((6 + 14 * d) * (0.4 + a * 1.4))
            cv2.ellipse(sp, (int(xx), gy), (w_, max(1, w_ // 4)), 0, 180, 360, int(220 * (1 - a / 0.45)), 2, cv2.LINE_AA)
        _blend(arr, (220, 230, 244), sp)


def snow(arr, t, strength=1.0, wind=0.0, seed=2, **_):
    n = int(200 * strength)
    P = _parts(n, seed)
    z = P["z"]; vy = (50 + 190 * z) * P["s"]
    span_y, span_x = H + 120, W + 200
    y = _wrap(P["y"] * span_y + vy * t, span_y, 60)
    x = _wrap(P["x"] * span_x + wind * 160 * t + np.sin(t * (0.8 + P["s"]) + P["ph"]) * (12 + 34 * z), span_x, 100)
    r = 1.6 + 7.5 * z
    far = np.zeros((H, W), np.uint8); near = np.zeros((H, W), np.uint8)
    for i in range(n):
        m = near if z[i] > 0.78 else far
        cv2.circle(m, (int(x[i]), int(y[i])), max(1, int(r[i])), int(150 + 100 * z[i]), -1, cv2.LINE_AA)
    near = cv2.GaussianBlur(near, (0, 0), 3.2)                        # big near flakes go soft (depth of field)
    _blend(arr, (240, 244, 252), far)
    _blend(arr, (246, 248, 255), np.clip(near.astype(np.uint16) * 13 // 10, 0, 255).astype(np.uint8))


def ash(arr, t, strength=1.0, wind=0.0, seed=3, **_):
    n = int(120 * strength)
    P = _parts(n, seed)
    z = P["z"]; vy = (28 + 90 * z) * P["s"]
    span_y, span_x = H + 120, W + 200
    y = _wrap(P["y"] * span_y + vy * t, span_y, 60)
    x = _wrap(P["x"] * span_x + wind * 120 * t + np.sin(t * 1.1 + P["ph"]) * (18 + 30 * z), span_x, 100)
    m = np.zeros((H, W), np.uint8)
    for i in range(n):
        ang = (t * (90 + 160 * P["s"][i]) + P["ph"][i] * 57) % 180
        a_ = 3 + 11 * z[i]; b_ = max(1, a_ * abs(math.cos(math.radians(ang * 2))) * 0.5)
        cv2.ellipse(m, (int(x[i]), int(y[i])), (int(a_), int(b_)), ang, 0, 360, int(170 + 85 * z[i]), -1, cv2.LINE_AA)
    _blend(arr, (70, 66, 64), m)


def embers(arr, t, strength=1.0, seed=4, **_):
    import severity as SV
    n = int(90 * strength)
    P = _parts(n, seed)
    z = P["z"]; vy = (90 + 260 * z) * P["s"]
    span = H * 0.85
    yy = H * 1.03 - ((P["y"] * span + vy * t) % span)
    xx = P["x"] * W + np.sin(t * (1.6 + P["s"]) + P["ph"]) * (14 + 40 * z) + np.sin(t * 5.3 + P["ph"] * 3) * 4
    fl = 0.55 + 0.45 * np.sin(t * (11 + 6 * P["s"]) + P["ph"])
    fade = np.clip((yy - H * 0.18) / (H * 0.25), 0, 1)
    glow = np.zeros((H, W), np.uint8); core = np.zeros((H, W), np.uint8); hot = np.zeros((H, W), np.uint8)
    for i in range(n):
        a = fl[i] * fade[i]
        if a < 0.05: continue
        r = 2.5 + 7.0 * z[i]; c = (int(xx[i]), int(yy[i]))
        cv2.circle(glow, c, int(r * 3.4), int(120 * a), -1, cv2.LINE_AA)
        cv2.circle(core, c, max(1, int(r)), int(255 * a), -1, cv2.LINE_AA)
        cv2.circle(hot, c, max(1, int(r * 0.45)), int(255 * a), -1, cv2.LINE_AA)
        if a > 0.3: SV.emit_circle(c[0], c[1], r * 2.2)
    _blend(arr, (255, 120, 30), cv2.GaussianBlur(glow, (0, 0), 4))
    _blend(arr, (255, 156, 44), core)
    _blend(arr, (255, 236, 150), hot)


def motes(arr, t, strength=1.0, tint=(255, 238, 205), seed=5, **_):
    n = int(46 * strength)
    P = _parts(n, seed)
    z = P["z"]
    x = (P["x"] * W + (6 + 20 * z) * t * P["s"] + np.sin(t * 0.7 + P["ph"]) * 26) % W
    y = (P["y"] * H * 0.85 + H * 0.05 + np.sin(t * 0.5 + P["ph"] * 2) * 40 - (4 + 8 * z) * t) % H
    tw = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(t * (2.2 + P["s"] * 2) + P["ph"] * 5))
    m = np.zeros((H, W), np.uint8)
    for i in range(n):
        cv2.circle(m, (int(x[i]), int(y[i])), max(2, int(2.5 + 5.5 * z[i])), int(255 * tw[i]), -1, cv2.LINE_AA)
    halo = cv2.GaussianBlur(m, (0, 0), 6)
    _blend(arr, tint, (halo.astype(np.uint16) * 6 // 10).astype(np.uint8))
    _blend(arr, tint, cv2.GaussianBlur(m, (0, 0), 1.0))


def _mist_tex(seed=6):
    if seed not in _TEX:
        r = np.random.default_rng(seed)
        w, h = W // 2, 180                                           # half size, tileable horizontally
        n = np.zeros((h, w), np.float32)
        for sc, a in ((60, 1.0), (24, 0.5), (10, 0.25)):
            g = r.normal(0, 1, (h // sc + 3, w // sc + 1)).astype(np.float32)
            g = np.concatenate([g, g[:, :1]], 1)                       # wrap so the tile repeats seamlessly
            n += cv2.resize(g, (w + w // (w // sc), h + 3 * sc), interpolation=cv2.INTER_CUBIC)[:h, :w] * a
        n = (n - n.min()) / (n.max() - n.min() + 1e-6)
        prof = np.sin(np.linspace(0, math.pi, h)) ** 1.6                 # soft top and bottom edges
        tex = np.clip((n - 0.35) * 1.8, 0, 1) * prof[:, None]
        _TEX[seed] = cv2.resize(tex, (W, h * 2), interpolation=cv2.INTER_LINEAR)
    return _TEX[seed]


def mist(arr, t, strength=1.0, y0=1330, y1=560, tint=(206, 212, 222), seed=6, **_):
    """Bands default to the ground (y0) and the far background (y1), clear of faces at y ~700-1150."""
    tex = _mist_tex(seed); th = tex.shape[0]
    for yc, sp, a, flip in ((y0, 30, 0.55, False), (y1, -16, 0.38, True)):
        if yc is None: continue
        off = int(t * sp) % W
        band = np.roll(tex[:, ::-1] if flip else tex, off, axis=1)
        top = int(yc - th / 2); s0, s1 = max(0, top), min(H, top + th)
        if s1 <= s0: continue
        m = np.clip(band[s0 - top:s1 - top] * (a * strength), 0, 1)[..., None]   # dense: blend the band directly
        sub = arr[s0:s1].astype(np.float32)
        arr[s0:s1] = (sub + (np.array(tint, np.float32) - sub) * m).astype(np.uint8)


_GRAD = {}


def firelight(arr, t, strength=1.0, y=1500, seed=8, **_):
    """Warm, flickering light thrown up from a fire below (or at y): the whole scene breathes with the flames."""
    key = int(y)
    if key not in _GRAD:
        yy = np.arange(H, dtype=np.float32)[:, None]
        _GRAD[key] = np.clip(1 - np.abs(yy - y) / 1100, 0, 1) ** 1.6
    f = 0.62 + 0.2 * math.sin(t * 9.1 + seed) + 0.12 * math.sin(t * 23.7 + 2 * seed) + 0.06 * math.sin(t * 41.3)
    if "lut" not in _GRAD:
        v = np.arange(256, dtype=np.float32)
        _GRAD["lut"] = [np.clip(v * m + a, 0, 255).astype(np.uint8) for m, a in ((1.30, 38), (1.06, 12), (0.82, 0))]
    g8 = np.clip(_GRAD[key][:, 0] * 0.30 * strength * f * 256, 0, 255).astype(np.uint16)
    rows = np.nonzero(g8 > 2)[0]
    if len(rows) == 0: return
    r0, r1 = rows[0], rows[-1] + 1
    sub = arr[r0:r1]
    lit = np.dstack([cv2.LUT(sub[..., c], _GRAD["lut"][c]) for c in range(3)])
    d = lit.astype(np.int16) - sub.astype(np.int16)
    arr[r0:r1] = np.clip(sub.astype(np.int16) + ((d * g8[r0:r1, None, None].astype(np.int16)) >> 8), 0, 255).astype(np.uint8)


def storm(arr, t, strength=1.0, wind=0.45, seed=7, flashes=None, **kw):
    rain(arr, t, strength=strength * 1.35, wind=wind, seed=seed, **kw)
    ts = flashes if flashes is not None else [1.1 + 4.7 * i + (i % 2) * 1.3 for i in range(12)]
    for tf in ts:                                                    # lightning: a double flicker, then fade
        d = t - tf
        if 0 <= d < 0.45:
            a = (0.55 if d < 0.06 else 0.0) + (0.4 if 0.1 < d < 0.16 else 0.0) + max(0.0, 0.22 * (1 - d / 0.45))
            m = np.full(arr.shape[:2], int(255 * min(0.6, a) * strength), np.uint8)
            _blend(arr, (232, 238, 255), m)


KINDS = dict(rain=rain, snow=snow, ash=ash, embers=embers, motes=motes, mist=mist, storm=storm, firelight=firelight)


def apply(img, spec, t, seed=0):
    """img: PIL image; spec: "rain" | ("rain", {opts}) | list of those. Returns a PIL RGBA image."""
    if not spec: return img
    specs = spec if isinstance(spec, list) else [spec]
    arr = np.array(img.convert("RGB"))
    for j, s in enumerate(specs):
        kind, opts = (s, {}) if isinstance(s, str) else (s[0], dict(s[1]))
        opts.setdefault("seed", seed * 31 + j * 7 + 1)
        KINDS[kind](arr, t, **opts)
    return Image.fromarray(arr).convert("RGBA")
