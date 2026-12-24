"""The Tangiwai rail disaster (Christmas Eve 1953), North Island, New Zealand: scene functions.
The Wellington-Auckland night express (KA-class steam locomotive) reaches the Whangaehu River bridge after a lahar
from Mount Ruapehu's Crater Lake has torn out a pier; a passing driver runs down the track waving a torch; the train
brakes too late; the engine and six carriages go into the river; 151 died; the twist (the crater lake's wall of ash
and ice collapsed, a torrent of mud took out a pier minutes before the train); twenty were never found."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import mapkit as MK
from severity import W, H, INK, ease, clamp, lerp, mix

PAD = 240
MUD = ((62, 50, 38), (104, 86, 64), (150, 130, 100))          # the lahar: deep, body, light
MUD_FOAM = ((150, 140, 124), (196, 186, 168), (232, 226, 212))
CONC, CONC_D = (150, 146, 138), (104, 100, 96)
GIRDER, GIRDER_D, GIRDER_L = (70, 74, 82), (44, 46, 52), (112, 118, 128)
LOCO, LOCO_D, LOCO_L = (84, 90, 106), (54, 58, 70), (150, 158, 178)
CAR, CAR_D, CAR_L = (118, 52, 40), (80, 34, 28), (160, 86, 66)     # NZR red carriages
WIN = (255, 214, 120)
NIGHT_RIM = (150, 170, 220)


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


def lab(img, x, y, text, size, bg, t, t0):
    if t <= t0: return
    d = ImageDraw.Draw(img); w = min(d.textlength(text, font=SV.F(SV.BLACK, size)) / 2 + 30, 480)
    SV.keep_box([x - w, y - size * 0.75, x + w, y + size * 0.75], 14)
    SV._label(img, x, y, text, size=size, bg=bg, p=pop(t, t0))


def pan(t, D, move, amount, depth):
    p = ease(t / max(D, 0.01))
    dx = {"pan_right": -1, "pan_left": 1}.get(move, 0) * (p - 0.5) * 2 * PAD * 0.8 * amount
    return dx * depth


# ------------------------------------------------------------------ the volcanic plateau at night
def _ruapehu(img, d, w, big=False):
    """Mount Ruapehu: a broad snow-capped volcano with a flat, notched summit."""
    cx = w * 0.62; base = 1060 if not big else 1480
    sc = 1.0 if not big else 2.3
    top = base - 420 * sc
    pts = [(cx - 900 * sc, base), (cx - 520 * sc, base - 150 * sc), (cx - 260 * sc, base - 330 * sc), (cx - 120 * sc, top),
           (cx - 40 * sc, top + 18 * sc), (cx + 30 * sc, top + 6 * sc), (cx + 130 * sc, top + 10 * sc),
           (cx + 300 * sc, base - 300 * sc), (cx + 560 * sc, base - 120 * sc), (cx + 900 * sc, base)]
    d.polygon(pts, fill=(44, 50, 74), outline=INK, width=6)
    snow = [(cx - 330 * sc, base - 270 * sc), (cx - 260 * sc, base - 330 * sc), (cx - 120 * sc, top), (cx - 40 * sc, top + 18 * sc),
            (cx + 30 * sc, top + 6 * sc), (cx + 130 * sc, top + 10 * sc), (cx + 300 * sc, base - 300 * sc), (cx + 380 * sc, base - 250 * sc)]
    r = random.Random(4); jag = []
    for i in range(14):
        u = i / 13; jag.append((lerp(cx + 380 * sc, cx - 330 * sc, u), base - 250 * sc - r.uniform(0, 60) * sc - 20 * sc * math.sin(u * 9)))
    d.polygon(snow + jag, fill=(196, 206, 228), outline=INK, width=5)
    for i in range(7):                                                  # gullies in the snow
        x0 = cx - 200 * sc + i * 70 * sc
        d.line([(x0, top + 60 * sc), (x0 - 30 * sc + i * 8 * sc, base - 260 * sc)], fill=(150, 160, 190), width=max(3, int(4 * sc)))


def _plateau(img, d, w):
    r = random.Random(9)
    d.polygon([(0, 1090), (w * .3, 1070), (w * .7, 1086), (w, 1072), (w, H), (0, H)], fill=(40, 40, 46), outline=INK, width=5)
    for _ in range(90):                                                 # tussock
        x = r.uniform(0, w); y = r.uniform(1090, 1160)
        for k in range(5):
            d.line([(x, y), (x + r.uniform(-14, 14), y - r.uniform(10, 26))], fill=(70, 66, 56), width=3)


def _stars(img, d, w):
    r = random.Random(2)
    for _ in range(140):
        x = r.uniform(0, w); y = r.uniform(80, 760); q = r.choice([1.5, 2, 2, 3])
        d.ellipse([x - q, y - q, x + q, y + q], fill=(230, 236, 255))


_SC = {}
def night_set(seed=1, mountain=True):
    if (seed, mountain) in _SC: return _SC[(seed, mountain)]
    lays = [(ST.sky("night", seed, .62), 0), (ST.layer(("stars", seed), _stars, tex=0), .02),
            (lambda q: ST.clouds(q, "night", seed, y0=180, y1=640, n=5, speed=5), .06)]
    if mountain: lays.append((ST.layer(("ruapehu", seed), _ruapehu, tex=.1), .1))
    lays.append((ST.layer(("plateau", seed), _plateau, tex=.12), .3))
    _SC[(seed, mountain)] = ST.Set(lays, "night")
    return _SC[(seed, mountain)]


# ------------------------------------------------------------------ the train (side view sprites, facing right)
L_LOCO, L_TEND, L_CAR = 300, 150, 236
GAPV = 12


def _wheel(d, x, y, r, col=(60, 60, 66), ang=0.0, w=5):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=INK, width=w)
    for k in range(6):
        a = ang + k * math.pi / 3
        d.line([(x, y), (x + math.cos(a) * r * .8, y + math.sin(a) * r * .8)], fill=INK, width=max(2, w - 2))
    d.ellipse([x - r * .25, y - r * .25, x + r * .25, y + r * .25], fill=(120, 120, 126), outline=INK, width=max(2, w - 2))


def draw_loco(d, x, y, s=1.0, ang=0.0):
    """KA-class 4-8-4 steam locomotive, rear at x, rails at y, facing right, s=1 -> 300 px long."""
    X = lambda u: x + u * s; Y = lambda v: y - v * s; w = max(2, int(5 * s))
    d.rectangle([X(4), Y(40), X(296), Y(26)], fill=LOCO_D, outline=INK, width=w)            # frame
    d.rounded_rectangle([X(70), Y(136), X(282), Y(40)], radius=int(40 * s), fill=LOCO, outline=INK, width=w)   # boiler
    d.line([(X(80), Y(122)), (X(276), Y(122))], fill=LOCO_L, width=max(2, int(4 * s)))
    d.rectangle([X(250), Y(140), X(290), Y(40)], fill=LOCO_D, outline=INK, width=w)          # smokebox
    d.rectangle([X(258), Y(168), X(276), Y(136)], fill=LOCO_D, outline=INK, width=w)         # chimney
    d.rounded_rectangle([X(170), Y(160), X(206), Y(132)], radius=int(10 * s), fill=LOCO, outline=INK, width=w)  # dome
    d.rectangle([X(4), Y(176), X(78), Y(40)], fill=LOCO, outline=INK, width=w)               # cab
    d.rectangle([X(-2), Y(184), X(84), Y(174)], fill=LOCO_D, outline=INK, width=w)           # cab roof
    d.rectangle([X(20), Y(156), X(58), Y(118)], fill=(255, 170, 80), outline=INK, width=max(2, int(4 * s)))   # firelit cab window
    d.polygon([(X(290), Y(40)), (X(318), Y(8)), (X(290), Y(8))], fill=LOCO_D, outline=INK, width=w)            # cowcatcher
    d.ellipse([X(282), Y(128), X(300), Y(110)], fill=(255, 240, 200), outline=INK, width=max(2, int(3 * s)))   # headlamp
    for u in (118, 158, 198, 238):
        _wheel(d, X(u), Y(22), 22 * s, ang=ang, w=w)
    for u in (268, 286): _wheel(d, X(u), Y(12), 11 * s, ang=ang, w=max(2, w - 1))
    for u in (24, 50): _wheel(d, X(u), Y(12), 12 * s, ang=ang, w=max(2, w - 1))
    cx = X(118) + math.cos(ang) * 10 * s; cy = Y(22) + math.sin(ang) * 10 * s              # coupling rod
    d.line([(cx, cy), (cx + 120 * s, cy)], fill=(170, 170, 176), width=max(3, int(7 * s)))
    return (X(291), Y(119))


def draw_tender(d, x, y, s=1.0, ang=0.0):
    X = lambda u: x + u * s; Y = lambda v: y - v * s; w = max(2, int(5 * s))
    d.rectangle([X(4), Y(140), X(146), Y(32)], fill=LOCO, outline=INK, width=w)
    d.line([(X(10), Y(124)), (X(140), Y(124))], fill=LOCO_L, width=max(2, int(4 * s)))
    d.rectangle([X(0), Y(36), X(150), Y(24)], fill=LOCO_D, outline=INK, width=w)
    for u in (24, 56, 94, 126): _wheel(d, X(u), Y(13), 13 * s, ang=ang, w=max(2, w - 1))


def draw_car(d, x, y, s=1.0, lit=1.0, seed=0, ang=0.0):
    X = lambda u: x + u * s; Y = lambda v: y - v * s; w = max(2, int(5 * s))
    d.rounded_rectangle([X(4), Y(150), X(232), Y(30)], radius=int(10 * s), fill=CAR, outline=INK, width=w)
    d.polygon([(X(0), Y(150)), (X(20), Y(164)), (X(216), Y(164)), (X(236), Y(150))], fill=(60, 58, 60), outline=INK, width=w)   # roof
    d.line([(X(8), Y(56)), (X(228), Y(56))], fill=CAR_D, width=max(2, int(6 * s)))
    d.line([(X(8), Y(140)), (X(228), Y(140))], fill=CAR_L, width=max(2, int(3 * s)))
    wc = mix(CAR_D, WIN, lit)
    for k in range(7):
        x0 = 20 + k * 30
        d.rectangle([X(x0), Y(128), X(x0 + 20), Y(80)], fill=wc, outline=INK, width=max(2, int(3 * s)))
    d.rectangle([X(0), Y(34), X(236), Y(26)], fill=CAR_D, outline=INK, width=max(2, int(3 * s)))
    for u in (30, 58, 178, 206): _wheel(d, X(u), Y(13), 13 * s, ang=ang, w=max(2, w - 1))


VEH = [("loco", L_LOCO), ("tender", L_TEND)] + [(f"car{i}", L_CAR) for i in range(8)]
OFFS = []
_o = 0
for _n, _L in VEH: OFFS.append(_o); _o += _L + GAPV


def _vsprite(name, s, lit=1.0, ang=0.0):
    """One vehicle drawn on its own transparent image (rear at local x=20, rails at local y = h-20)."""
    L = dict(VEH)[name]
    w_, h_ = int((L + 60) * s), int(230 * s)
    key = ("veh", name, round(s, 3), round(lit, 2), int(ang * 4) % 24)
    return ST.cached(key, lambda: _vdraw(name, s, lit, ang, w_, h_)), int(20 * s), int(h_ - 20 * s)


def _vdraw(name, s, lit, ang, w_, h_):
    im = Image.new("RGBA", (w_, h_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x, y = 20 * s, h_ - 20 * s
    a = (int(ang * 4) % 24) / 4
    if name == "loco": draw_loco(d, x, y, s, a)
    elif name == "tender": draw_tender(d, x, y, s, a)
    else: draw_car(d, x, y, s, lit, int(name[3:]), a)
    return im


def place_vehicle(img, name, rear, theta, s, lit=1.0, ang=0.0):
    """Paste a vehicle with its rear-rail point at screen `rear`, pitched down by theta degrees (nose down)."""
    spr, ax, ay = _vsprite(name, s, lit, ang)
    if abs(theta) < 0.3:
        ST._paste(img, spr, int(rear[0] - ax), int(rear[1] - ay)); return
    # pad first so the nose isn't clipped by the rotation
    big = Image.new("RGBA", (spr.width * 2, spr.height * 3), (0, 0, 0, 0)); big.paste(spr, (spr.width // 2, spr.height))
    cx, cy = ax + spr.width // 2, ay + spr.height
    rot = big.rotate(-theta, center=(cx, cy), resample=Image.BICUBIC)
    ST._paste(img, rot, int(rear[0] - cx), int(rear[1] - cy))


# ------------------------------------------------------------------ the bridge (side view): piers, girders, river
PIERS = [-810, -540, -270, 0, 270, 540, 810]
GX = -270                                       # the edge: the top of pier 3, where the track ends
DECK_D = 60                                     # girder depth (world)
WY = 250                                        # the torrent's surface (world, below the rails)


class Cam:
    def __init__(self, sc=1.0, cx=0.0, ry=900, ox=0.0):
        self.sc, self.cx, self.ry, self.ox = sc, cx, ry, ox
    def P(self, x, y): return ((x - self.cx) * self.sc + 540 + self.ox, y * self.sc + self.ry)


def bridge(img, C, gone=True, t=0.0):
    """Piers and girder spans; gone=True: pier 4 torn out and the two spans beside it dropped into the torrent."""
    d = ImageDraw.Draw(img); P = C.P; sc = C.sc; lw = max(3, int(5 * sc))
    for x in PIERS:
        if gone and x == 0: continue
        q = [P(x - 26, DECK_D), P(x + 26, DECK_D), P(x + 36, WY + 60), P(x - 36, WY + 60)]
        d.polygon(q, fill=CONC, outline=INK, width=lw)
        d.line([P(x - 8, DECK_D + 10), P(x - 12, WY + 40)], fill=mix(CONC, (255, 255, 255), .25), width=max(2, int(4 * sc)))
    spans = [(PIERS[i], PIERS[i + 1]) for i in range(len(PIERS) - 1)]
    for (a, b) in spans:
        if gone and (a == 0 or b == 0):
            # the dropped span: hinged at its standing pier, its free end in the torrent
            hinge = a if b == 0 else b; tip = 0 + (-40 if b == 0 else 40)
            ang = math.atan2(WY + 70 - 0, tip - hinge)
            L = math.hypot(tip - hinge, WY + 70)
            def R(u, v): return P(hinge + math.cos(ang) * u - math.sin(ang) * v * (1 if b == 0 else -1), math.sin(ang) * u + math.cos(ang) * v * (1 if b == 0 else -1))
            ux = 1 if b == 0 else -1
            pts = [P(hinge, 0), P(hinge + ux * 0, DECK_D), P(tip, WY + 70 + DECK_D * .6), P(tip, WY + 70)]
            d.polygon(pts, fill=GIRDER, outline=INK, width=lw)
            d.line([P(hinge, -10), P(tip, WY + 60)], fill=(150, 150, 156), width=max(2, int(4 * sc)))   # the rail, bent down
            continue
        d.rectangle([*P(a, 0), *P(b, DECK_D)], fill=GIRDER, outline=INK, width=lw)
        for k in range(1, 6):
            xx = lerp(a, b, k / 6); d.line([P(xx, 6), P(xx, DECK_D - 6)], fill=GIRDER_D, width=max(2, int(4 * sc)))
        d.line([P(a, 10), P(b, 10)], fill=GIRDER_L, width=max(2, int(3 * sc)))
        d.rectangle([*P(a, -12), *P(b, -2)], fill=(84, 66, 50), outline=INK, width=max(2, int(3 * sc)))   # sleepers
        d.line([P(a, -14), P(b, -14)], fill=(170, 170, 176), width=max(2, int(5 * sc)))                     # the rail


def banks(img, C):
    d = ImageDraw.Draw(img); P = C.P; lw = max(3, int(5 * C.sc))
    xl = PIERS[0] - 200
    d.polygon([P(xl - 2000, 0), P(xl, 0), P(xl + 160, WY + 80), P(xl - 2000, WY + 80)], fill=(54, 50, 46), outline=INK, width=lw)
    d.rectangle([*P(xl - 2000, -12), *P(xl, -2)], fill=(84, 66, 50))
    d.line([P(xl - 2000, -14), P(PIERS[0], -14)], fill=(170, 170, 176), width=max(2, int(5 * C.sc)))
    xr = PIERS[-1] + 200
    d.polygon([P(xr + 2000, 0), P(xr, 0), P(xr - 160, WY + 80), P(xr + 2000, WY + 80)], fill=(54, 50, 46), outline=INK, width=lw)


def torrent(img, C, t, rough=1.0, top=None):
    """The lahar: a churning brown torrent from the water line down, streaks racing past, foam at the piers."""
    P = C.P; y0 = P(0, WY)[1] if top is None else top
    d = ImageDraw.Draw(img); r = random.Random(5)
    pts = [(x, y0 + 10 * rough * math.sin(x / 60 + t * 6) + 6 * math.sin(x / 23 - t * 9)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=MUD[1], outline=INK, width=5)
    d.rectangle([0, y0 + 120, W, H], fill=MUD[0])
    for i in range(46):                                                # flow streaks (towards the camera = sideways drift)
        yy = y0 + 20 + r.uniform(0, H - y0); L = r.uniform(60, 160)
        xx = (r.uniform(0, W + 300) - t * r.uniform(220, 420) * rough) % (W + 300) - 150
        d.line([(xx, yy), (xx + L, yy + 4)], fill=MUD[2] if yy < y0 + 160 else MUD[1], width=r.choice([4, 6, 8]))
    for x in PIERS:
        px, py = P(x, WY)
        if -60 < px < W + 60:
            bl = [(px + r.uniform(-50, 50) * C.sc, py + r.uniform(-6, 10) + 6 * math.sin(t * 9 + k), r.uniform(18, 34) * C.sc) for k in range(7)]
            FX.toon_cloud(img, bl, MUD_FOAM, outline=4)


def headlight(img, pt, length=520, a=1.0, t=0.0):
    ST.god_rays(img, pt, (pt[0] + length, pt[1] + 80), (255, 240, 190), n=4, a=int(36 * a), spread=.18, t=t)
    SV.glow(img, pt[0], pt[1], 60, (255, 236, 180), .9 * a); SV.emit_circle(pt[0], pt[1], 10, 128)


def train(img, C, F, v=300.0, gone=True, lit=1.0, spin=0.0, t=0.0, splashes=True):
    """The train with its front at world x=F (moving right). Vehicles past the edge GX tip and fall; whatever
    falls below the torrent's surface is hidden by the torrent (drawn after). Returns the list of water entries."""
    sc = C.sc; g = 2300.0
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); entries = []
    hl = None
    for (name, L), off in zip(VEH, OFFS):
        f = F - off; rear = f - L
        if rear > 1800 or f < -1800 - 400: continue
        if not gone or f <= GX + .45 * L:
            th = 0.0; rp = (rear, 0.0)
        elif rear < GX:
            u = clamp(((f - GX) - .45 * L) / (.55 * L)); th = 62 * u ** 1.5
            # rigid rotation about the edge point
            k = GX - rear; rr = math.radians(th)
            rp = (GX - k * math.cos(rr), -k * math.sin(rr))
        else:
            tau = (rear - GX) / max(v, 60); th = min(86, 62 + 70 * tau)
            rp = (GX + (rear - GX) * .35, .5 * g * tau * tau / max(sc, .5) * .4 + 30 * tau)
            if rp[1] > WY + 400: continue
        # nose position (for the splash)
        rr = math.radians(th); nose = (rp[0] + L * math.cos(rr), rp[1] + L * math.sin(rr))
        if gone and nose[1] > WY: entries.append((name, nose[0]))
        place_vehicle(lay, name, C.P(*rp), th, sc, lit=lit, ang=spin)
        if name == "loco" and th < 25:
            hl = C.P(rp[0] + 291 * math.cos(rr) + 119 * math.sin(rr), rp[1] + 291 * math.sin(rr) - 119 * math.cos(rr))
    wl = int(C.P(0, WY)[1]) + 6
    img.alpha_composite(lay.crop((0, 0, W, wl)), (0, 0))
    if hl: headlight(img, hl, 520 * sc, t=t)
    return entries


