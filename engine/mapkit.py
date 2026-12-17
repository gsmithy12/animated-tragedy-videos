"""mapkit.py: the 'old atlas' location map (17 Dec 2026; replaces the flat green globe of SV.map_drop).

The user asked for a better map (and not in every video). What it does, in one shot of ~2-3 s:
  - an inked, aged-paper globe (parchment land, slate sea with engraved water-lines along the coasts, country borders,
    rivers, lakes, graticule, 3D shading) turns from a nearby start to the place and zooms smoothly to a regional view
    (Natural Earth 1:50m data, so the close-up has real coastlines, borders and towns, not a flat green field);
  - the 3-4 biggest nearby towns fade in for context;
  - a red ink ring is hand-drawn round the spot, coordinates type out, and the place label pops;
  - optional route= draws the journey as a dashed red line (ships, airships, trains, flights), ending at the spot.
USE (in shots.py):  def s_map(t, D): return MK.atlas(t, D, lat, lon, "DYATLOV PASS, URALS", year=1959)
    route=[(lat, lon), ...]  the path travelled, ending at (or near) the disaster.  km=  the width of the final view.
Render cost ~0.1-0.2 s per frame.
"""
import math, os, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
_HERE = os.path.dirname(os.path.abspath(__file__))
_D = None
LM = "/usr/share/texmf/fonts/opentype/public/lm/"
_F = {}


def _font(name, size):
    k = (name, size)
    if k not in _F:
        try: _F[k] = ImageFont.truetype(os.path.join(LM, name), size)
        except OSError: _F[k] = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", size)
    return _F[k]


def _data():
    global _D
    if _D is None:
        z = np.load(os.path.join(_HERE, "mapdata.npz"))
        _D = {}
        for k in ("land", "lakes", "bord", "riv"):
            xy, n = z[k + "_xy"], z[k + "_n"]
            parts = np.split(np.radians(xy.astype(np.float64)), np.cumsum(n)[:-1])
            cen = []
            for p in parts:                                        # unit-vector centre + angular radius, for culling
                v = _unit(p[:, 0], p[:, 1]); c = v.mean(0); c /= np.linalg.norm(c) + 1e-12
                cen.append((c, float(np.arccos(np.clip(v @ c, -1, 1)).max())))
            _D[k] = (parts, cen)
        _D["pl"] = (z["pl_name"], np.radians(z["pl_ll"].astype(np.float64)), z["pl_pop"])
    return _D


def _unit(lon, lat):
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)


def _ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)
def _clamp(x): return min(1.0, max(0.0, x))


class _Proj:
    def __init__(self, lon0, lat0, R, cx, cy):
        self.lon0, self.lat0, self.R, self.cx, self.cy = lon0, lat0, R, cx, cy
        self.c = _unit(np.array(lon0), np.array(lat0))
        half = math.hypot(W, H) / 2 / R                             # angular radius of what's on screen
        self.view = math.pi / 2 if half >= 1 else math.asin(half) + 0.02

    def visible(self, cen):
        c, r = cen
        return math.acos(max(-1, min(1, float(c @ self.c)))) - r < self.view

    def __call__(self, lonlat):
        lon, lat = lonlat[:, 0], lonlat[:, 1]
        cl = np.cos(lat); dl = lon - self.lon0
        x = cl * np.sin(dl)
        y = math.cos(self.lat0) * np.sin(lat) - math.sin(self.lat0) * cl * np.cos(dl)
        z = math.sin(self.lat0) * np.sin(lat) + math.cos(self.lat0) * cl * np.cos(dl)
        back = z < 0
        if back.any():                                             # push hidden points onto the rim
            n = np.hypot(x[back], y[back]) + 1e-9; x = x.copy(); y = y.copy(); x[back] /= n; y[back] /= n
        return np.stack([self.cx + self.R * x, self.cy - self.R * y], 1), back


_GRID = None
def _grid():
    global _GRID
    if _GRID is None:
        yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32); _GRID = (yy * 2 + 1, xx * 2 + 1)
    return _GRID


_GRAIN = None
def _grain():
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(3)
        g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        g = cv2.GaussianBlur(g, (0, 0), 1.2) * 0.6 + cv2.GaussianBlur(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 18) * 6
        g = cv2.resize(g, (W, H))
        _GRAIN = np.clip(1 + g * 0.05, 0.85, 1.15).astype(np.float32)[..., None]
    return _GRAIN


