"""The Silver Bridge collapse (15 Dec 1967), Point Pleasant WV / Gallipolis OH: scene functions.
An eyebar-chain suspension bridge over the Ohio River at dusk: rush-hour traffic, eyebar 330 parts at the Ohio tower,
the towers topple, the deck falls into the river; the toll; the twist (one steel bar with a 0.1 in crack, two bars per
link, no backup, hidden inside the joint); the broken eyebar on the bank."""
import math, random, os
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import footage as FT
from severity import W, H, INK, ease, clamp, lerp, mix

PAD = 240
STEEL, STEEL_D, STEEL_L = (178, 188, 200), (116, 126, 140), (226, 232, 240)   # the aluminium-painted ("silver") steel
CONC, CONC_D = (170, 162, 150), (118, 112, 104)
RUST = (150, 84, 50)
WATERLINE = 1190
TL, TR, TOP, DECK = 230, 850, 470, 1010
CARCOLS = [(176, 48, 44), (52, 92, 150), (210, 196, 150), (70, 120, 90), (230, 228, 220), (120, 70, 110), (200, 150, 50), (60, 64, 76)]


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


def pan(t, D, move, amount, depth):
    p = ease(t / max(D, 0.01))
    dx = {"pan_right": -1, "pan_left": 1}.get(move, 0) * (p - 0.5) * 2 * PAD * 0.8 * amount
    dy = (-(p - 0.5) * 60 * depth) if move == "push" else 0
    return dx * depth, dy


def lab(img, x, y, text, size, bg, t, t0, half=None):
    if t <= t0: return
    d = ImageDraw.Draw(img); w = d.textlength(text, font=SV.F(SV.BLACK, size)) / 2 + 30
    w = min(half or w, 470)
    SV.keep_box([x - w, y - size * 0.75, x + w, y + size * 0.75], 14)
    SV._label(img, x, y, text, size=size, bg=bg, p=pop(t, t0))


def nt(c, k): return mix(c, (18, 24, 48), k)