def windows_glow(img, C, F, t=0.0):
    """Soft warm glow from the carriage windows (still on the track)."""
    for (name, L), off in zip(VEH, OFFS):
        if not name.startswith("car"): continue
        f = F - off
        if f - L < GX:
            x, y = C.P(f - L / 2, -105)
            if -100 < x < W + 100: SV.glow(img, x, y, 110 * C.sc, (255, 200, 110), .35)


def nose_time(F0, v, name):
    """Seconds (after the shot's start) until vehicle `name`'s nose reaches the torrent, roughly."""
    off = OFFS[[n for n, _ in VEH].index(name)]; L = dict(VEH)[name]
    return (GX + 1.0 * L + off - F0) / v


# ------------------------------------------------------------------ 0 hook: the night express runs onto a bridge that is gone
HOOK_F0, HOOK_V = -330, 330
def s_hook(t, D):
    s = night_set(1); img = s.render(t, D, move="pan_right", amount=.35)
    C = Cam(sc=1.55, cx=-200 + 60 * t, ry=900)
    banks(img, C); bridge(img, C, gone=True, t=t)
    F = HOOK_F0 + HOOK_V * t
    ent = train(img, C, F, v=HOOK_V, t=t, spin=t * 14)
    windows_glow(img, C, F)
    torrent(img, C, t)
    for k, (name, x) in enumerate(ent[:4]):
        tn = nose_time(HOOK_F0, HOOK_V, name)
        if k < 2: FX.splash(img, C.P(x, WY)[0], C.P(0, WY)[1] + 8, t - tn, s=.5, seed=3 + k)
    ST.dust(img, t, n=24, col=(200, 210, 240))
    return ST.grade(img, "night")