SEA, LAND, INK, BORDER, RIVER, BG = (44, 64, 78), (216, 199, 160), (34, 28, 24), (128, 92, 70), (70, 104, 124), (14, 15, 19)
RED = (196, 30, 24)


def _poly_pts(P, part):
    xy, back = P(part)
    if back.all(): return None
    return [tuple(p) for p in xy]


def _lines(d, P, key, col, width, step=1):
    parts, cen = _data()[key]
    for p, c in zip(parts, cen):
        if not P.visible(c): continue
        xy, back = P(p[::step])
        seg = []
        for q, b in zip(xy, back):
            if b:
                if len(seg) > 1: d.line(seg, fill=col, width=width, joint="curve")
                seg = []
            else: seg.append((float(q[0]), float(q[1])))
        if len(seg) > 1: d.line(seg, fill=col, width=width, joint="curve")


def _base(P, zoom_detail):
    """The globe/map itself as an RGB uint8 array."""
    sc = 2                                                        # land mask at half size for the water lines
    mask = Image.new("L", (W // sc, H // sc), 0); md = ImageDraw.Draw(mask)
    Ps = _Proj(P.lon0, P.lat0, P.R / sc, P.cx / sc, P.cy / sc)
    parts, cen = _data()["land"]
    for p, c in zip(parts, cen):
        if not P.visible(c): continue
        pts = _poly_pts(Ps, p)
        if pts and len(pts) > 2: md.polygon(pts, fill=255)
    lparts, lcen = _data()["lakes"]
    for p, c in zip(lparts, lcen):
        if not P.visible(c): continue
        pts = _poly_pts(Ps, p)
        if pts and len(pts) > 2: md.polygon(pts, fill=0)
    m = np.asarray(mask)
    # engraved water-lines: rings in the sea following the coast
    dist = cv2.distanceTransform((m == 0).astype(np.uint8), cv2.DIST_L2, 3)
    wl = np.zeros_like(dist)
    for k, a in ((6, 0.55), (13, 0.38), (22, 0.24), (34, 0.13)):
        wl = np.maximum(wl, np.clip(1 - np.abs(dist - k) / 0.9, 0, 1) * a)
    wl *= (m == 0)
    m_f = m.astype(np.float32)[..., None] / 255
    wl_f = wl[..., None]
    sea = np.array(SEA, np.float32); land = np.array(LAND, np.float32)
    img = sea * (1 - m_f) + land * m_f
    img = img * (1 - wl_f * 0.45) + np.array((150, 172, 180), np.float32) * wl_f * 0.45
    # globe shading (light from the upper left) and the space round it (at half size, upscaled after)
    yy, xx = _grid()
    rr = np.sqrt((xx - P.cx) ** 2 + (yy - P.cy) ** 2) / P.R
    if P.R < 2600:
        shade = np.clip(1 - 0.55 * np.clip(rr, 0, 1) ** 3 + 0.12 * np.clip(1 - np.hypot(xx - (P.cx - P.R * .35), yy - (P.cy - P.R * .35)) / P.R, 0, 1), 0, 1.2)[..., None]
        img = img * shade
        inside = np.clip((1 - rr) * P.R / 1.5, 0, 1)[..., None]
        bg = np.array(BG, np.float32) * (1 + 0.6 * np.clip(1 - np.abs(rr - 1) * 3, 0, 1))[..., None]  # faint halo
        img = img * inside + bg * (1 - inside)
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR) * _grain()
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out, "RGBA")
    # graticule
    step = 10 if P.R > 1500 else 30
    for la in range(-80, 81, step):
        _gr(d, P, np.radians(np.array([[lo, la] for lo in np.arange(-180, 181, 2)], float)))
    for lo in range(-180, 180, step):
        _gr(d, P, np.radians(np.array([[lo, la] for la in np.arange(-88, 89, 2)], float)))
    # rivers, borders, coasts
    if zoom_detail > 0: _lines(d, P, "riv", RIVER + (int(200 * zoom_detail),), 3)
    _lines(d, P, "bord", BORDER + (int(110 + 120 * zoom_detail),), 3 if P.R > 1500 else 2)
    _lines(d, P, "land", INK + (230,), 4 if P.R > 1500 else 3)
    _lines(d, P, "lakes", INK + (200,), 2)
    if P.R < 2600:
        d.ellipse([P.cx - P.R, P.cy - P.R, P.cx + P.R, P.cy + P.R], outline=(30, 26, 22, 255), width=6)
        d.ellipse([P.cx - P.R - 14, P.cy - P.R - 14, P.cx + P.R + 14, P.cy + P.R + 14], outline=(200, 185, 150, 60), width=2)
    return out