# ------------------------------------------------------------------ the Ohio valley at dusk
def _town(img, d, w):                                                   # Point Pleasant on the far bank, lit windows
    r = random.Random(5)
    d.polygon([(0, 1150), (w, 1140), (w, 1196), (0, 1196)], fill=(58, 54, 64))
    x = 10
    while x < w:
        bw = r.uniform(40, 90); bh = r.uniform(30, 80)
        d.rectangle([x, 1150 - bh, x + bw, 1192], fill=r.choice([(74, 66, 76), (88, 78, 84), (64, 60, 72)]), outline=INK, width=3)
        d.polygon([(x - 4, 1150 - bh), (x + bw / 2, 1150 - bh - 22), (x + bw + 4, 1150 - bh)], fill=(52, 46, 56), outline=INK, width=3)
        for k in range(int(bw // 26)):
            if r.random() < .6: d.rectangle([x + 8 + k * 26, 1160 - bh + 10, x + 20 + k * 26, 1160 - bh + 24], fill=(255, 214, 130))
        x += bw + r.uniform(6, 30)


_VC = {}
def valley(mood="dusk", seed=1, town=True):
    if (mood, seed, town) in _VC: return _VC[(mood, seed, town)]
    sea = ST.sea_set(mood, seed, horizon=WATERLINE)
    lays = [(ST.sky(mood, seed, .62), 0), (lambda q: ST.clouds(q, mood, seed, y0=200, y1=760, n=7, speed=6), .08),
            (ST.ridge(1010, 150, nt((120, 96, 110), .3), seed + 3, rough=.8, edge=(255, 190, 150), edge_a=70), .18),
            (ST.ridge(1120, 70, nt((82, 76, 86), .35), seed + 5, trees=40, tree_col=(50, 52, 60)), .3)]
    if town: lays.append((ST.layer(("town", seed), _town, tex=.1), .38))
    lays.append((sea.layers[3][0], .6))
    _VC[(mood, seed, town)] = ST.Set(lays, mood)
    return _VC[(mood, seed, town)]


# ------------------------------------------------------------------ cars
def _car(d, x, y, s, col, facing=1, lit=True):
    """A 1960s sedan side view, base at y, s=1 -> 330 px long."""
    f = facing; X = lambda u: x + u * s * f
    dk = mix(col, (0, 0, 0), .35); lt = mix(col, (255, 255, 255), .3)
    d.polygon([(X(-165), y - 40 * s), (X(-168), y - 88 * s), (X(-100), y - 98 * s), (X(150), y - 96 * s), (X(168), y - 80 * s), (X(170), y - 40 * s)], fill=col, outline=INK, width=max(2, int(5 * s)))
    d.line([(X(-160), y - 78 * s), (X(162), y - 76 * s)], fill=lt, width=max(1, int(4 * s)))
    d.polygon([(X(-100), y - 96 * s), (X(-70), y - 148 * s), (X(60), y - 148 * s), (X(100), y - 96 * s)], fill=dk, outline=INK, width=max(2, int(5 * s)))
    d.polygon([(X(-86), y - 100 * s), (X(-62), y - 140 * s), (X(-10), y - 140 * s), (X(-10), y - 100 * s)], fill=(120, 136, 160), outline=INK, width=max(1, int(3 * s)))
    d.polygon([(X(2), y - 100 * s), (X(2), y - 140 * s), (X(54), y - 140 * s), (X(86), y - 100 * s)], fill=(120, 136, 160), outline=INK, width=max(1, int(3 * s)))
    hx = X(30); d.ellipse([hx - 16 * s, y - 136 * s, hx + 16 * s, y - 104 * s], fill=(30, 30, 40))          # the driver, a silhouette
    d.rectangle([min(X(-172), X(-150)), y - 50 * s, max(X(-172), X(-150)), y - 38 * s], fill=STEEL_L, outline=INK, width=max(1, int(2 * s)))
    d.rectangle([min(X(150), X(174)), y - 50 * s, max(X(150), X(174)), y - 38 * s], fill=STEEL_L, outline=INK, width=max(1, int(2 * s)))
    for u in (-105, 105):
        cx = X(u); d.ellipse([cx - 34 * s, y - 70 * s, cx + 34 * s, y - 2 * s], fill=(26, 24, 28), outline=INK, width=max(1, int(3 * s)))
        d.ellipse([cx - 15 * s, y - 51 * s, cx + 15 * s, y - 21 * s], fill=STEEL, outline=INK, width=max(1, int(2 * s)))
    hl = (X(162), y - 66 * s); tl = (X(-164), y - 66 * s)
    d.ellipse([hl[0] - 9 * s, hl[1] - 9 * s, hl[0] + 9 * s, hl[1] + 9 * s], fill=(255, 240, 190) if lit else (200, 200, 190), outline=INK, width=max(1, int(2 * s)))
    d.rectangle([tl[0] - 6 * s, tl[1] - 8 * s, tl[0] + 6 * s, tl[1] + 8 * s], fill=(240, 40, 30))
    return hl, tl


def car_lights(img, hl, tl, s, a=1.0):
    SV.glow(img, hl[0], hl[1], 90 * s + 20, (255, 226, 160), .7 * a); SV.emit_circle(hl[0], hl[1], 12 * s + 3)
    SV.glow(img, tl[0], tl[1], 50 * s + 12, (255, 60, 40), .5 * a); SV.emit_circle(tl[0], tl[1], 8 * s + 2)


# ------------------------------------------------------------------ the bridge (side view), with its collapse
def chain_y(x): return TOP + 455 * (1 - ((x - 540) / 310) ** 2)


MAIN = [TL + i * (TR - TL) / 12 for i in range(13)]
SIDE_L = [lerp(TL, -330, i / 7) for i in range(8)]
SIDE_R = [lerp(TR, 1410, i / 7) for i in range(8)]
def side_y(x, x0): u = abs(x - x0) / 560; return lerp(TOP, 985, u) + 40 * math.sin(math.pi * u)
SEGS = [(-340 + i * 70, -340 + (i + 1) * 70) for i in range(25)]             # deck pieces between hangers
CARS = [(-250, 0), (-120, 1), (20, 2), (140, 3), (260, 4), (390, 5), (520, 6), (640, 7), (760, 0), (880, 2), (1010, 1), (1140, 4), (1270, 3)]
BREAK_X = 1000                                                        # eyebar 330, the Ohio side span next to the Ohio tower


def fall_of(x, a):
    """(dy, rot degrees) of the deck at bridge x, a seconds after the eyebar parted."""
    if a is None: return 0.0, 0.0
    dl = .04 + abs(x - BREAK_X) / 1400 * .95
    f = max(0.0, a - dl)
    return .5 * 2300 * f * f, (14 if x < 540 else -14) * f * (1 + .5 * math.sin(x))


def tower_ang(side, a):
    if a is None: return 0.0
    if side > 0: return min(34.0, 70 * max(0.0, a - .12) ** 2)
    return -min(30.0, 60 * max(0.0, a - .55) ** 2)


def _rot(px, py, cx, cy, ang):
    r = math.radians(ang); c, s = math.cos(r), math.sin(r)
    return cx + (px - cx) * c - (py - cy) * s, cy + (px - cx) * s + (py - cy) * c


def bridge(img, a=None, sc=1.0, cx=540, ox=0.0, oy=None, k=0.0, cars=True, hilite=None, t=0.0):
    """Draw the bridge. a = seconds since the eyebar parted (None = standing). sc/cx/ox/oy frame it (screen = (x-cx)*sc+540+ox).
    Everything below the waterline is hidden (the river covers what falls in). hilite = pulse 0..1 on eyebar 330."""
    if oy is None: oy = WATERLINE - (1000 + 190 * sc)
    def P(x, y): return ((x - cx) * sc + 540 + ox, (y - 1000) * sc + 1000 + oy)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    st, sd, sl, ik = nt(STEEL, k), nt(STEEL_D, k), nt(STEEL_L, k), INK
    lw = max(3, int(5 * sc))
    # piers (concrete, standing in the river)
    for xt in (TL, TR):
        q = [P(xt - 52, 1112), P(xt + 52, 1112), P(xt + 66, 1240), P(xt - 66, 1240)]
        d.polygon(q, fill=nt(CONC, k), outline=ik, width=lw)
        d.line([P(xt - 40, 1130), P(xt + 40, 1130)], fill=nt(CONC_D, k), width=lw)
    # towers (rocking-type steel towers), tipping when they fall
    tops = {}
    for side, xt in ((-1, TL), (1, TR)):
        ang = tower_ang(side, a); base = (xt, 1112)
        def R(px, py): return P(*_rot(px, py, base[0], base[1], ang))
        for leg in (-1, 1):
            d.polygon([R(xt + leg * 34 - 13, 1112), R(xt + leg * 34 + 13, 1112), R(xt + leg * 20 + 9, TOP + 20), R(xt + leg * 20 - 9, TOP + 20)], fill=st, outline=ik, width=lw)
        for i in range(7):                                             # lattice bracing
            y0 = lerp(1100, TOP + 40, i / 7); y1 = lerp(1100, TOP + 40, (i + 1) / 7)
            w0 = lerp(34, 20, i / 7); w1 = lerp(34, 20, (i + 1) / 7)
            d.line([R(xt - w0, y0), R(xt + w1, y1)], fill=sd, width=max(2, int(4 * sc)))
            d.line([R(xt + w0, y0), R(xt - w1, y1)], fill=sd, width=max(2, int(4 * sc)))
            d.line([R(xt - w1, y1), R(xt + w1, y1)], fill=sd, width=max(2, int(4 * sc)))
        d.polygon([R(xt - 40, TOP + 26), R(xt + 40, TOP + 26), R(xt + 30, TOP - 14), R(xt - 30, TOP - 14)], fill=sl, outline=ik, width=lw)
        tops[side] = _rot(xt, TOP, base[0], base[1], ang)
    # the deck pieces, with cars
    deckpts = {}
    for (x0, x1) in SEGS:
        xm = (x0 + x1) / 2; dy, rot = fall_of(xm, a)
        if (x0 < TL < x1) or (x0 < TR < x1): dy *= .6
        cy0 = DECK + dy
        def Q(px, py): return P(*_rot(px, py + dy, xm, cy0, rot))
        d.polygon([Q(x0, DECK - 8), Q(x1 + 1, DECK - 8), Q(x1 + 1, DECK + 16), Q(x0, DECK + 16)], fill=nt((96, 92, 96), k), outline=ik, width=lw)
        d.polygon([Q(x0, DECK + 16), Q(x1 + 1, DECK + 16), Q(x1 + 1, DECK + 48), Q(x0, DECK + 48)], fill=sd, outline=ik, width=max(2, int(3 * sc)))
        d.line([Q(x0, DECK + 16), Q(xm, DECK + 48), Q(x1, DECK + 16)], fill=st, width=max(2, int(4 * sc)))
        d.line([Q(x0, DECK - 30), Q(x1, DECK - 30)], fill=st, width=max(2, int(3 * sc)))
        d.line([Q(x0 + 4, DECK - 30), Q(x0 + 4, DECK - 8)], fill=st, width=max(2, int(3 * sc)))
        deckpts[(x0, x1)] = (dy, rot, xm, cy0)
    lights = []
    if cars:
        for cxp, ci in CARS:
            seg = next(s_ for s_ in SEGS if s_[0] <= cxp < s_[1]); dy, rot, xm, cy0 = deckpts[seg]
            px, py = P(*_rot(cxp, DECK - 8 + dy, xm, cy0, rot))
            if py > WATERLINE + 20: continue
            hl, tl = _car(d, px, py, .24 * sc, CARCOLS[ci], facing=1 if ci % 2 else -1)
            if py < WATERLINE - 10: lights.append((hl, tl))
    # chains: links (pairs of eyebars) with pins, and hangers
    def cpt(x, yb):
        dy, _ = fall_of(x, a)
        if x <= TL or x >= TR:
            tp = tops[-1 if x <= TL else 1]; u = clamp(abs(x - (TL if x <= TL else TR)) / 560)
            return P(lerp(tp[0], x, u), lerp(tp[1], yb + dy, u))
        u = (x - TL) / (TR - TL); top_y = lerp(tops[-1][1], tops[1][1], u); top_x = lerp(tops[-1][0] - TL, tops[1][0] - TR, u)
        w = 1 - 4 * (u - .5) ** 2
        return P(x + top_x * (1 - w), lerp(top_y, yb + dy, w) + (yb - TOP) * (1 - w) * (0 if a is None else 1))
    broken = a is not None and a > 0
    def link(p0, p1, col, hl_=False):
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); nx, ny = -math.sin(ang) * 6 * sc, math.cos(ang) * 6 * sc
        for s_ in (-1, 1):
            d.line([(p0[0] + nx * s_, p0[1] + ny * s_), (p1[0] + nx * s_, p1[1] + ny * s_)], fill=ik, width=max(4, int(9 * sc)))
            d.line([(p0[0] + nx * s_, p0[1] + ny * s_), (p1[0] + nx * s_, p1[1] + ny * s_)], fill=col, width=max(2, int(5 * sc)))
    def chain(xs, yfun, side):
        pts = [cpt(x, yfun(x)) for x in xs]
        for i in range(len(pts) - 1):
            if broken and side == 1 and i == 0: continue             # the parted link at the Ohio tower
            hl_ = hilite is not None and side == 1 and i == 0
            link(pts[i], pts[i + 1], mix(sl, (255, 60, 40), hilite) if hl_ else sl)
        for i, p in enumerate(pts):
            r = 7 * sc; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=st, outline=ik, width=max(2, int(3 * sc)))
        return pts
    mp = chain(MAIN, chain_y, 0)
    lp = chain(SIDE_L, lambda x: side_y(x, TL), -1)
    rp = chain(SIDE_R, lambda x: side_y(x, TR), 1)
    for xs, pts in ((MAIN, mp), (SIDE_L, lp), (SIDE_R, rp)):
        for x, p in zip(xs, pts):
            if x in (TL, TR): continue
            dy, rot = fall_of(x, a); dp = P(x, DECK - 8 + dy)
            if broken and xs is SIDE_R and x < SIDE_R[2]: continue
            d.line([p, dp], fill=st, width=max(2, int(3 * sc)))
    if hilite is not None:
        p0, p1 = rp[0], rp[1]; mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        SV.glow(lay, mx, my, 160 * sc, (255, 70, 40), .5 + .5 * hilite)
    # the river covers everything that falls in
    img.alpha_composite(lay.crop((0, 0, W, WATERLINE + 6)))
    for hl, tl in lights: car_lights(img, hl, tl, .24 * sc, 1 - k * .3)
    return P