def hook_hit(): return nose_time(HOOK_F0, HOOK_V, "loco")


# ------------------------------------------------------------------ 1 the map: Wellington -> Tangiwai
def s_map(t, D):
    return MK.atlas(t, D, -39.4642, 175.5767, "TANGIWAI, NEW ZEALAND", year=1953,
                    route=[(-41.2785, 174.7760), (-40.3523, 175.6082), (-39.6766, 175.7972), (-39.4775, 175.6694)])


# ------------------------------------------------------------------ 2 stakes: 285 people on board, Christmas Eve
def _embank(img, d, w):
    d.polygon([(0, 1160), (w, 1160), (w, H), (0, H)], fill=(50, 46, 44), outline=INK, width=6)
    for x in range(0, w, 46): d.rectangle([x, 1150, x + 30, 1166], fill=(84, 66, 50), outline=INK, width=3)
    d.line([(0, 1146), (w, 1146)], fill=(170, 170, 176), width=8)
    r = random.Random(3)
    for _ in range(50):
        x = r.uniform(0, w); y = r.uniform(1190, 1880); q = r.uniform(6, 16)
        d.ellipse([x - q, y - q * .5, x + q, y + q * .5], fill=(70, 64, 58))


def stakes_set():
    if "stakes" in _SC: return _SC["stakes"]
    b = night_set(2); s = ST.Set(list(b.layers) + [(ST.layer("embank", _embank, tex=.1), .9)], "night"); _SC["stakes"] = s
    return s


