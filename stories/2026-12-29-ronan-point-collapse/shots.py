"""Ronan Point (Canning Town, London, 16 May 1968): scene functions. A new 22-storey large-panel tower; at dawn a
tenant strikes a match on the 18th floor after a gas leak overnight; the small blast pushes out a load-bearing wall,
floors 19-22 drop and smash the corner down to the ground. The real cause: stacked concrete slabs with no frame;
when the block came down in 1986 its joints were found packed with newspaper instead of concrete."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
from severity import W, H, INK, ease, clamp, lerp, mix

FLOORS = 22
BLAST = 18                      # the floor of flat 90
G_F = 5.0                       # fall speed in floors / s^2 (crushing slows it below free fall)
T_DROP = 0.3                    # seconds after the blast before the upper corner drops

PANEL = (228, 224, 214)
PANEL_D = (196, 192, 184)
GABLE = (128, 130, 134)
GABLE_D = (104, 106, 112)
GLASS = (70, 84, 108)
LIT = (255, 214, 140)
INTERIOR = (150, 138, 124)
CONC = (170, 168, 162)


def drop_at(a):
    """Floors the upper corner (19-22) has fallen, a seconds after the blast."""
    if a is None or a < T_DROP: return 0.0
    return 0.5 * G_F * (a - T_DROP) ** 2


def hit_time(f):
    """When the falling corner reaches the top of floor f (f <= 18)."""
    return T_DROP + math.sqrt(2 * (BLAST - f) / G_F)


# ------------------------------------------------------------------ the tower
def _piece(d, x, yt, FH, GW, BW, lit=False, lw=3):
    """One floor of the corner: the grey gable end and the first front bay with its window and balcony."""
    yb = yt + FH
    d.rectangle([x, yt, x + GW, yb], fill=GABLE, outline=INK, width=lw)
    d.rectangle([x + GW * 0.72, yt, x + GW, yb], fill=GABLE_D)
    ww = GW * 0.28
    d.rectangle([x + GW * 0.3, yt + FH * 0.3, x + GW * 0.3 + ww, yt + FH * 0.65], fill=LIT if lit else GLASS, outline=INK, width=max(1, lw - 1))
    bx = x + GW
    d.rectangle([bx, yt, bx + BW, yb], fill=PANEL, outline=INK, width=lw)
    d.rectangle([bx + BW * 0.12, yt + FH * 0.18, bx + BW * 0.88, yt + FH * 0.62], fill=LIT if lit else GLASS, outline=INK, width=max(1, lw - 1))
    d.rectangle([bx + BW * 0.08, yt + FH * 0.62, bx + BW * 0.92, yt + FH * 0.92], fill=PANEL_D, outline=INK, width=max(1, lw - 1))
    d.line([(x, yb), (bx + BW, yb)], fill=INK, width=lw)


def _body_sprite(FH, GW, BW, nb):
    def mk():
        w = int(BW * nb + 40); h = int(FH * FLOORS + FH * 1.2)
        L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        lw = max(2, int(FH / 14))
        r = random.Random(7)
        top = FH * 1.2
        # roof plant room
        d.rectangle([BW * 0.6, 0, BW * 2.6, top], fill=(176, 172, 164), outline=INK, width=lw)
        d.rectangle([0, top - 4, BW * nb, top + 4], fill=INK)
        for f in range(1, FLOORS + 1):
            yt = top + (FLOORS - f) * FH
            for b in range(nb):
                x = b * BW
                d.rectangle([x, yt, x + BW, yt + FH], fill=PANEL, outline=INK, width=lw)
                lit = r.random() < 0.18
                d.rectangle([x + BW * 0.12, yt + FH * 0.18, x + BW * 0.88, yt + FH * 0.62], fill=LIT if lit else GLASS, outline=INK, width=max(1, lw - 1))
                if lit is False and FH > 60:
                    d.line([(x + BW * 0.5, yt + FH * 0.18), (x + BW * 0.5, yt + FH * 0.62)], fill=INK, width=max(1, lw - 1))
                d.rectangle([x + BW * 0.08, yt + FH * 0.62, x + BW * 0.92, yt + FH * 0.92], fill=PANEL_D, outline=INK, width=max(1, lw - 1))
            d.line([(0, yt + FH), (BW * nb, yt + FH)], fill=INK, width=lw)
        # shade on the far right, a light edge on the left
        sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        sd.rectangle([BW * (nb - 1.3), top, BW * nb, h], fill=(40, 40, 60, 60))
        L.alpha_composite(sh)
        d.rectangle([0, top, BW * nb, h - 1], outline=INK, width=lw + 1)
        return ST.texture(L, 0.08, 3)
    return ST.cached(("rp_body", FH, GW, BW, nb), mk)


def tower(img, x0, base_y, FH, GW, BW, a=None, nb=5, scar=True, seed=1):
    """The whole block with its corner (gable + first bay) on the left at x0. a = seconds since the blast (None = intact).
    Returns (block_bottom_y or None, list of hit floors)."""
    body = _body_sprite(FH, GW, BW, nb)
    bx = x0 + GW + BW
    top = base_y - FLOORS * FH
    img.alpha_composite(body, (int(bx), int(top - FH * 1.2)))
    d = ImageDraw.Draw(img)
    lw = max(2, int(FH / 14))
    r = random.Random(seed)
    lits = [r.random() < 0.3 for _ in range(FLOORS + 1)]
    drop = drop_at(a)
    gone = []
    ytop = lambda f: base_y - f * FH
    for f in range(1, BLAST + 1):
        broken = a is not None and ((f == BLAST and a >= 0) or (drop > 0 and f > BLAST - drop))
        if broken:
            gone.append(f)
            if scar:   # the inner rooms left open, slab stubs sticking out
                yt = ytop(f)
                d.rectangle([x0 + GW * 0.75, yt, bx, yt + FH], fill=INTERIOR, outline=INK, width=max(1, lw - 1))
                d.rectangle([x0 + GW + BW * 0.55, yt + FH * 0.15, x0 + GW + BW * 0.8, yt + FH * 0.7], fill=(120, 104, 90))
                jag = [(x0 + GW * 0.55, yt + FH), (x0 + GW * 0.7, yt + FH * 0.86), (bx, yt + FH * 0.86), (bx, yt + FH + lw * 2)]
                d.polygon(jag, fill=CONC, outline=INK)
            continue
        _piece(d, x0, ytop(f), FH, GW, BW, lits[f], lw)
    bottom = None
    if a is None or drop < BLAST:
        for k, f in enumerate(range(BLAST + 1, FLOORS + 1)):
            dy = drop * FH
            dx = -drop * FH * 0.035 * (1 + 0.4 * k)
            yt = ytop(f) + dy
            if drop > 0.6:     # the falling floors start to break apart
                sq = clamp((drop - 0.6) / 6)
                yt += sq * FH * 0.35 * k * -0.2
            _piece(d, x0 + dx, yt, FH, GW, BW, lits[f] and drop < 0.5, lw)
        if a is not None and drop > 0:
            bottom = ytop(BLAST) + drop * FH
    else:  # the corner above is gone too: open rooms right to the roof
        for f in range(BLAST + 1, FLOORS + 1):
            yt = ytop(f)
            d.rectangle([x0 + GW * 0.75, yt, bx, yt + FH], fill=INTERIOR, outline=INK, width=max(1, lw - 1))
            d.polygon([(x0 + GW * 0.6, yt + FH), (x0 + GW * 0.75, yt + FH * 0.86), (bx, yt + FH * 0.86), (bx, yt + FH + lw * 2)],
                      fill=CONC, outline=INK)
    ST.contact_shadow(img, x0 + (GW + BW * (nb + 1)) / 2, base_y + 4, (GW + BW * (nb + 1)) * 0.6, a=120)
    return bottom, gone


def collapse_fx(img, x0, base_y, FH, GW, BW, a, s=1.0, seed=3):
    """Dust and broken concrete along the falling corner: a burst at every third floor it smashes, a big one at the ground."""
    if a is None or a < 0: return
    cx = x0 + (GW + BW) / 2
    for f in range(BLAST, 0, -3):
        th = hit_time(f)
        if a > th:
            FX.dust_burst(img, cx, base_y - f * FH, a - th, s=0.45 * s, col="dust", seed=seed + f, width=0.7, life=2.6)
    tg = hit_time(0)
    if a > tg:
        FX.dust_burst(img, cx + 60 * s, base_y, a - tg, s=1.5 * s, col="dust", seed=seed, width=1.6, life=5.0)
        FX.debris(img, cx, base_y - 20, a - tg, n=22, s=0.9 * s, ground=base_y + 30, kind="concrete", seed=seed + 2, power=1.0)
    d0 = drop_at(a)
    if 0 < d0 < BLAST:
        FX.debris(img, cx, base_y - (BLAST - d0) * FH, (a - T_DROP) % 0.9, n=10, s=0.7 * s, ground=base_y + 30, kind="concrete",
                  seed=seed + int((a - T_DROP) / 0.9), power=0.6)


def blast(img, x0, base_y, FH, GW, BW, a, s=1.0):
    """The small gas explosion in flat 90: a flash in the windows and the outer wall panel pushed out into the air."""
    if a is None or a < 0: return
    y = base_y - BLAST * FH + FH * 0.5
    cx = x0 + (GW + BW) / 2
    if a < 0.5:
        SV.glow(img, cx, y, FH * 2.2, (255, 190, 90), 0.9 * (1 - a / 0.5))
        SV.emit_circle(cx, y, FH * 0.8)
    FX.explosion(img, cx, y, a, s=0.45 * s, ground=None, seed=11, smoke="grey")
    # the wall panel flies out and tumbles down
    px = x0 - a * FH * 3.2 * s / s
    py = y - FH * 0.4 + 0.5 * 9.0 * FH * a * a - FH * 1.8 * a
    if py < base_y + FH:
        ang = a * 140
        pw, ph = (GW + BW) * 0.9, FH * 0.95
        P = Image.new("RGBA", (int(pw) + 8, int(ph) + 8), (0, 0, 0, 0)); pd = ImageDraw.Draw(P)
        pd.rectangle([4, 4, pw, ph], fill=PANEL, outline=INK, width=max(2, int(FH / 14)))
        pd.rectangle([pw * 0.35, ph * 0.2, pw * 0.8, ph * 0.6], fill=(40, 40, 46))
        P = P.rotate(ang, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(P, (int(px - P.size[0] / 2), int(py - P.size[1] / 2)))
    FX.debris(img, cx, y, a, n=12, s=0.6 * s, ground=base_y + 20, kind="concrete", seed=5, power=0.8)


def estate_set(mood="dawn", seed=1, horizon=1240):
    return ST.city_set(mood, seed=seed, horizon=horizon)


def _car(L, x=820, y=1250):
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([x - 130, y - 70, x + 130, y - 18], radius=18, fill=(150, 46, 40), outline=INK, width=5)
    d.polygon([(x - 70, y - 70), (x - 40, y - 112), (x + 50, y - 112), (x + 80, y - 70)], fill=(170, 60, 50), outline=INK, width=5)
    d.polygon([(x - 54, y - 74), (x - 34, y - 104), (x + 2, y - 104), (x + 2, y - 74)], fill=GLASS)
    d.polygon([(x + 10, y - 74), (x + 10, y - 104), (x + 46, y - 104), (x + 66, y - 74)], fill=GLASS)
    for wx in (x - 80, x + 80):
        d.ellipse([wx - 30, y - 48, wx + 30, y + 12], fill=(30, 30, 32), outline=INK, width=4)
        d.ellipse([wx - 12, y - 30, wx + 12, y - 6], fill=(160, 160, 166))


# ------------------------------------------------------------------ 0 hook: the small blast, then the corner drops
T_HOOK = 0.35
def s_hook(t, D):
    img = estate_set("dawn", 3, horizon=1860).render(t, D, move="push")
    x0, by, FH, GW, BW = 150, 2196, 72, 120, 150
    a = t - T_HOOK
    tower(img, x0, by, FH, GW, BW, a=a if a >= 0 else None)
    blast(img, x0, by, FH, GW, BW, a, s=1.4)
    collapse_fx(img, x0, by, FH, GW, BW, a, s=1.3)
    img = FX.impact_frame(img, a - 0.02, x0 + (GW + BW) / 2, by - BLAST * FH + FH * 0.5, hot_r=300)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 1 fall: the whole corner comes down to the ground
def s_fall(t, D):
    img = estate_set("dawn", 5).render(t, D, move="pan_left", amount=0.5)
    x0, by, FH, GW, BW = 250, 1240, 36, 70, 86
    a = t + 1.05
    tower(img, x0, by, FH, GW, BW, a=a)
    collapse_fx(img, x0, by, FH, GW, BW, a, s=0.9)
    ST.stamp(img, "rp_car", _car)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 2 stakes: twenty-two floors, two months old (counter)
def s_stakes(t, D):
    img = estate_set("dawn", 7).render(t, D, move="pan_right", amount=0.6)
    x0, by, FH, GW, BW = 440, 1240, 34, 70, 82
    tower(img, x0, by, FH, GW, BW, a=None)
    ST.god_rays(img, (80, 600), (700, 900), (255, 214, 160), n=4, a=22, t=t)
    SV.keep_box([90, 520, 430, 800], 20)
    SV.counter(img, 260, 640, SV.count_to(t, 0.2, 1.3, 22), label="FLOORS", size=150)
    if t > 1.4:
        SV.callout(img, x0 + GW + BW * 2, by - 6 * FH, 430, 1010, "FINISHED MARCH 1968", clamp((t - 1.4) / 0.4))
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 3 match: dawn, floor 18, a match for the tea
HOB = (690, 930)
def _kitchen(L):
    d = ImageDraw.Draw(L)
    # wall cupboards
    for k in range(3):
        d.rounded_rectangle([470 + k * 190, 420, 640 + k * 190, 640], radius=8, fill=(160, 196, 176), outline=INK, width=6)
        d.ellipse([545 + k * 190, 600, 565 + k * 190, 620], fill=(230, 230, 230), outline=INK, width=3)
    # the gas cooker: white enamel, four rings, an oven door
    d.rounded_rectangle([540, 930, 860, 1260], radius=12, fill=(236, 234, 228), outline=INK, width=7)
    d.rectangle([540, 900, 860, 940], fill=(210, 208, 200), outline=INK, width=6)
    for hx in (610, 770):
        d.ellipse([hx - 50, 904, hx + 50, 936], fill=(40, 40, 44), outline=INK, width=4)
    d.rounded_rectangle([570, 1010, 830, 1220], radius=10, fill=(210, 208, 200), outline=INK, width=5)
    d.rectangle([600, 1040, 800, 1120], fill=(60, 60, 66), outline=INK, width=4)
    d.rectangle([600, 990, 800, 1000], fill=(160, 160, 160))
    for kx in range(5):
        d.ellipse([570 + kx * 60, 950, 594 + kx * 60, 974], fill=(40, 40, 44))
    # the kettle on the back ring
    d.ellipse([720, 820, 830, 912], fill=(190, 196, 204), outline=INK, width=6)
    d.polygon([(828, 850), (880, 820), (884, 834), (832, 872)], fill=(170, 176, 184), outline=INK)
    d.arc([735, 790, 815, 860], 180, 360, fill=INK, width=8)
    # worktop to the right
    d.rectangle([860, 960, 1120, 1260], fill=(176, 150, 110), outline=INK, width=6)
    d.rectangle([860, 940, 1120, 965], fill=(220, 210, 190), outline=INK, width=5)


T_MATCH = 0.8
def s_match(t, D):
    img = ST.interior_set("school", "day", seed=9, floor_y=1260, window=True).render(t, D, move="push")
    ST.stamp(img, "rp_kitchen", _kitchen)
    SV.flow(img, t, (640, 960), (460, 700), kind="gas", strength=0.35, spread=120, n=18, seed=2)
    ST.person(img, 410, 1262, 480, ST.look("civilian", seed=18), silhouette=True,
              pose=ST.act(t, [(0, "stand"), (0.6, "reach")]), facing=1, t=t, rim=(255, 214, 160))
    if t > T_MATCH:
        k = clamp((t - T_MATCH) / 0.15)
        fx_, fy_ = 556, 905
        SV.glow(img, fx_, fy_, 140 * k, (255, 190, 90), 0.8)
        SV.emit_circle(fx_, fy_, 18)
        d = ImageDraw.Draw(img)
        d.line([(fx_ - 40, fy_ + 30), (fx_, fy_)], fill=(220, 190, 140), width=6)
        fl = 1 + 0.15 * math.sin(t * 40)
        d.polygon([(fx_ - 8, fy_), (fx_, fy_ - 30 * fl * k), (fx_ + 8, fy_)], fill=(255, 200, 80), outline=INK)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 4 leak: gas escaping all night (clock runs to 5:45)
def _pipe_wall(L):
    d = ImageDraw.Draw(L)
    d.rectangle([0, 0, W, H], fill=(214, 206, 186))
    for y in range(80, H, 120):
        d.line([(0, y), (W, y)], fill=(200, 192, 172), width=3)
    # the copper supply pipe, the brass nut, the cooker's back panel
    d.rectangle([140, 900, 600, 960], fill=(190, 110, 60), outline=INK, width=6)
    d.rectangle([150, 906, 590, 920], fill=(226, 150, 96))
    d.polygon([(600, 880), (690, 880), (710, 930), (690, 980), (600, 980), (580, 930)], fill=(214, 176, 70), outline=INK, width=7)
    d.line([(612, 890), (680, 890)], fill=(246, 214, 120), width=6)
    d.line([(640, 882), (628, 924), (646, 976)], fill=INK, width=5)          # the crack
    d.rectangle([690, 900, 1100, 960], fill=(160, 160, 166), outline=INK, width=6)
    d.rectangle([700, 980, 1100, 1300], fill=(236, 234, 228), outline=INK, width=8)
    d.rectangle([0, 1280, W, H], fill=(120, 100, 80))
    # the wall clock
    d.ellipse([200, 400, 500, 700], fill=(246, 242, 230), outline=INK, width=10)
    for k in range(12):
        an = math.radians(k * 30)
        d.line([(350 + 118 * math.sin(an), 550 - 118 * math.cos(an)), (350 + 132 * math.sin(an), 550 - 132 * math.cos(an))], fill=INK, width=6)


def s_leak(t, D):
    img = ST.interior_set("school", "night", seed=11, floor_y=1290, window=False).render(t, D, move="pan_left", amount=0.4)
    ST.stamp(img, "rp_pipe", _pipe_wall)
    # clock: from 1:00 to 5:45 over the shot
    p = ease(clamp(t / max(D - 0.3, 0.5)))
    mins = lerp(60, 345, p)
    d = ImageDraw.Draw(img)
    ha = math.radians(mins / 720 * 360); ma = math.radians(mins % 60 * 6)
    d.line([(350, 550), (350 + 70 * math.sin(ha), 550 - 70 * math.cos(ha))], fill=INK, width=14)
    d.line([(350, 550), (350 + 110 * math.sin(ma), 550 - 110 * math.cos(ma))], fill=INK, width=8)
    d.ellipse([336, 536, 364, 564], fill=(200, 40, 36), outline=INK, width=3)
    SV.flow(img, t, (640, 930), (520, 560), kind="gas", strength=0.8, spread=180, n=40, seed=4)
    SV.flow(img, t, (640, 930), (900, 1200), kind="gas", strength=0.5, spread=160, n=24, seed=5)
    SV.callout(img, 634, 924, 790, 700, "CRACKED NUT", clamp((t - 0.5) / 0.4), col=(255, 200, 90))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 5 impact: the blast punches out one wall, the floors above drop
T_IMP = 0.5
def s_impact(t, D):
    img = estate_set("dawn", 13, horizon=1870).render(t, D, move="rise", amount=0.5)
    FH, GW, BW = 150, 200, 250
    x0 = 160
    by = 860 + (BLAST - 0.5) * FH
    a = t - T_IMP
    ad = a if a < T_DROP else T_DROP + (a - T_DROP) * 0.4      # the close-up: the floors above sag, then drop
    tower(img, x0, by, FH, GW, BW, a=ad if a >= 0 else None, nb=3)
    blast(img, x0, by, FH, GW, BW, a, s=1.4)
    if a > T_DROP:
        f = BLAST - drop_at(ad)
        FX.dust_burst(img, x0 + (GW + BW) / 2, by - f * FH, (a - T_DROP), s=0.6, col="dust", seed=8, width=0.9, life=3.0)
    img = FX.impact_frame(img, a - 0.02, x0 + (GW + BW) / 2, by - BLAST * FH + FH * 0.5, hot_r=420)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 6 collapse: smashing every floor below to the ground
def s_collapse(t, D):
    img = estate_set("dawn", 15).render(t, D, move="pan_right", amount=0.5)
    x0, by, FH, GW, BW = 150, 1240, 62, 130, 150
    a = t + 1.25
    tower(img, x0, by, FH, GW, BW, a=a, nb=4)
    collapse_fx(img, x0, by, FH, GW, BW, a, s=1.6)
    ST.stamp(img, "rp_car2", lambda L: _car(L, 880, 1262))
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 7 twist: the real killer wasn't the gas (freeze)
def s_twist(t, D):
    img = estate_set("dawn", 17).render(t, D, move="push")
    x0, by, FH, GW, BW = 300, 1240, 36, 80, 92
    a = 0.95 + min(t, 0.25)
    tower(img, x0, by, FH, GW, BW, a=a)
    collapse_fx(img, x0, by, FH, GW, BW, a, s=0.9)
    img = SV.freeze(img, clamp((t - 0.25) / 0.3) * 0.75)
    bt = by - BLAST * FH + drop_at(a) * FH
    SV.callout(img, x0 + GW, bt - FH * 2, 760, 640, "NO STEEL FRAME", clamp((t - 0.6) / 0.4), col=(255, 120, 100))
    SV.callout(img, x0 + GW + BW * 1.6, by - BLAST * FH + FH * 0.5, 760, 1000, "ONE WALL GONE", clamp((t - 1.2) / 0.4))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 8 x-ray: stacked slabs, walls holding up floors
def s_xray(t, D):
    out = estate_set("dawn", 19).render(t, D, move="pan_left", amount=0.4)
    x0, by, FH, GW, BW = 300, 1240, 36, 80, 92
    tower(out, x0, by, FH, GW, BW, a=None)
    inside = Image.new("RGBA", (W, H), (14, 26, 50, 255))
    d = ImageDraw.Draw(inside)
    cyan = (150, 220, 255)
    wall_x = [x0, x0 + GW, x0 + GW + BW, x0 + GW + BW * 2, x0 + GW + BW * 3, x0 + GW + BW * 4, x0 + GW + BW * 5, x0 + GW + BW * 6]
    gap = 3 + 3 * ease(clamp((t - 0.6) / 0.8))           # the panels part slightly: no frame, only joints
    for f in range(1, FLOORS + 1):
        yt = by - f * FH
        d.rectangle([x0 - 6, yt + FH - 8, wall_x[-1] + 6, yt + FH - 1], fill=(230, 245, 255), outline=INK, width=2)       # floor slab
        for k, wx in enumerate(wall_x):
            hot = f == BLAST and k == 0
            d.rectangle([wx - 7, yt + gap, wx + 7, yt + FH - 8 - gap * 0.3], fill=(255, 110, 80) if hot else (150, 215, 255),
                        outline=INK, width=2)
    if t > 0.4:
        SV.flow(inside, t, (x0 + GW, by - FLOORS * FH), (x0 + GW, by), kind="air", strength=0.6, spread=12, n=24, seed=3)
        SV.flow(inside, t, (x0 + GW + BW * 3, by - FLOORS * FH), (x0 + GW + BW * 3, by), kind="air", strength=0.5, spread=12, n=20, seed=4)
    img = SV.xray(out, inside, clamp(t / 0.35))
    SV.callout(img, x0 + 2, by - BLAST * FH + FH * 0.5, 700, 1080, "LOAD-BEARING PANEL", clamp((t - 0.9) / 0.4), col=(255, 160, 140))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 9 newspaper: the joints, found when it came down
def _joint(L):
    d = ImageDraw.Draw(L)
    # the floor slab across the top, the wall panel below it on the left, the open room beyond in shadow
    d.rectangle([-20, 1300, W + 20, H], fill=(110, 104, 96))
    d.rectangle([640, 700, W + 20, 1300], fill=(70, 64, 60), outline=INK, width=6)
    d.rectangle([-20, 560, W + 20, 700], fill=(164, 162, 156), outline=INK, width=8)
    d.rectangle([-20, 684, W + 20, 700], fill=(130, 128, 124))
    d.rectangle([-20, 700, 640, 1300], fill=(176, 174, 166), outline=INK, width=8)
    d.rectangle([600, 700, 640, 1300], fill=(150, 148, 140))
    for k in range(4):
        d.line([(40 + k * 150, 1000 + (k % 2) * 60), (90 + k * 150, 1090)], fill=(140, 138, 130), width=4)
    # the joint pocket where concrete should be: a wad of newspaper fills it
    d.rectangle([180, 700, 630, 990], fill=(36, 34, 32), outline=INK, width=8)
    wad = [(196, 978), (204, 800), (240, 724), (320, 742), (390, 716), (470, 738), (540, 718), (612, 760), (620, 976), (520, 960), (400, 984), (290, 962)]
    d.polygon(wad, fill=(234, 228, 206), outline=INK, width=6)
    d.rectangle([250, 770, 470, 806], fill=(50, 48, 46))                    # a headline
    d.rectangle([490, 776, 580, 806], fill=(90, 88, 84))
    d.rectangle([250, 900, 360, 950], fill=(160, 156, 146), outline=INK, width=2)   # a photo block
    for k in range(6):
        y = 826 + k * 14
        d.line([(250 + k * 2, y), (590 - k * 6, y - 4)], fill=(110, 106, 98), width=6)
    for k in range(3):
        d.line([(380 + k * 40, 900 + k * 14), (590 - k * 10, 896 + k * 14)], fill=(110, 106, 98), width=6)
    d.line([(390, 716), (420, 970)], fill=(196, 190, 170), width=5)          # crumple folds
    d.line([(540, 718), (500, 968)], fill=(196, 190, 170), width=5)
    d.line([(204, 860), (360, 880)], fill=(196, 190, 170), width=4)
    # the empty bolt hole
    d.ellipse([70, 1080, 140, 1150], fill=(26, 26, 26), outline=INK, width=6)
    # rubble on the floor
    for (rx, ry, rr) in ((120, 1310, 60), (300, 1325, 40), (760, 1310, 60), (1000, 1305, 45)):
        d.polygon([(rx - rr, ry), (rx - rr * 0.5, ry - rr * 0.8), (rx + rr * 0.6, ry - rr * 0.6), (rx + rr, ry)], fill=CONC, outline=INK)


def s_paper(t, D):
    img = ST.interior_set("warehouse", "day", seed=21, floor_y=1300, window=False).render(t, D, move="push")
    ST.stamp(img, "rp_joint", _joint)
    ST.person(img, 850, 1300, 470, ST.look("worker", seed=5), pose=ST.act(t, [(0, "stand"), (0.7, "point")]), facing=-1, t=t,
              light=(400, 600), expression="focused")
    SV.glow(img, 410, 850, 320, (255, 236, 180), 0.35 + 0.1 * math.sin(t * 3))
    SV.callout(img, 105, 1115, 300, 470, "BOLT MISSING", clamp((t - 0.4) / 0.4))
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 3 floor 18: dawn, one lit window high up
def s_floor18(t, D):
    img = estate_set("dawn", 9, horizon=1860).render(t, D, move="rise", amount=0.6)
    x0, by, FH, GW, BW = 170, 1700 + 18 * 8, 64, 110, 140
    tower(img, x0, by, FH, GW, BW, a=None, nb=5)
    y = by - BLAST * FH
    d = ImageDraw.Draw(img)
    d.rectangle([x0 + GW + BW * 0.12, y + FH * 0.18, x0 + GW + BW * 0.88, y + FH * 0.62], fill=(255, 236, 170), outline=INK, width=4)
    SV.glow(img, x0 + GW + BW * 0.5, y + FH * 0.4, 160, (255, 210, 130), 0.55 + 0.1 * math.sin(t * 4))
    SV.emit_circle(x0 + GW + BW * 0.5, y + FH * 0.4, 40)
    ST.god_rays(img, (1060, 700), (300, 900), (255, 210, 160), n=4, a=20, t=t)
    SV.callout(img, x0 + GW + BW * 0.5, y + FH * 0.4, 700, 560, "FLAT 90", clamp((t - 0.3) / 0.4))
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 7 sag: the floors above lose their support
def s_sag(t, D):
    img = estate_set("dawn", 23, horizon=1860).render(t, D, move="pan_left", amount=0.5)
    x0, by, FH, GW, BW = 150, 2196, 72, 120, 150
    a = 0.45 + t * 0.32                      # slowed: the moment the corner starts to go
    tower(img, x0, by, FH, GW, BW, a=a)
    FX.smoke_plume(img, x0 + (GW + BW) / 2, by - BLAST * FH, t, s=0.6, col="grey", seed=4, age=1.0 + t)
    if a > T_DROP:
        FX.debris(img, x0 + (GW + BW) / 2, by - (BLAST - drop_at(a)) * FH, t % 1.2, n=10, s=0.8, ground=by + 40,
                  kind="concrete", seed=7 + int(t / 1.2), power=0.6)
    SV.callout(img, x0 + GW + BW * 0.6, by - (BLAST + 2.5) * FH + drop_at(a) * FH, 820, 560, "FLOORS 19 TO 22",
               clamp((t - 0.4) / 0.4))
    return ST.grade(img, "dawn")