def splashes(img, a, P, s=1.0, seeds=(1, 2, 3)):
    """Splashes where deck pieces hit the river."""
    if a is None: return
    for j, xm in enumerate((300, 540, 780, 1060, 0)):
        dl = .04 + abs(xm - BREAK_X) / 1400 * .95
        drop = (WATERLINE - P(0, DECK)[1]) / max(.3, s)
        th = dl + math.sqrt(2 * max(drop, 10) / 2300)
        x, _ = P(xm, DECK)
        if -200 < x < W + 200: FX.splash(img, x, WATERLINE + 6, a - th, s=.75 * s, seed=seeds[j % 3] + j)


# ------------------------------------------------------------------ 0 hook: the rush-hour bridge folds into the river
T_GO = 0.55
def s_hook(t, D):
    s = valley("dusk", 2); img = s.render(t, D, move="push", amount=.6)
    a = (t - T_GO) * .6 if t > T_GO else None
    P = bridge(img, a, sc=1.0, t=t)
    if a is not None:
        if a < .5: FX.sparks(img, *P(TR + 30, TOP + 10), a, n=26, s=1.0)
        splashes(img, a, P)
        FX.debris(img, *P(TR, 760), a, n=18, s=.9, ground=WATERLINE, kind="steel", seed=4)
    ST.dust(img, t, n=30, col=(255, 220, 190))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 1 stakes: 37 vehicles, bumper to bumper
def _deck_near(img, d, w):
    d.rectangle([0, 1238, w, 1250], fill=(150, 146, 140), outline=INK, width=4)                     # kerb
    d.rectangle([0, 1250, w, 1340], fill=(96, 92, 96), outline=INK, width=5)
    for x in range(0, w, 120): d.line([(x, 1340), (x + 60, 1440), (x + 120, 1340)], fill=STEEL_D, width=12)
    d.rectangle([0, 1334, w, 1350], fill=STEEL, outline=INK, width=4)
    d.rectangle([0, 1436, w, 1452], fill=STEEL, outline=INK, width=4)


def _rail(img, d, w):
    d.rectangle([0, 1000, w, 1012], fill=STEEL_L, outline=INK, width=4)
    d.rectangle([0, 1070, w, 1080], fill=STEEL, outline=INK, width=3)
    for x in range(0, w, 70): d.rectangle([x, 1000, x + 10, 1150], fill=STEEL, outline=INK, width=3)
    d.rectangle([0, 1140, w, 1238], fill=(110, 106, 110))
    for x in range(30, w, 140): d.line([(x, 1200), (x + 60, 1200)], fill=(230, 220, 160), width=6)        # lane paint