def s_stakes(t, D):
    s = stakes_set(); img = s.render(t, D, move="pan_left", amount=.3)
    sc = 1.9; x0 = 1150 - 120 * t                                     # carriages gliding past, close up
    for k in range(4):
        rear = x0 - (k + 1) * (L_CAR + GAPV) * sc
        place_vehicle(img, f"car{k}", (rear, 1146), 0, sc, ang=t * 6)
        for j in range(7):
            wx = rear + (20 + j * 30 + 10) * sc
            if -60 < wx < W + 60: SV.glow(img, wx, 1146 - 104 * sc, 70, (255, 200, 110), .4)
    r = random.Random(8)                                               # silhouettes of passengers at the windows
    d = ImageDraw.Draw(img)
    for k in range(4):
        rear = x0 - (k + 1) * (L_CAR + GAPV) * sc
        for j in range(7):
            if r.random() < .55:
                wx = rear + (20 + j * 30 + 10) * sc; wy = 1146 - 96 * sc
                d.ellipse([wx - 9 * sc, wy - 22 * sc, wx + 9 * sc, wy - 4 * sc], fill=(40, 30, 30))
                d.rounded_rectangle([wx - 13 * sc, wy - 6 * sc, wx + 13 * sc, wy + 16 * sc], radius=int(6 * sc), fill=(40, 30, 30))
    SV.keep_box([290, 400, 790, 640], 20)
    v = SV.count_to(t, .1, 1.0, 285)
    SV.counter(img, 540, 510, v, label="PEOPLE ON BOARD", size=130)
    lab(img, 540, 760, "CHRISTMAS EVE", 66, SV.RED, t, 1.1)
    ST.dust(img, t, n=20, col=(255, 230, 200))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 3 a passing driver runs down the track with a torch