def _gr(d, P, pts):
    xy, back = P(pts)
    seg = []
    for q, b in zip(xy, back):
        if b:
            if len(seg) > 1: d.line(seg, fill=(30, 26, 22, 60), width=2)
            seg = []
        else: seg.append((float(q[0]), float(q[1])))
    if len(seg) > 1: d.line(seg, fill=(30, 26, 22, 60), width=2)


def _halo_text(d, xy, s, font, fill, halo=(226, 212, 176), anchor="mm", hw=5, alpha=255):
    d.text(xy, s, font=font, fill=fill + (alpha,), anchor=anchor, stroke_width=hw, stroke_fill=halo + (int(alpha * 0.85),))


def _ring(d, x, y, r, p, seed=1, width=9):
    """A hand-drawn red ink ring, drawn on stroke by stroke (p 0..1), slightly overshooting like a real pen."""
    rnd = random.Random(seed)
    a0 = rnd.uniform(0, 6.28); n = 90
    k1, k2 = rnd.uniform(0.04, 0.08), rnd.uniform(0, 6.28)
    pts = []
    for i in range(int(n * 1.12 * p) + 1):
        a = a0 + 2 * math.pi * i / n
        rr = r * (1 + k1 * math.sin(2 * a + k2) + 0.05 * i / n)
        pts.append((x + rr * math.cos(a) * 1.08, y + rr * math.sin(a) * 0.92))
    if len(pts) > 1:
        d.line(pts, fill=RED + (235,), width=width, joint="curve")
        d.line([(px + 2, py + 1) for px, py in pts], fill=RED + (120,), width=max(2, width // 3))


def _dms(v, pos, neg):
    a = abs(v); dg = int(a); mi = int(round((a - dg) * 60))
    if mi == 60: dg, mi = dg + 1, 0
    return f"{dg}°{mi:02d}'{pos if v >= 0 else neg}"


def _gc_interp(a, b, n):
    """Great-circle points between (lat, lon) a and b, as radians [lon, lat]."""
    va, vb = _unit(np.radians(a[1]), np.radians(a[0])), _unit(np.radians(b[1]), np.radians(b[0]))
    om = math.acos(max(-1, min(1, float(va @ vb))))
    if om < 1e-6: return np.radians(np.array([[a[1], a[0]]] * n))
    s = np.linspace(0, 1, n)[:, None]
    v = (np.sin((1 - s) * om) * va + np.sin(s * om) * vb) / math.sin(om)
    return np.stack([np.arctan2(v[:, 1], v[:, 0]), np.arcsin(np.clip(v[:, 2], -1, 1))], 1)


def atlas(t, D, lat, lon, place, year=None, route=None, km=None, start=None, label_y=1420, seed=None):
    """The map shot. Returns an RGBA 1080x1920 image. See the module docstring."""
    import severity as SV
    seed = seed if seed is not None else int(abs(lat * 1000 + lon * 7)) % 997
    rnd = random.Random(seed)
    # framing: the spot (or the route's middle) and the width of the final view
    if route:
        pts = list(route) + [(lat, lon)]
        la_c = sum(p[0] for p in pts) / len(pts); lo_c = sum(p[1] for p in pts) / len(pts)
        span = max(_gc_dist(p, (la_c, lo_c)) for p in pts) * 2.6
        km = km or max(900, span)
    else:
        la_c, lo_c = lat, lon
        km = km or 1300
    if start is None or tuple(start) == (20.0, -30.0):
        start = (la_c - rnd.choice([-1, 1]) * rnd.uniform(12, 22), lo_c - rnd.uniform(35, 55))
    spin = _ease(t / max(0.6, D * 0.5))
    zoom = _ease((t - D * 0.12) / max(0.5, D * 0.58))
    la0 = start[0] + (la_c - start[0]) * spin; lo0 = start[1] + (lo_c - start[1]) * spin
    Rf = (W / 2) / math.sin(min(1.4, km / 2 / 6371))
    R = math.exp(math.log(560) + (math.log(Rf) - math.log(560)) * zoom) * (1 + 0.05 * _clamp((t - D * 0.7) / (D * 0.3)))
    cx, cy = W / 2, 900
    P = _Proj(math.radians(lo0), math.radians(la0), R, cx, cy)
    detail = _clamp((R - 1500) / 2000)
    img = _base(P, detail).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    (px, py), = P(np.radians(np.array([[lon, lat]], float)))[0]
    # nearby towns (context), fading in as we arrive
    cf = _clamp((zoom - 0.75) / 0.2)
    if cf > 0:
        names, ll, pop = _data()["pl"]
        xy, back = P(ll[:, ::-1])
        ok = (~back) & (xy[:, 0] > 90) & (xy[:, 0] < W - 90) & (xy[:, 1] > 430) & (xy[:, 1] < 1220)
        chosen = []
        for i in np.argsort(-pop):
            if not ok[i] or pop[i] < 50000: continue
            x, y = xy[i]
            if math.hypot(x - px, y - py) < 190 or any(math.hypot(x - a, y - b) < 230 for a, b in chosen): continue
            chosen.append((x, y))
            fnt = _font("lmroman10-bold.otf", 36)
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=INK + (int(230 * cf),))
            _halo_text(d, (x, y - 30), str(names[i]), fnt, INK, alpha=int(255 * cf))
            if len(chosen) >= 4: break
    # route: a dashed red line drawn on along the journey, ending at the spot
    if route:
        rp = _ease((t - D * 0.3) / max(0.5, D * 0.42))
        path = [route[0]] + list(route[1:]) + [(lat, lon)]
        ll = np.concatenate([_gc_interp(path[i], path[i + 1], 60) for i in range(len(path) - 1)])
        xy, back = P(ll)
        n = int(len(xy) * rp)
        for i in range(0, max(0, n - 1), 3):
            if not back[i] and not back[i + 1]:
                d.line([tuple(xy[i]), tuple(xy[min(i + 2, n - 1)])], fill=RED + (230,), width=7)
        s0 = xy[0]
        if not back[0]:
            d.ellipse([s0[0] - 12, s0[1] - 12, s0[0] + 12, s0[1] + 12], fill=LAND + (255,), outline=RED + (255,), width=5)
        if 0 < rp < 1 and n > 0:
            hx, hy = xy[n - 1]; d.ellipse([hx - 11, hy - 11, hx + 11, hy + 11], fill=RED + (255,))
    # the spot: dot, hand-drawn ring, ticks
    rp = _clamp((t - D * 0.62) / max(0.35, D * 0.22))
    if rp > 0:
        SV.glow(img, px, py, 150, (255, 70, 40), 0.35 * rp)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED + (255,), outline=INK + (255,), width=3)
        _ring(d, px, py, 78, _ease(rp), seed)
        tk = _clamp((rp - 0.6) / 0.4)
        for a in range(4):
            ang = a * math.pi / 2 + math.pi / 4
            r0, r1 = 104, 104 + 30 * tk
            d.line([(px + r0 * math.cos(ang), py + r0 * math.sin(ang)), (px + r1 * math.cos(ang), py + r1 * math.sin(ang))], fill=RED + (220,), width=6)
        SV.emit_circle(px, py, 120) if hasattr(SV, "emit_circle") else None
    # coordinates typing out, top of frame
    cp = _clamp((t - D * 0.66) / max(0.3, D * 0.25))
    if cp > 0:
        s = f"{_dms(lat, 'N', 'S')}   {_dms(lon, 'E', 'W')}"
        full = s; s = s[: max(1, int(len(s) * cp))]
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 46)
        bw = d.textlength(full, font=f)
        d.rounded_rectangle([W / 2 - bw / 2 - 26, 300 - 40, W / 2 + bw / 2 + 26, 300 + 40], 10, fill=(14, 15, 19, 215))
        d.text((W / 2 - bw / 2, 300), s, font=f, fill=(236, 226, 200, 255), anchor="lm")
    lp = SV.pop(t, D * 0.74, 0.35)
    if lp > 0:
        SV._label(img, W / 2, label_y, place + (f" · {year}" if year else ""), size=64, bg=RED, p=lp, pad=(34, 18))
    return img


def _gc_dist(a, b):
    va, vb = _unit(np.radians(a[1]), np.radians(a[0])), _unit(np.radians(b[1]), np.radians(b[0]))
    return 6371 * math.acos(max(-1, min(1, float(va @ vb))))