def _hangers(img, d, w):
    for i, x in enumerate(range(60, w, 300)):
        d.rectangle([x - 9, 0, x + 9, 1240], fill=STEEL, outline=INK, width=4)
        d.rectangle([x - 4, 0, x - 1, 1240], fill=STEEL_L)
    for i in range(6):                                                   # the eyebar chain overhead
        x0 = -60 + i * 300; y0 = 360 + i * 44; x1 = x0 + 300; y1 = y0 + 44
        for s_ in (-14, 14):
            d.line([(x0, y0 + s_), (x1, y1 + s_)], fill=INK, width=24); d.line([(x0, y0 + s_), (x1, y1 + s_)], fill=STEEL_L, width=14)
        d.ellipse([x1 - 30, y1 - 30, x1 + 30, y1 + 30], fill=STEEL, outline=INK, width=6)
        d.ellipse([x1 - 10, y1 - 10, x1 + 10, y1 + 10], fill=STEEL_D)


def traffic_set():
    if "traffic" in _VC: return _VC["traffic"]
    s = valley("dusk", 4, town=True); s = ST.Set(list(s.layers), "dusk"); _VC["traffic"] = s
    s.layers += [(ST.layer("rail", _rail, tex=.08), .7), (ST.layer("hang", _hangers, tex=.06), .85)]
    return s


def traffic(img, t, speed=40, freeze_at=None):
    tt = t if freeze_at is None else min(t, freeze_at)
    d = ImageDraw.Draw(img)
    for i in range(5):
        x = 1250 - i * 380 - speed * tt + 20 * math.sin(i * 2.1)
        ci = (i * 3 + 1) % len(CARCOLS)
        b = 1.5 * math.sin(tt * 9 + i) if freeze_at is None or t < freeze_at else 0
        ST.contact_shadow(img, x, 1238, 300, 140)
        hl, tl = _car(d, x, 1236 + b, .95, CARCOLS[ci], facing=-1)
        for u in (-105, 105):                                            # turning hubcaps
            cx = x - u * .95; q = -tt * speed / 32 * .95
            d.line([(cx - 12 * math.cos(q), 1236 - 34 + 12 * math.sin(q)), (cx + 12 * math.cos(q), 1236 - 34 - 12 * math.sin(q))], fill=INK, width=4)
        car_lights(img, hl, tl, .95)


def s_stakes(t, D):
    s = traffic_set(); img = s.render(t, D, move="pan_left", amount=.35)
    traffic(img, t)
    ST.stamp(img, "decknear", lambda L: _deck_near(L, ImageDraw.Draw(L), W))
    SV.keep_box([170, 540, 910, 790], 20)
    v = SV.count_to(t, .2, 1.1, 37)
    SV.counter(img, 540, 650, v, label="VEHICLES ON THE BRIDGE", size=120)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 2 the eyebar parts at the Ohio tower
T_SNAP = 0.85
PIN = (560, 860)


def _tower_close(img, d, w):
    x0 = 120; d.polygon([(x0 - 70, H), (x0 + 70, H), (x0 + 120, 380), (x0 - 20, 380)], fill=STEEL, outline=INK, width=8)
    for i in range(9):
        y0 = 1800 - i * 160; y1 = y0 - 160
        d.line([(x0 - 40, y0), (x0 + 90, y1)], fill=STEEL_D, width=10); d.line([(x0 + 90, y0), (x0 - 40, y1)], fill=STEEL_D, width=10)
    d.rectangle([x0 - 50, 330, x0 + 160, 400], fill=STEEL_L, outline=INK, width=8)


def eyebar(d, p0, p1, wd, col, eye_r, ink=8, crack=0.0):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0]); nx, ny = -math.sin(ang) * wd / 2, math.cos(ang) * wd / 2
    q = [(p0[0] + nx, p0[1] + ny), (p1[0] + nx, p1[1] + ny), (p1[0] - nx, p1[1] - ny), (p0[0] - nx, p0[1] - ny)]
    d.polygon(q, fill=col, outline=INK, width=ink)
    for p in (p0, p1):
        d.ellipse([p[0] - eye_r, p[1] - eye_r, p[0] + eye_r, p[1] + eye_r], fill=col, outline=INK, width=ink)
    d.line([(p0[0] + nx * .5, p0[1] + ny * .5), (p1[0] + nx * .5, p1[1] + ny * .5)], fill=mix(col, (255, 255, 255), .35), width=max(3, ink - 2))


def s_snap(t, D):
    lays = [(ST.sky("dusk", 6, .9), 0), (lambda q: ST.clouds(q, "dusk", 6, y0=200, y1=1300, n=8, speed=10), .15),
            (ST.layer("towerclose", _tower_close, tex=.1), .5)]
    s = ST.Set(lays, "dusk"); img = s.render(t, D, move="push", amount=.8)
    d = ImageDraw.Draw(img); a = t - T_SNAP
    up = (180, 420)
    eyebar(d, up, PIN, 78, STEEL, 66)                                    # the link up to the tower top (back bar)
    eyebar(d, (up[0] + 30, up[1] + 40), (PIN[0] + 10, PIN[1] + 40), 78, STEEL_D, 66)
    far = (1160, 1260)
    if a < 0:
        jig = 3 * math.sin(t * 60) * clamp((t - .4) / .4)
        eyebar(d, (PIN[0] + jig, PIN[1]), far, 78, STEEL_L, 70, crack=0)
        g = clamp((t - .25) / .55)                                       # the crack running through the eye
        cr = [(PIN[0] + 40, PIN[1] + 50), (PIN[0] + 56, PIN[1] + 62), (PIN[0] + 50, PIN[1] + 80)]
        n = int(g * 3)
        if n >= 1: d.line(cr[:n + 1] if n < 3 else cr, fill=(255, 70, 40), width=7)
        if g > 0: SV.glow(img, PIN[0] + 50, PIN[1] + 64, 90, (255, 80, 40), .6 * g); SV.emit_circle(PIN[0] + 50, PIN[1] + 64, 14)
    else:
        f = a; ox = 260 * f + 900 * f * f; oy = 300 * f + 1600 * f * f; rot = -40 * f
        def piece(L):
            q = ImageDraw.Draw(L); eyebar(q, (PIN[0] + 60, PIN[1] + 30), far, 78, STEEL_L, 40)
            q.polygon([(PIN[0] + 30, PIN[1] + 40), (PIN[0] + 80, PIN[1] + 10), (PIN[0] + 90, PIN[1] + 70)], fill=STEEL_L, outline=INK, width=6)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); piece(lay)
        lay = lay.rotate(rot, center=(PIN[0] + 60, PIN[1] + 30), resample=Image.BICUBIC)
        ST._paste(img, lay, int(ox), int(oy)); d = ImageDraw.Draw(img)
        d.arc([PIN[0] - 70, PIN[1] - 70, PIN[0] + 70, PIN[1] + 70], 120, 400, fill=INK, width=10)   # the broken eye left on the pin
        d.arc([PIN[0] - 70, PIN[1] - 70, PIN[0] + 70, PIN[1] + 70], 120, 400, fill=STEEL_L, width=4)
        FX.sparks(img, PIN[0] + 50, PIN[1] + 60, a, n=30, s=1.2)
        img = FX.impact_frame(img, a - .02, PIN[0] + 50, PIN[1] + 60, dur=.08) if a < .1 else img
        d = ImageDraw.Draw(img)
    d.ellipse([PIN[0] - 34, PIN[1] - 34, PIN[0] + 34, PIN[1] + 34], fill=STEEL_D, outline=INK, width=8)
    d.ellipse([PIN[0] - 14, PIN[1] - 14, PIN[0] + 14, PIN[1] + 14], fill=(70, 74, 84))
    lab(img, 540, 1160, "15 DEC 1967 · ABOUT 5 PM", 52, INK, t, .1)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 3 the towers topple