RUN_T1 = .75
def s_torch(t, D):
    s = stakes_set(); img = s.render(t, D, move="push", amount=.5)
    h = 440; sp = -2.2 * h
    if t < RUN_T1:
        x, trav = ST.walk_x(t, 0, 1230, sp, h, run=True); pose = "run"; travel = trav
    elif t < RUN_T1 + .3:                                              # slowing to a stop: the legs still travel
        u = t - RUN_T1; dd = sp * (u - u * u / (2 * .3))
        x = 1230 + sp * RUN_T1 + dd; travel = abs(sp * RUN_T1 + dd)
        pose = ST.act(t, [(RUN_T1, "run"), (RUN_T1 + .02, "stand")], dur=.26)
    else:
        x = 1230 + sp * RUN_T1 + sp * .15; travel = None
        pose = ST.act(t, [(RUN_T1 + .3, "stand"), (RUN_T1 + .34, "wave")])
    g = clamp(t / D)                                                   # the train's headlight coming out of the dark
    lx, ly = 120 + 140 * g, 1146 - 230 - 30 * g
    ST.god_rays(img, (lx, ly), (lx + 700, ly + 120), (255, 240, 190), n=4, a=int(20 + 30 * g), spread=.22, t=t)
    SV.glow(img, lx, ly, 50 + 90 * g, (255, 236, 180), .6 + .4 * g); SV.emit_circle(lx, ly, 8 + 8 * g, 128)
    res = ST.person(img, x, 1146, h, ST.look("civilian", seed=3, coat=True), pose=pose, facing=-1, t=t, silhouette=True,
                    rim=(255, 220, 160), travel=travel)
    hx, hy = res["hands"].get("front", (x - 120, 1146 - h * .6))
    sw = math.sin(t * 14) * 40 if t > RUN_T1 + .25 else 0
    ST.god_rays(img, (hx, hy), (hx - 700, hy + 80 + sw * 3), (255, 246, 210), n=4, a=70, spread=.2, t=t)
    SV.glow(img, hx, hy, 110, (255, 246, 210), 1.0); SV.emit_circle(hx, hy, 16)
    ImageDraw.Draw(img).rounded_rectangle([hx - 10, hy - 30, hx + 10, hy + 8], radius=5, fill=(200, 200, 206), outline=INK, width=4)
    lab(img, 540, 560, "A PASSING DRIVER", 60, INK, t, .2)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 4 the train brakes: too late
def _rail_close(img, d, w):
    d.polygon([(0, 1250), (w, 1250), (w, H), (0, H)], fill=(46, 42, 40), outline=INK, width=6)
    d.rectangle([0, 1196, w, 1214], fill=(176, 176, 182), outline=INK, width=4)


def s_brake(t, D):
    lays = [(ST.sky("night", 5, .62), 0), (ST.layer(("stars", 5), _stars, tex=0), .02),
            (ST.layer(("ruapehu", 5), _ruapehu, tex=.1), .1), (ST.layer(("plateau", 5), _plateau, tex=.12), .3),
            (ST.layer("railclose", _rail_close, tex=.08), .9)]
    s = _SC.setdefault("brake", ST.Set(lays, "night")); img = s.render(t, D, move="pan_right", amount=.2)
    sp = 900 * max(.25, 1 - t / D * .75)                              # sleepers racing past, slowing
    d = ImageDraw.Draw(img); off = (t * 900 - .75 * 900 * t * t / (2 * D)) % 140
    for k in range(-1, 10):
        x = k * 140 - off; d.rectangle([x, 1214, x + 90, 1250], fill=(84, 66, 50), outline=INK, width=4)
    sc = 2.6
    rear = 540 - 200 * sc
    place_vehicle(img, "loco", (rear, 1200), 0, sc, ang=-(t * 9 - .75 * 9 * t * t / (2 * D)))
    for u in (118, 158, 198, 238):                                     # brake blocks glowing, sparks at the rail
        wx = rear + (u + 20) * sc
        if -60 < wx < W + 60:
            SV.glow(img, wx + 20 * sc, 1200 - 6, 60, (255, 150, 60), .8); SV.emit_circle(wx + 20 * sc, 1196, 8)
            FX.sparks(img, wx + 22 * sc, 1198, (t * 3) % .8, n=14, s=.8, seed=int(u))
    puffs = [(rear + 265 * sc - 160 * k - 60 * t, 1200 - 170 * sc - 40 * k - 30 * t * k, 60 + 24 * k) for k in range(5)]
    FX.toon_cloud(img, [p for p in puffs if p[0] > -200], FX._tones(((120, 124, 140), (176, 182, 196), (226, 230, 240))), outline=5)
    lab(img, 540, 1010 - 2.6 * 190, "BRAKES ON", 60, INK, t, .05)
    lab(img, 540, 1610, "TOO LATE", 82, SV.RED, t, 1.42)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 5 impact: the engine and six carriages go into the river
IMP_F0, IMP_V = 60, 300
def s_impact(t, D):
    s = night_set(6); img = s.render(t, D, move="push", amount=.9)
    C = Cam(sc=1.9, cx=-330 + 50 * t, ry=880)
    banks(img, C); bridge(img, C, gone=True, t=t)
    F = IMP_F0 + IMP_V * t
    ent = train(img, C, F, v=IMP_V, t=t, spin=t * 12)
    windows_glow(img, C, F)
    torrent(img, C, t, rough=1.2)
    hit = T_HIT
    for k, (name, x) in enumerate(ent[:6]):
        tn = nose_time(IMP_F0, IMP_V, name)
        if k < 3: FX.splash(img, C.P(x, WY)[0], C.P(0, WY)[1] + 8, t - tn, s=.6 if k == 0 else .45, seed=11 + k)
    if t > hit:
        FX.debris(img, C.P(GX + 120, WY)[0], C.P(0, WY)[1] - 30, t - hit, n=18, s=1.0, ground=C.P(0, WY)[1] + 20, kind="steel", seed=5)
    img = FX.impact_frame(img, t - hit, C.P(GX + 160, WY)[0], C.P(0, WY)[1] - 40)
    SV.keep_box([90, 330, 990, 430], 16)
    SV.timer_bar(img, "10:21 PM", clamp(t / (D - .2)), y=380)
    return ST.grade(img, "night")


T_HIT = max(.35, nose_time(IMP_F0, IMP_V, "tender") - .15)


# ------------------------------------------------------------------ 6 the toll: 151 died
def _wreck(L):
    d = ImageDraw.Draw(L)
    # a carriage roof and end standing out of the torrent at an angle; the stump of the bridge
    d.polygon([(300, 1210), (520, 1040), (560, 1070), (360, 1230)], fill=mix(CAR, (20, 24, 40), .45), outline=INK, width=6)
    d.polygon([(520, 1040), (560, 1070), (585, 1050), (548, 1022)], fill=(46, 46, 54), outline=INK, width=6)
    for k in range(4):
        x = 360 + k * 40; y = 1170 - k * 31
        d.rectangle([x, y - 18, x + 20, y + 4], fill=(40, 34, 40), outline=INK, width=3)
    d.polygon([(700, 1230), (760, 980), (820, 980), (860, 1230)], fill=mix(CONC, (20, 24, 40), .4), outline=INK, width=6)
    d.polygon([(760, 980), (1100, 980), (1100, 1040), (790, 1040)], fill=mix(GIRDER, (20, 24, 40), .3), outline=INK, width=6)
    d.line([(760, 968), (430, 1200)], fill=(150, 150, 156), width=8)  # the rail hanging down


def s_toll(t, D):
    s = night_set(7); img = s.render(t, D, move="pan_right", amount=.3); dx = pan(t, D, "pan_right", .3, .5)
    ST.stamp(img, "wreck", _wreck, int(dx), 0)
    C = Cam(); torrent(img, C, t, rough=.8, top=1210)
    ST.crowd(img, -40, 330, 1240, 8, 360, seed=4, t=t, col=(16, 18, 28), rim=NIGHT_RIM, react=.3)
    for k, x in enumerate((60, 250)):                                 # rescuers' torches
        y = 1240 - 360 * .62
        ST.god_rays(img, (x + 60, y), (x + 520, y + 160), (255, 240, 200), n=3, a=30, spread=.2, t=t, seed=k)
        SV.glow(img, x + 60, y, 40, (255, 240, 200), .9); SV.emit_circle(x + 60, y, 8, 128)
    SV.keep_box([290, 420, 790, 660], 20)
    v = SV.count_to(t, .3, 1.2, 151)
    SV.counter(img, 540, 530, v, label="PEOPLE DIED", size=140)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7 twist: the real cause was a volcano's crater lake
def _volcano(L):
    _ruapehu(L, ImageDraw.Draw(L), W, big=True)


def s_twist(t, D):
    lays = [(ST.sky("night", 8, .7), 0), (ST.layer(("stars", 8), _stars, tex=0), .03),
            (lambda q: ST.clouds(q, "night", 8, y0=200, y1=560, n=4, speed=6), .08)]
    s = _SC.setdefault("twist", ST.Set(lays, "night")); img = s.render(min(t, .35), D, move="push", amount=.5)
    z = 1 + .05 * ease(clamp(t / .35))
    ST.stamp(img, "volcano", _volcano, 0, int(-40 * (z - 1) * 20))
    cx, cy = W * .62 - 0, 1250 - 420 * 2.3 + 20                       # the summit plateau
    cx = 715; cy = 500
    SV.glow(img, cx, cy + 40, 130, (120, 220, 230), .45 + .2 * math.sin(t * 5)); SV.emit_circle(cx, cy + 40, 14, 128)
    if t > .35: img = SV.freeze(img, clamp((t - .35) / .2) * .5)
    lab(img, 540, 1100, "THE REAL CAUSE", 70, SV.RED, t, .2)
    SV.callout(img, cx, cy + 40, 720, 640, "CRATER LAKE", clamp((t - 1.3) / .3), col=(120, 230, 240))
    SV.callout(img, cx - 260, cy + 260, 330, 860, "MT RUAPEHU", clamp((t - .7) / .3))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 8 X-ray: the crater lake's wall of ash and ice collapses