def s_topple(t, D):
    s = valley("dusk", 7); img = s.render(t, D, move="pan_right", amount=.4)
    a = .25 + t * .5
    P = bridge(img, a, sc=1.35, cx=720, t=t)
    splashes(img, a, P, s=1.35)
    FX.dust_burst(img, *P(TR, 1150), t - .3, s=.55, col="dust", seed=3, life=2.0)
    FX.debris(img, *P(TR, 700), t, n=20, s=1.0, ground=WATERLINE, kind="steel", seed=8)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 4 impact: the span hits the river; about a minute
T_HIT = 0.62
def s_impact(t, D):
    s = valley("dusk", 9, town=False); img = s.render(t, D, move="push", amount=1.0)
    a = .2 + t * .9
    P = bridge(img, a, sc=1.75, cx=560, t=t)
    h = t - T_HIT
    if h > 0:
        for j, x in enumerate((160, 420, 700, 940)):
            FX.splash(img, x, WATERLINE + 8, h - j * .07, s=1.1, seed=10 + j)
        r = random.Random(6); g = 1 - math.exp(-h * 4); bl = []
        for i in range(24):
            an = r.uniform(-2.9, -.25); sp = r.uniform(140, 520)
            bl.append((540 + math.cos(an) * sp * g * 1.6, WATERLINE - 20 + math.sin(an) * sp * g * .6 + 200 * h * h, r.uniform(40, 96) * (.5 + .5 * g) * clamp(2.4 - h)))
        bl = [b_ for b_ in bl if b_[2] > 4 and -100 < b_[1] < H + 100]
        if bl: FX.toon_cloud(img, bl, FX._tones(((140, 160, 180), (206, 222, 234), (250, 252, 255))), outline=6)
        FX.debris(img, 540, WATERLINE - 60, h, n=22, s=1.1, ground=WATERLINE + 30, kind="steel", seed=5)
    img = FX.impact_frame(img, h, 540, WATERLINE - 40)
    SV.timer_bar(img, "IN ABOUT A MINUTE", clamp(t / (D - .3)), y=380)
    SV.keep_box([60, 330, 1020, 430], 16)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 5 the toll: night on the river, 46 dead, 2 never found
def _wreck(L):
    d = ImageDraw.Draw(L)
    for x, top, lean in ((210, 980, -8), (870, 1020, 10)):               # the piers with stumps of the towers
        d.polygon([(x - 60, 1110), (x + 60, 1110), (x + 74, 1260), (x - 74, 1260)], fill=nt(CONC, .5), outline=INK, width=6)
        d.polygon([(x - 34, 1110), (x + 6, 1110), (x + lean - 4, top), (x + lean - 30, top + 20)], fill=nt(STEEL, .5), outline=INK, width=6)
    for x0, y0, x1, y1 in ((330, 1210, 470, 1060), (520, 1215, 660, 1120), (700, 1212, 760, 1000)):   # deck trusses out of the water
        d.polygon([(x0, y0), (x1, y1), (x1 + 30, y1 + 14), (x0 + 40, y0)], fill=nt(STEEL_D, .5), outline=INK, width=6)
        for k in range(4):
            u = k / 4; d.line([(lerp(x0, x1, u), lerp(y0, y1, u)), (lerp(x0, x1, u) + 30, lerp(y0, y1, u) + 30)], fill=nt(STEEL, .5), width=5)


def _boat(d, x, y, s=1.0):
    d.polygon([(x - 120 * s, y - 30 * s), (x + 130 * s, y - 30 * s), (x + 100 * s, y + 10 * s), (x - 100 * s, y + 10 * s)], fill=(60, 60, 70), outline=INK, width=5)
    d.rectangle([x - 50 * s, y - 80 * s, x + 30 * s, y - 30 * s], fill=(80, 80, 92), outline=INK, width=5)
    d.rectangle([x - 40 * s, y - 70 * s, x - 10 * s, y - 46 * s], fill=(255, 210, 130))


def s_toll(t, D):
    s = valley("night", 11); img = s.render(t, D, move="pan_right", amount=.3); dx, _ = pan(t, D, "pan_right", .3, .5)
    ST.stamp(img, "wreck", _wreck, int(dx), 0)
    d = ImageDraw.Draw(img); r = random.Random(3)
    for i in range(10):                                                  # floating debris
        x = (r.uniform(0, W) + t * 40) % (W + 100) - 50 + dx; y = WATERLINE + 30 + r.uniform(0, 120) + 6 * math.sin(t * 2 + i)
        d.polygon([(x - 24, y), (x + 30, y - 8), (x + 26, y + 8), (x - 20, y + 10)], fill=r.choice([(110, 80, 50), STEEL_D]), outline=INK, width=4)
    bx = 640 + 30 * t + dx; by = 1250 + 5 * math.sin(t * 2)
    _boat(d, bx, by, 1.0)
    ang = math.sin(t * 1.3) * .5
    ST.god_rays(img, (bx + 40, by - 70), (bx - 300 + 200 * ang, by + 30), (255, 240, 200), n=4, a=40, spread=.25, t=t)
    SV.glow(img, bx + 40, by - 70, 70, (255, 240, 200), .9); SV.emit_circle(bx + 40, by - 70, 14)
    ST.crowd(img, -20, 330, 1250, 9, 330, seed=4, t=t, col=(16, 18, 28), rim=(150, 170, 220), react=.2)
    SV.keep_box([170, 470, 910, 720], 20)
    v = SV.count_to(t, .2, 1.1, 46)
    SV.counter(img, 540, 580, v, label="PEOPLE DIED", size=130)
    lab(img, 540, 830, "2 NEVER FOUND", 60, SV.RED, t, 1.93)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 6 twist: the real cause wasn't the traffic
def s_twist(t, D):
    s = traffic_set(); img = s.render(min(t, .1), D, move="pan_left", amount=.35)
    traffic(img, t, freeze_at=.1)
    ST.stamp(img, "decknear", lambda L: _deck_near(L, ImageDraw.Draw(L), W))
    if t > .1: img = SV.freeze(img, clamp((t - .1) / .2) * .55)
    if t > .15:
        g = ease(clamp((t - .15) / .25)); d = ImageDraw.Draw(img)
        for (a0, b0), (a1, b1) in (((180, 940), (900, 1260)), ((900, 940), (180, 1260))):
            d.line([(a0, b0), (lerp(a0, a1, g), lerp(b0, b1, g))], fill=SV.RED, width=26)
        lab(img, 540, 760, "NOT THE TRAFFIC", 66, SV.RED, t, .25)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 7 it was one steel bar: eyebar 330
def s_bar(t, D):
    s = valley("dusk", 2); img = s.render(t, D, move="push", amount=.5)
    pul = .5 + .5 * math.sin(t * 9)
    P = bridge(img, None, sc=1.0, hilite=0.0)
    bp = ST.cached("barbp", lambda: SV.blueprint(img, .3))
    img = Image.blend(img, bp, clamp(t / .25) * .85)
    P = bridge(Image.new("RGBA", (W, H)), None)                      # coordinates only
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    p0 = P(TR, TOP); u = 1 / 7; p1 = P(lerp(TR, 1410, u), side_y(lerp(TR, 1410, u), TR))
    for s_ in (-7, 7): d.line([(p0[0], p0[1] + s_), (p1[0], p1[1] + s_)], fill=(255, 70, 40), width=12)
    img.alpha_composite(lay)
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    SV.glow(img, mx, my, 150, (255, 70, 40), .5 + .5 * pul); SV.emit_circle(mx, my, 30)
    SV.callout(img, mx, my, 640, 760, "ONE STEEL BAR", clamp((t - .4) / .3), col=(255, 110, 80))
    lab(img, 540, 1080, "EYEBAR 330", 64, SV.RED, t, 1.0)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 8 a crack a tenth of an inch deep
def s_crack(t, D):
    lays = [(ST.sky("dusk", 3, .9), 0), (lambda q: ST.clouds(q, "dusk", 3, y0=200, y1=1300, n=8, speed=8), .15)]
    s = ST.Set(lays, "dusk"); img = s.render(t, D, move="push")
    z = 1 + .06 * ease(t / D); cx, cy = 470, 920
    d = ImageDraw.Draw(img)
    R0, R1 = 300 * z, 120 * z
    ang = math.radians(35)
    ex, ey = cx + math.cos(ang) * 900, cy + math.sin(ang) * 900
    nx, ny = -math.sin(ang) * 170 * z, math.cos(ang) * 170 * z
    d.polygon([(cx + nx, cy + ny), (ex + nx, ey + ny), (ex - nx, ey - ny), (cx - nx, cy - ny)], fill=STEEL, outline=INK, width=10)
    d.ellipse([cx - R0, cy - R0, cx + R0, cy + R0], fill=STEEL, outline=INK, width=10)
    d.ellipse([cx - R0 + 30, cy - R0 + 30, cx + R0 - 60, cy + R0 - 60], outline=STEEL_L, width=8)
    d.ellipse([cx - R1 - 14, cy - R1 - 14, cx + R1 + 14, cy + R1 + 14], fill=STEEL_D, outline=INK, width=8)   # the pin
    d.ellipse([cx - R1 + 30, cy - R1 + 30, cx + R1 - 30, cy + R1 - 30], fill=(96, 102, 116), outline=INK, width=6)
    r = random.Random(4)
    for _ in range(26):                                                   # corrosion pits
        an = r.uniform(0, 6.28); rr = r.uniform(R1 + 30, R0 - 20); q = r.uniform(4, 10)
        x, y = cx + math.cos(an) * rr, cy + math.sin(an) * rr; d.ellipse([x - q, y - q, x + q, y + q], fill=RUST)
    an = math.radians(100); g = clamp((t - .2) / .7)                    # the crack in the lower limb of the eye
    c0 = (cx + math.cos(an) * (R1 + 14), cy + math.sin(an) * (R1 + 14)); c1 = (cx + math.cos(an + .03) * (R1 + 14 + 14 * z * g), cy + math.sin(an + .03) * (R1 + 14 + 14 * z * g))
    d.line([c0, c1], fill=(255, 60, 40), width=6)
    SV.glow(img, c0[0], c0[1] + 10, 60, (255, 70, 40), .7); SV.emit_circle(c0[0], c0[1] + 10, 10)
    # the magnifier
    mxp, myp, mr = 790, 620, 210
    gg = ease(clamp((t - .4) / .35))
    if gg > 0:
        d.line([(c0[0] + 10, c0[1] + 10), (mxp - mr * .7, myp + mr * .7)], fill=INK, width=8)
        lens = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(lens)
        q.ellipse([mxp - mr, myp - mr, mxp + mr, myp + mr], fill=STEEL)
        q.pieslice([mxp - 900, myp + 40 - 900, mxp + 900, myp + 40 + 900], 180, 360, fill=STEEL_D)
        q.rectangle([mxp - mr, myp + 40, mxp + mr, myp + mr], fill=STEEL)
        q.line([(mxp - mr, myp + 40), (mxp + mr, myp + 40)], fill=INK, width=8)
        cl = 150 * clamp((t - .5) / .6)
        q.polygon([(mxp - 6, myp + 40), (mxp + 6, myp + 40), (mxp + 2, myp + 40 + cl), (mxp - 2, myp + 40 + cl)], fill=(255, 60, 40), outline=INK, width=3)
        for xx in (mxp - 70, mxp + 70):                                  # caliper jaws
            q.rectangle([xx - 8, myp + 40, xx + 8, myp + 40 + 150], fill=(250, 210, 60), outline=INK, width=4)
        q.line([(mxp - 70, myp + 190), (mxp + 70, myp + 190)], fill=INK, width=5)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([mxp - mr, myp - mr, mxp + mr, myp + mr], fill=int(255 * gg))
        lens.putalpha(ImageChops_mul(lens.getchannel("A"), m)); img.alpha_composite(lens)
        d = ImageDraw.Draw(img); d.ellipse([mxp - mr, myp - mr, mxp + mr, myp + mr], outline=INK, width=14)
        d.ellipse([mxp - mr + 8, myp - mr + 8, mxp + mr - 8, myp + mr - 8], outline=(230, 236, 244), width=5)
        SV.emit_circle(c0[0], c0[1] + 10, 10)
    lab(img, 540, 1140, "0.1 INCH DEEP", 72, SV.RED, t, .9)
    return ST.grade(img, "dusk")