T_BR = 1.0
def s_wall(t, D):
    def mk():
        base = Image.new("RGBA", (W, H), (8, 18, 36, 255)); return SV.blueprint(base, .2)
    img = ST.cached("wallbp", mk).copy(); d = ImageDraw.Draw(img)
    a = t - T_BR
    # crater cross-section: rock bowl on the left, the lake, the wall on the right, the slope down to the river
    d.polygon([(40, 640), (120, 1100), (420, 1180), (600, 1120), (640, 860), (1040, 1320), (1040, 1420), (40, 1420)], fill=(30, 50, 80), outline=(120, 220, 240), width=6)
    lvl = 880 + (180 * ease(clamp(a / 1.6)) if a > 0 else 0)
    d.polygon([(100, lvl), (620, lvl), (606, 1112), (420, 1170), (120, 1096)], fill=(60, 150, 210), outline=(170, 240, 255), width=5)
    for k in range(4):
        yy = lvl + 30 + k * 40; d.line([(140, yy), (560, yy)], fill=(130, 200, 240), width=3)
    wall = [(600, 800), (690, 800), (700, 1120), (606, 1120)]
    if a < 0:
        jig = 3 * math.sin(t * 50) * clamp((t - .5) / .4)
        d.polygon([(x + jig, y) for x, y in wall], fill=(150, 160, 180), outline=INK, width=6)
        for k in range(6):
            d.line([(612 + jig, 830 + k * 48), (690 + jig, 846 + k * 48)], fill=(230, 240, 255), width=4)   # ice layers in the ash
    else:
        FX.debris(img, 650, 900, a, n=22, s=1.0, ground=1300, kind="concrete", seed=3)
        d = ImageDraw.Draw(img)
        d.polygon([(606, 1040), (700, 1060), (700, 1120), (606, 1120)], fill=(150, 160, 180), outline=INK, width=6)
        SV.flow(img, t, (640, 1000), (1040, 1340), kind="water", strength=clamp(1 - a / 3), spread=70, n=90)
    SV.callout(img, 645, 820, 820, 620, "ASH + ICE", clamp((t - .2) / .3), col=(230, 240, 255))
    SV.keep_box([60, 330, 1020, 430], 16)
    SV.timer_bar(img, "ABOUT 8 PM", clamp(t / (D - .2)), y=380)
    SV.keep_box([760, 1000, 1040, 1250], 20)
    SV.gauge(img, 900, 1120, 110, 1 - .85 * ease(clamp(a / 1.6)) if a > 0 else 1.0, "LAKE", red_from=1.1, t=t, ticks=("LOW", "", "", "", "", "FULL"))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 9 a torrent of mud tears out a pier, minutes before the train
T_PIER = 1.55
def _valley(img, d, w):
    d.polygon([(0, 1000), (w * .25, 1030), (w * .6, 1010), (w, 1040), (w, 1260), (0, 1260)], fill=(48, 44, 42), outline=INK, width=6)


def s_lahar(t, D):
    lays = [(ST.sky("night", 9, .6), 0), (ST.layer(("stars", 9), _stars, tex=0), .02),
            (ST.layer(("ruapehu", 9), _ruapehu, tex=.1), .1), (ST.layer("valley", _valley, tex=.12), .3)]
    s = _SC.setdefault("lahar", ST.Set(lays, "night")); img = s.render(t, D, move="pan_right", amount=.3)
    WL = 1250
    # the pier (end-on) and the girders on top, seen along the bridge
    a = t - T_PIER
    pier = Image.new("RGBA", (W, H), (0, 0, 0, 0)); q = ImageDraw.Draw(pier)
    px = 640
    q.polygon([(px - 100, 700), (px + 100, 700), (px + 150, WL + 80), (px - 150, WL + 80)], fill=CONC, outline=INK, width=9)
    q.line([(px - 40, 730), (px - 70, WL)], fill=mix(CONC, (255, 255, 255), .3), width=10)
    for k in range(4): q.line([(px - 100 - k * 12, 820 + k * 110), (px + 100 + k * 12, 820 + k * 110)], fill=CONC_D, width=5)
    q.rectangle([px - 230, 540, px + 230, 700], fill=GIRDER, outline=INK, width=9)
    for xx in range(px - 200, px + 230, 60): q.line([(xx, 552), (xx, 688)], fill=GIRDER_D, width=6)
    q.rectangle([px - 260, 512, px + 260, 540], fill=(84, 66, 50), outline=INK, width=6)
    for xx in (px - 110, px + 110): q.rectangle([xx - 20, 484, xx + 20, 512], fill=(176, 176, 182), outline=INK, width=5)
    if a > 0:
        for k in range(1, 4):                                          # the crack running across the base
            pass
        ang = -min(28, 40 * a * a); dy = 260 * max(0, a - .4) ** 2
        pier = pier.rotate(ang, center=(px + 110, WL), resample=Image.BICUBIC)
        pier = pier.transform(pier.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy))
    img.alpha_composite(pier.crop((0, 0, W, WL + 10)))
    # the lahar sweeping in from the left
    fx_ = -300 + 1300 * clamp(t / 1.9)
    FX.flood_wave(img, fx_, WL + 10, 470, t, s=1.0, direction=1, col=MUD, foam=MUD_FOAM, seed=4)
    d = ImageDraw.Draw(img)
    d.rectangle([0, WL + 10, W, H], fill=MUD[0])
    r = random.Random(4)
    for i in range(30):
        yy = WL + 30 + r.uniform(0, H - WL); xx = (r.uniform(0, W + 300) + t * r.uniform(300, 600)) % (W + 300) - 150
        if xx < fx_: d.line([(xx, yy), (xx + r.uniform(60, 160), yy + 3)], fill=MUD[1], width=r.choice([5, 8]))
    if a > 0:
        FX.debris(img, px + 40, WL - 200, a, n=14, s=.9, ground=WL + 20, kind="concrete", seed=6)
        FX.splash(img, px + 160, WL + 10, a - .55, s=.9, seed=2)
        if a < .5: img = SV.freeze(img, 0) if False else img
    lab(img, 540, 1610, "MINUTES BEFORE THE TRAIN", 56, SV.RED, t, 2.4)
    lab(img, 540, 380, "A WALL OF MUD", 60, INK, t, .3)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 10 aftermath: the river at dawn; twenty never found