def ImageChops_mul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)


# ------------------------------------------------------------------ 9 X-ray: two bars per link, no backup
T_B1, T_B2 = 1.15, 2.2
def s_link(t, D):
    def mk():
        base = valley("dusk", 5).render(0.0, D, move="push", amount=.4); bridge(base, None); return SV.blueprint(base, .2)
    img = ST.cached("linkbp", mk).copy()
    pnl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(pnl).rounded_rectangle([0, 740, W, 1240], radius=30, fill=(8, 18, 36, 215))
    img.alpha_composite(pnl); d = ImageDraw.Draw(img)
    ys = (870, 1120); xa, xb = 120, 960
    for k, y in enumerate(ys):
        tb = T_B1 if k == 0 else T_B2; a = t - tb
        col = (200, 230, 255)
        if k == 1 and t > T_B1: col = mix(col, (255, 70, 40), clamp((t - T_B1) / .3))
        if a < 0:
            eyebar(d, (xa, y), (xb, y), 92, col, 84, ink=8)
        else:
            g = ease(clamp(a / .35)) * 70
            eyebar(d, (xa - g, y + g * .3), (500 - g, y + g * .3), 92, col, 84, ink=8)
            eyebar(d, (560 + g, y - g * .3), (xb + g, y - g * .3), 92, col, 84, ink=8)
            FX.sparks(img, 530, y, a, n=24, s=1.0); d = ImageDraw.Draw(img)
        for x in (xa, xb):
            d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=(40, 60, 90), outline=INK, width=6)
    # the load flowing through the bars: both, then all of it in one, then none
    r = random.Random(2)
    for k, y in enumerate(ys):
        on = (t < T_B1) if k == 0 else (t < T_B2)
        if not on: continue
        n = 6 if (k == 0 or t < T_B1) else 12
        for i in range(n):
            u = ((t * (.6 if n == 6 else 1.1) + i / n) % 1); x = lerp(xb - 60, xa + 60, u)
            c = (255, 220, 90) if n == 6 else (255, 90, 60)
            d.polygon([(x - 34, y), (x + 4, y - 22), (x + 4, y - 9), (x + 30, y - 9), (x + 30, y + 9), (x + 4, y + 9), (x + 4, y + 22)], fill=c, outline=INK, width=4)
    lab(img, 540, 560, "2 BARS PER LINK", 66, INK, t, .1)
    lab(img, 540, 700, "NO BACKUP", 74, SV.RED, t, 2.23)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 10 the crack hid where no inspector could see
JOINT = (770, 700)


def _catwalk(img, d, w):
    d.rectangle([0, 1238, w, 1268], fill=STEEL_D, outline=INK, width=5)
    d.rectangle([0, 1268, w, 1300], fill=STEEL, outline=INK, width=4)
    for x in range(0, w, 110): d.line([(x, 1300), (x + 55, 1420), (x + 110, 1300)], fill=STEEL_D, width=12)
    d.rectangle([0, 1414, w, 1430], fill=STEEL, outline=INK, width=4)


def s_hidden(t, D):
    lays = [(ST.sky("dusk", 8, .8), 0), (lambda q: ST.clouds(q, "dusk", 8, y0=200, y1=1100, n=7, speed=7), .12),
            (ST.ridge(1180, 90, nt((96, 86, 96), .3), 8, trees=30, tree_col=(50, 52, 60)), .25),
            (ST.layer("catwalk", _catwalk, tex=.08), .9)]
    s = ST.Set(lays, "dusk"); img = s.render(t, D, move="pan_right", amount=.25); dx, _ = pan(t, D, "pan_right", .25, .6)
    d = ImageDraw.Draw(img); jx, jy = JOINT[0] + dx * .5, JOINT[1]
    eyebar(d, (jx - 520, jy - 330), (jx, jy), 70, STEEL, 64, ink=8)
    eyebar(d, (jx, jy), (jx + 520, jy + 300), 70, STEEL, 64, ink=8)
    d.rectangle([jx - 18, jy, jx + 18, 1240], fill=STEEL, outline=INK, width=6)         # a hanger down to the deck
    d.ellipse([jx - 92, jy - 92, jx + 92, jy + 92], fill=STEEL_L, outline=INK, width=10)  # the cap nut covering the joint
    for i in range(6):
        an = i * math.pi / 3; d.ellipse([jx + math.cos(an) * 64 - 9, jy + math.sin(an) * 64 - 9, jx + math.cos(an) * 64 + 9, jy + math.sin(an) * 64 + 9], fill=STEEL_D, outline=INK, width=3)
    E = ST.look("official", seed=6, head="hat", shirt=(90, 84, 72), trousers=(60, 58, 56), coat=True)
    ST.person(img, 300 + dx * .9, 1240, 460, E, pose=ST.act(t, [(0, "stand"), (.3, "point")]), facing=1, t=t, expression="neutral", light=(1, -1))
    hx, hy = 300 + dx * .9 + 150, 1240 - 460 * .66
    if t > .35:
        ST.god_rays(img, (hx, hy), (jx, jy), (255, 244, 200), n=4, a=36, spread=.18, t=t)
        SV.glow(img, hx, hy, 50, (255, 244, 200), .9); SV.emit_circle(hx, hy, 10)
    g = ease(clamp((t - .8) / .35))                                        # X-ray circle: the crack inside, behind the cap
    if g > 0:
        mr = 150 * g
        q = Image.new("RGBA", (W, H), (0, 0, 0, 0)); qd = ImageDraw.Draw(q)
        qd.ellipse([jx - mr, jy - mr, jx + mr, jy + mr], fill=(16, 40, 70, 235), outline=SV.CYAN, width=8)
        qd.ellipse([jx - 70 * g, jy - 70 * g, jx + 70 * g, jy + 70 * g], outline=SV.CYAN, width=6)
        qd.ellipse([jx - 30 * g, jy - 30 * g, jx + 30 * g, jy + 30 * g], outline=SV.CYAN, width=5)
        qd.line([(jx + 10 * g, jy + 30 * g), (jx + 18 * g, jy + 70 * g)], fill=(255, 70, 40), width=8)
        img.alpha_composite(q)
        SV.callout(img, jx + 16, jy + 52, 660, 420, "HIDDEN IN THE JOINT", clamp((t - 1.0) / .3), col=(255, 110, 80))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 11 aftermath: the broken eyebar on the bank
def _bank(img, d, w):
    d.polygon([(0, 1150), (w, 1120), (w, H), (0, H)], fill=(112, 94, 74), outline=INK, width=6)
    r = random.Random(7)
    for _ in range(60):
        x = r.uniform(0, w); y = r.uniform(1170, 1800); q = r.uniform(10, 30)
        d.ellipse([x - q, y - q * .4, x + q, y + q * .4], fill=r.choice([(96, 80, 62), (130, 110, 86)]))


def _barge(L):
    d = ImageDraw.Draw(L)
    d.polygon([(560, 1150), (1020, 1150), (990, 1185), (590, 1185)], fill=(70, 70, 80), outline=INK, width=5)
    d.line([(700, 1150), (900, 700)], fill=(200, 160, 50), width=16); d.line([(700, 1150), (900, 700)], fill=INK, width=4)
    d.line([(900, 700), (930, 1060)], fill=INK, width=4)
    d.rectangle([640, 1100, 740, 1150], fill=(200, 160, 50), outline=INK, width=4)


def _broken_bar(L):
    d = ImageDraw.Draw(L); c = mix(STEEL, RUST, .35)
    eyebar(d, (180, 1170), (760, 1215), 74, c, 0, ink=8)
    d.ellipse([90, 1100, 270, 1250], fill=c, outline=INK, width=8)
    d.ellipse([140, 1135, 220, 1215], fill=(112, 94, 74), outline=INK, width=6)
    d.polygon([(740, 1176), (800, 1170), (780, 1200), (812, 1230), (750, 1254)], fill=c, outline=INK, width=8)   # the broken end
    d.polygon([(106, 1200), (96, 1232), (140, 1238)], fill=(112, 94, 74))                                       # the missing lower limb
    d.line([(100, 1196), (124, 1220)], fill=(255, 70, 40), width=5)


def s_after(t, D):
    lays = [(ST.sky("dawn", 12, .58), 0), (lambda q: ST.clouds(q, "dawn", 12, y0=200, y1=800, n=6, speed=5), .1),
            (ST.ridge(1040, 120, (130, 110, 120), 15, rough=.8), .2), (ST.sea_set("dawn", 12, horizon=1120).layers[3][0], .4),
            (ST.layer("bank", _bank, tex=.14), .7)]
    s = ST.Set(lays, "dawn"); img = s.render(t, D, move="push", amount=.8); _, o = pan(t, D, "push", .8, .6)
    ST.stamp(img, "barge", _barge, 0, int(o * .4))
    ST.stamp(img, "brokenbar", _broken_bar, 0, int(o))
    SV.helmet(img, 880, 1250 + o, 1.2, col=(240, 196, 40), t=t)
    ST.god_rays(img, (980, 220), (500, 1100), (255, 220, 170), n=6, a=28, t=t)
    ST.dust(img, t, n=40, col=(255, 236, 200))
    SV.callout(img, 120, 1210 + o, 300, 900, "EYEBAR 330", clamp((t - .3) / .3))
    lab(img, 540, 520, "THE FIRST NATIONAL", 58, INK, t, .5)
    lab(img, 540, 610, "BRIDGE INSPECTIONS", 58, SV.RED, t, .7)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ the drawn ending, if no real photo
def s_end(t, D):
    lays = [(ST.sky("dawn", 12, .58), 0), (lambda q: ST.clouds(q, "dawn", 12, y0=200, y1=800, n=6, speed=5), .1),
            (ST.ridge(1040, 120, (130, 110, 120), 15, rough=.8), .2), (ST.sea_set("dawn", 12, horizon=1120).layers[3][0], .4),
            (ST.layer("bank", _bank, tex=.14), .7)]
    s = ST.Set(lays, "dawn"); img = s.render(t + 2.0, D + 2.0, move="push", amount=.8); _, o = pan(t + 2.0, D + 2.0, "push", .8, .6)
    ST.stamp(img, "barge", _barge, 0, int(o * .4))
    ST.stamp(img, "brokenbar", _broken_bar, 0, int(o))
    SV.helmet(img, 880, 1250 + o, 1.2, col=(240, 196, 40), t=t)
    ST.god_rays(img, (980, 220), (500, 1100), (255, 220, 170), n=6, a=28, t=t)
    g = ease(clamp((t - .2) / .5))
    if g > 0:
        img = Image.blend(img, Image.new("RGBA", (W, H), (10, 10, 16, 255)), .35 * g)
        SV.keep_box([140, 440, 940, 860], 24); d = ImageDraw.Draw(img)
        d.rounded_rectangle([140, 440, 940, 860], radius=24, fill=(20, 18, 24), outline=(230, 220, 200), width=4)
        for k, (txt, sz, col) in enumerate((("In memory of", 46, (230, 220, 200)), ("the 46 people", 72, (255, 255, 255)), ("who lost their lives", 46, (230, 220, 200)), ("Point Pleasant, WV · 15 December 1967", 32, (200, 190, 170)))):
            d.text((540, 520 + k * 95 + (10 if k == 3 else 0)), txt, font=SV.F(SV.BLACK, sz), fill=col + (int(255 * g),), anchor="mm")
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ real photo insert
CLIP = None
INSERT_CREDIT = "Postcard via DPLA / Wikimedia Commons / no known restrictions"
INSERT_LABEL = "THE REAL BRIDGE"
def s_real(t, D):
    global CLIP
    if CLIP is None: CLIP = FT.load_photo("photos/insert.jpg")
    return FT.real_insert(t, D, CLIP, INSERT_CREDIT, INSERT_LABEL)