def _mudbank(img, d, w):
    d.polygon([(0, 1150), (w, 1110), (w, H), (0, H)], fill=(104, 88, 70), outline=INK, width=6)
    r = random.Random(7)
    for _ in range(70):
        x = r.uniform(0, w); y = r.uniform(1170, 1880); q = r.uniform(10, 30)
        d.ellipse([x - q, y - q * .4, x + q, y + q * .4], fill=r.choice([(90, 74, 58), (124, 106, 84)]))


def _lantern(L):
    d = ImageDraw.Draw(L); x, y = 760, 1250
    d.rectangle([x - 60, y - 150, x + 60, y], fill=(170, 40, 34), outline=INK, width=7)
    d.rectangle([x - 40, y - 130, x + 40, y - 30], fill=(250, 214, 140), outline=INK, width=5)
    d.line([(x - 40, y - 130), (x + 40, y - 30)], fill=INK, width=4)                 # cracked glass
    d.arc([x - 50, y - 230, x + 50, y - 130], 180, 360, fill=INK, width=10)
    d.polygon([(x - 66, y - 150), (x + 66, y - 150), (x + 44, y - 176), (x - 44, y - 176)], fill=(140, 30, 26), outline=INK, width=6)
    # a suitcase, half sunk in the mud
    sx, sy = 330, 1262
    d.polygon([(sx - 170, sy - 120), (sx + 160, sy - 140), (sx + 172, sy + 4), (sx - 160, sy + 10)], fill=(120, 84, 52), outline=INK, width=7)
    d.line([(sx - 166, sy - 80), (sx + 166, sy - 96)], fill=(80, 56, 36), width=8)
    d.arc([sx - 40, sy - 176, sx + 40, sy - 116], 180, 360, fill=INK, width=10)
    d.polygon([(sx - 170, sy - 10), (sx + 172, sy - 20), (sx + 172, sy + 4), (sx - 160, sy + 10)], fill=(104, 88, 70))


def _bridge_far(L):
    d = ImageDraw.Draw(L)
    for x in (80, 300, 860, 1060):
        d.polygon([(x - 18, 900), (x + 18, 900), (x + 24, 1050), (x - 24, 1050)], fill=(130, 120, 120), outline=INK, width=4)
    d.rectangle([-20, 860, 300, 900], fill=(80, 80, 90), outline=INK, width=4)
    d.rectangle([860, 860, 1100, 900], fill=(80, 80, 90), outline=INK, width=4)
    d.polygon([(300, 860), (470, 1050), (440, 1060), (300, 900)], fill=(80, 80, 90), outline=INK, width=4)


def s_after(t, D):
    lays = [(ST.sky("dawn", 12, .52), 0), (lambda q: ST.clouds(q, "dawn", 12, y0=200, y1=700, n=6, speed=5), .08),
            (ST.layer(("ruapehu", 12), _ruapehu, tex=.1), .12),
            (ST.sea_set("dawn", 12, horizon=1060).layers[3][0], .3), (ST.layer("mudbank", _mudbank, tex=.14), .7)]
    s = _SC.setdefault("after", ST.Set(lays, "dawn")); img = s.render(t, D, move="push", amount=.8)
    ST.stamp(img, "bridgefar", _bridge_far, 0, 0)
    ST.stamp(img, "lantern", _lantern, 0, 0)
    ST.god_rays(img, (980, 260), (500, 1100), (255, 220, 170), n=6, a=26, t=t)
    ST.dust(img, t, n=36, col=(255, 236, 200))
    SV.keep_box([330, 460, 750, 690], 20)
    v = SV.count_to(t, .2, .9, 20)
    SV.counter(img, 540, 570, v, label="NEVER FOUND", size=130)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ the drawn ending, if no real photo
def s_end(t, D):
    lays = [(ST.sky("dawn", 13, .52), 0), (lambda q: ST.clouds(q, "dawn", 13, y0=200, y1=700, n=6, speed=5), .08),
            (ST.layer(("ruapehu", 13), _ruapehu, tex=.1), .12),
            (ST.sea_set("dawn", 13, horizon=1060).layers[3][0], .3), (ST.layer("mudbank", _mudbank, tex=.14), .7)]
    s = _SC.setdefault("end", ST.Set(lays, "dawn")); img = s.render(t + 2, D + 2, move="push", amount=.8)
    ST.stamp(img, "bridgefar", _bridge_far, 0, 0)
    ST.god_rays(img, (980, 260), (500, 1100), (255, 220, 170), n=6, a=26, t=t)
    g = ease(clamp((t - .2) / .5))
    if g > 0:
        img = Image.blend(img, Image.new("RGBA", (W, H), (10, 10, 16, 255)), .35 * g)
        SV.keep_box([120, 440, 960, 860], 24); d = ImageDraw.Draw(img)
        d.rounded_rectangle([120, 440, 960, 860], radius=24, fill=(20, 18, 24), outline=(230, 220, 200), width=4)
        for k, (txt, sz, col) in enumerate((("In memory of", 46, (230, 220, 200)), ("the 151 people", 72, (255, 255, 255)), ("who lost their lives", 46, (230, 220, 200)), ("Tangiwai, New Zealand · 24 December 1953", 30, (200, 190, 170)))):
            d.text((540, 520 + k * 95 + (10 if k == 3 else 0)), txt, font=SV.F(SV.BLACK, sz), fill=col + (int(255 * g),), anchor="mm")
    return ST.grade(img, "dawn")
