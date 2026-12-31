"""The Malpasset Dam failure (1959): scene functions. Reuses the St. Francis canyon/dam/torrent helpers (p1.py, p2.py,
copied from stories/2026-12-21 and 2026-12-22), recoloured to Malpasset's grey gneiss. The burst at night, the map,
fifty million cubic metres, the thin crest, the rain filling the lake, the flood down the gorge, Frejus hit, the X-ray of
the rock wedge (fault + foliation), the wedge sliding, the toll among the broken blocks."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import mapkit as MK
from severity import W, H, INK, ease, clamp, lerp, mix
import p1
# Malpasset: grey gneiss on both banks (St. Francis had red rock on one side)
p1.RED_R, p1.RED_D, p1.RED_L = (116, 112, 104), (80, 78, 74), (150, 146, 134)
import p2
from p1 import canyon, torrent, pan, lab, nt, edge_x, NW, NF, CON, CON_D, CON_L, CREST, FOOT, PAD

GN, GN_D, GN_L = (124, 118, 108), (84, 80, 74), (164, 158, 144)        # gneiss
LAKE = ((30, 70, 100), (56, 112, 150), (170, 210, 228))


# ------------------------------------------------------------------ 0 hook: the dam lets go at night
def s_hook(t, D):
    return p1.s_hook(t, D)


# ------------------------------------------------------------------ 1 map
def s_map(t, D):
    return MK.atlas(t, D, 43.512, 6.757, "MALPASSET, FRANCE", year=1959)


# ------------------------------------------------------------------ 2 stakes: 50 million cubic metres above Frejus
def s_stakes(t, D):
    s = canyon("storm", 0.15, 3); mv = "pan_right"
    img = s.render(t, D, move=mv, amount=.5); dx, _ = pan(t, D, mv, .5, .5)
    d = ImageDraw.Draw(img)
    for i in range(16):                                                              # water from the bottom outlet
        ph = (t * 1.6 + i / 16) % 1; X = 540 + dx + 60 * ph; Y = 1050 + 190 * ph * ph; z = 7 + 12 * ph
        d.ellipse([X - z, Y - z, X + z, Y + z], fill=(226, 238, 246), outline=(110, 150, 176), width=3)
    ST.crowd(img, 400 + dx, 600 + dx, CREST - 12, 4, 66, seed=5, t=t, col=(40, 36, 40), rim=(220, 226, 236), rows=1)
    SV.keep_box([150, 690, 930, 960], 20)
    v = SV.count_to(t, .3, 1.1, 50e6)
    SV.counter(img, 540, 800, v, label="CUBIC METRES OF WATER", size=96)
    lab(img, 540, 380, "ABOVE FREJUS", 56, SV.RED, t, 1.3)
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 3 the crest: 1.5 m thick, a man for scale
X0, X1 = 400, 700                                                                  # the crest: 1.5 m = 300 px, a 1.8 m man = 360 px
CY = 880


def _crest_set(img, d, w):
    o = PAD
    d.rectangle([0, CY + 40, X0 + o, H], fill=LAKE[1])                             # the lake, upstream (left)
    for i in range(10):
        y = CY + 70 + i * i * 9; d.line([(0, y), (X0 + o - 10, y + 4)], fill=LAKE[0], width=5)
    # downstream: a long drop into the gorge far below
    d.polygon([(X1 + o, CY), (w, CY + 60), (w, H), (X1 + o + 80, H)], fill=(70, 74, 82))
    r = random.Random(4)
    for _ in range(30):
        y = r.uniform(CY + 120, H); x = r.uniform(X1 + o + 120, w); q = r.uniform(40, 120)
        d.line([(x, y), (x + q, y - q * .4)], fill=(96, 100, 106), width=int(r.uniform(4, 8)))
    d.polygon([(X1 + o + 140, 1600), (w, 1570), (w, H), (X1 + o + 160, H)], fill=(84, 96, 84), outline=INK, width=4)   # the valley floor, far below
    for i in range(5):
        x = X1 + o + 200 + i * 60; d.rectangle([x, 1650 + i * 6, x + 26, 1670 + i * 6], fill=(200, 190, 170), outline=INK, width=2)
    # the wall itself
    body = [(X0 + o, CY), (X1 + o, CY), (X1 + o + 70, H), (X0 + o - 10, H)]
    d.polygon(body, fill=CON)
    for i in range(14):
        y = CY + 70 + i * 82; d.line([(X0 + o - 2, y), (X1 + o + (y - CY) * .06, y)], fill=CON_D, width=5)
    d.polygon([(X1 + o - 50, CY), (X1 + o, CY), (X1 + o + 70, H), (X1 + o - 20, H)], fill=CON_D)
    d.line(body + [body[0]], fill=INK, width=6)
    d.rectangle([X0 + o - 8, CY - 22, X1 + o + 8, CY + 6], fill=CON_L, outline=INK, width=5)       # crest walkway
    for x in range(X0 + o, X1 + o + 1, 50):
        d.rectangle([x - 3, CY - 76, x + 3, CY - 22], fill=CON_D, outline=INK, width=1)
    d.line([(X0 + o - 8, CY - 76), (X1 + o + 8, CY - 76)], fill=INK, width=5)


def s_thin(t, D):
    lays = [(ST.sky("storm", 5, .45), 0), (lambda q: ST.clouds(q, "storm", 5, y0=140, y1=520, n=7, speed=10), .1),
            (ST.layer(("far", 0.2), p1._far(0.2), tex=.1), .25), (ST.layer("crest", _crest_set, tex=.12), .6)]
    s = ST.Set(lays, "storm"); img = s.render(t, D, move="push"); _, o = pan(t, D, "push", 1, .6)
    d = ImageDraw.Draw(img)
    pts = [(x, CY + 52 + o + 8 * math.sin(x / 36 + t * 4)) for x in range(0, X0 + 1, 20)]        # choppy lake surface
    d.polygon([(0, CY + 70 + o)] + pts + [(X0, CY + 70 + o)], fill=LAKE[1]); d.line(pts, fill=LAKE[2], width=7)
    L = ST.look("official", seed=6, head="hat", coat=True, shirt=(70, 66, 60), trousers=(56, 54, 52))
    ST.person(img, 560, CY - 22 + o, 360, L, pose=ST.act(t, [(0, "stand"), (1.0, "point")]), facing=-1, t=t,
              expression="worried", light=(200, 210, 230), rim=(200, 210, 230))
    # dimension: the crest's thickness
    g = ease(clamp((t - .3) / .4)); y = CY + 150 + o
    if g > 0:
        xm = 550; hw = 150 * g
        d.line([(xm - hw, y), (xm + hw, y)], fill=SV.YEL, width=8)
        for sx in (-1, 1):
            x = xm + sx * hw; d.polygon([(x, y), (x - sx * 26, y - 16), (x - sx * 26, y + 16)], fill=SV.YEL)
            d.line([(xm + sx * 150, y - 40), (xm + sx * 150, y + 40)], fill=SV.YEL, width=6)
        if g > .9:
            SV.keep_box([440, y + 30, 660, y + 120], 14)
            SV._label(img, 550, y + 75, "1.5 M", size=60, bg=INK, fg=SV.YEL, p=SV.pop(t, .75))
    lab(img, 540, 380, "THE TOP OF THE DAM", 54, INK, t, .1)
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 4 weeks of rain: the lake rises to the brim
def s_rain(t, D):
    s = canyon("storm", 0.25, 7, floor=False); img = s.render(t, D, move="push", amount=.6); _, o = pan(t, D, "push", .6, .5)
    yw = lerp(1080, CREST + 26, ease(clamp((t - .1) / (D - .4))))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ys = [yw + i * (H - yw) / 30 for i in range(31)]
    left = [(max(0, edge_x(min(y, FOOT), -1) + 14) if y < 1262 else 0, y + o) for y in ys]
    right = [(min(W, edge_x(min(y, FOOT), 1) - 14) if y < 1262 else W, y + o) for y in ys]
    d.polygon(left + right[::-1], fill=LAKE[1])
    for i in range(7):
        y = yw + 40 + i * i * 16
        if y < H: d.line([(edge_x(min(y, FOOT), -1) + 30, y + o), (edge_x(min(y, FOOT), 1) - 30, y + 6 + o)], fill=LAKE[0], width=5)
    a, b = left[0][0], right[0][0]
    pts = [(x, yw + o + 6 * math.sin(x / 30 + t * 5)) for x in range(int(a), int(b) + 1, 16)]
    if len(pts) > 1: d.line(pts, fill=LAKE[2], width=7)
    img.alpha_composite(lay)
    for k in range(9):                                                             # rain rings on the lake
        r = random.Random(k); ph = (t * 1.5 + r.random()) % 1; x = lerp(a + 60, b - 60, r.random()); y = yw + o + 30 + r.random() * 200
        rr = 10 + 50 * ph; ImageDraw.Draw(img).ellipse([x - rr, y - rr * .3, x + rr, y + rr * .3], outline=LAKE[2], width=3)
    frac = SV.needle(t, .4, .2, .97, k=2.5, w=8) if t > .4 else .2
    frac = lerp(.2, .97, ease(clamp((t - .1) / (D - .4))))
    SV.keep_box([360, 210, 720, 560], 20)
    SV.gauge(img, 540, 400, 150, frac, "LAKE LEVEL", t=t, ticks=("LOW", "", "", "", "", "FULL"))
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 5 night: the dam bursts, the flood runs down the gorge
def s_burst(t, D):
    s = canyon("night", .45, 4, dam=False); img = s.render(t, D, move="pan_right", amount=.5)
    fx = lerp(-60, 1500, clamp(t / (D + .2)) ** .9); hh = lerp(560, 720, clamp(t / 1.0))
    FX.flood_wave(img, fx, 1262, hh, t, s=1.2, col=NW, foam=NF, seed=5, length=2100)
    d = ImageDraw.Draw(img)
    for k, (bx, by, q) in enumerate(((330, 760, 74), (610, 930, 56), (820, 800, 50))):          # blocks of the dam in the flood
        x = fx - bx; y = by + 24 * math.sin(t * 5 + k * 2); c = [(math.cos(j * 1.05 + t * 2 + k) * q * (1 + .2 * (j % 2)), math.sin(j * 1.05 + t * 2 + k) * q * .85) for j in range(6)]
        d.polygon([(x + p, y + r_) for p, r_ in c], fill=nt(CON, .3), outline=INK, width=6)
    FX.debris(img, fx - 200, 900, (t * .9) % 1.4, n=16, s=1.0, ground=1262, kind="rock", seed=int(t * .9 / 1.4) + 3)
    lab(img, 540, 380, "2 DECEMBER 1959 · NIGHT", 52, SV.RED, t, .1)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 6 Frejus: the flood reaches the town
T_HIT = 1.5
HOUSES = [(80, 1180, 1.7), (300, 1160, 1.95), (540, 1190, 1.6), (760, 1170, 1.87), (990, 1185, 1.7)]


def _town(L):
    d = ImageDraw.Draw(L)
    for x, y, s in HOUSES:
        w, h = 100 * s, 190 * s
        d.rectangle([x - w, y - h, x + w, y], fill=nt((226, 196, 156), .4), outline=INK, width=6)
        d.polygon([(x - w - 18, y - h), (x, y - h - 70 * s), (x + w + 18, y - h)], fill=nt((176, 88, 60), .4), outline=INK, width=6)
        for wx in (-.5, .5):
            for wy in (.3, .65):
                X, Y = x + wx * w, y - wy * h
                d.rectangle([X - 18, Y - 24, X + 18, Y + 24], fill=(255, 214, 130), outline=INK, width=4)
                d.line([(X - 22, Y - 24), (X - 22, Y + 24)], fill=nt((70, 110, 90), .3), width=6); d.line([(X + 22, Y - 24), (X + 22, Y + 24)], fill=nt((70, 110, 90), .3), width=6)
    d.rectangle([0, 1200, W, 1260], fill=nt((150, 140, 124), .45), outline=INK, width=4)


def s_town(t, D):
    s = canyon("night", .45, 9, dam=False); img = s.render(t, D, move="push", amount=.6); _, o = pan(t, D, "push", .6, .9)
    ST.stamp(img, "town", _town, 0, int(o))
    a = t - T_HIT
    for x, y, sc in HOUSES:                                                        # window light
        if a < .2 or (x > 600 and a < .5):
            SV.glow(img, x, y - 100 * sc + o, 150, (255, 200, 110), .45)
    fx = lerp(-700, 160, clamp(t / T_HIT)) if a < 0 else 160 + 1100 * a
    ST.crowd(img, 180, 1000, 1228 + o, 20, 170, seed=11, t=t, rim=(255, 200, 140), rows=2,
             lost=(-400, fx + 120) if a > -0.05 else None, ghost=None, react=T_HIT - .5)
    FX.flood_wave(img, fx, 1262 + o, lerp(380, 520, clamp(t / 1.2)), t, s=1.2, col=NW, foam=NF, seed=8, length=2400)
    if a > 0:
        r = random.Random(6); g = 1 - math.exp(-a * 5); bl = []
        for i in range(24):
            an = r.uniform(-2.9, -.25); sp = r.uniform(140, 520); bl.append((300 + math.cos(an) * sp * g, 1060 + o + math.sin(an) * sp * g + 380 * a * a, r.uniform(36, 84) * (.5 + .5 * g) * clamp(1.6 - a)))
        FX.toon_cloud(img, bl, NF, outline=6)
        FX.debris(img, 300, 1020 + o, a, n=24, s=1.1, ground=1270, kind="wood", seed=3)
    img = FX.impact_frame(img, a, 320, 1040)
    lab(img, 540, 380, "THE TOWN BELOW THE DAM", 54, SV.RED, t, .1)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7/8 X-ray of the left bank: the wedge
GY = 1000                                                                          # rock surface
DAM_X = 520
WEDGE = [(360, GY), (780, GY), (600, 1230)]                                        # foliation plane (left), fault (right)
T_SLIDE = 2.5


def _rock(L):
    d = ImageDraw.Draw(L); r = random.Random(5)
    d.polygon([(0, GY + 40), (330, GY + 40), (360, GY), (W, GY), (W, H), (0, H)], fill=GN, outline=INK, width=7)
    for i in range(36):                                                            # foliation bands, dipping downstream
        x = -400 + i * 52; d.line([(x, GY + 40), (x + 900, H)], fill=GN_D if i % 3 else GN_L, width=5)
    d.rectangle([0, 0, W, GY - 400], fill=(0, 0, 0, 0))


def _wedge_sprite():
    def mk():
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.polygon(WEDGE, fill=(198, 160, 112))
        r = random.Random(8)
        for i in range(14):
            x = 300 + i * 40; d.line([(x, GY), (x + 300, GY + 520)], fill=(170, 134, 92), width=5)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(WEDGE, fill=255)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.paste(L, (0, 0), m)
        ImageDraw.Draw(out).line(WEDGE + [WEDGE[0]], fill=INK, width=6)
        return out
    return ST.cached("mwedge", mk)


def _dam_x(L):
    d = ImageDraw.Draw(L)                                                          # the thin arch, in section
    body = [(DAM_X - 10, 560), (DAM_X + 10, 560), (DAM_X + 34, GY + 6), (DAM_X - 18, GY + 6)]
    d.polygon(body, fill=CON, outline=INK, width=6)
    d.rectangle([DAM_X - 18, 540, DAM_X + 18, 566], fill=CON_L, outline=INK, width=4)
    return body


def _xray(t, D, slide):
    s = ST.Set([(ST.sky("night", 6, .4), 0), (lambda q: ST.clouds(q, "night", 6, y0=120, y1=420, n=5), .1),
                (ST.layer(("far", 0.45), p1._far(0.45), tex=.1), .3)], "night")
    img = s.render(t, D, move="push", amount=.4)
    d = ImageDraw.Draw(img)
    wy = 584                                                                       # the lake, full to the brim
    pts = [(x, wy + 6 * math.sin(x / 40 + t * 3)) for x in range(0, DAM_X - 8, 16)]
    d.polygon([(0, GY + 40)] + pts + [(DAM_X - 8, GY + 40)], fill=LAKE[1]); d.line(pts, fill=LAKE[2], width=7)
    ST.stamp(img, "mrock", _rock)
    a = max(0.0, t - T_SLIDE) if slide else 0.0
    m = ease(clamp(a / 0.9))
    wdg = _wedge_sprite()
    ST._paste(img, wdg, int(150 * m), int(-40 * m))
    pul = .5 + .5 * math.sin(t * 8); d = ImageDraw.Draw(img)
    d.line([(x + 150 * m, y - 40 * m) for x, y in WEDGE + [WEDGE[0]]], fill=SV.YEL, width=int(6 + 4 * pul))
    d.line([WEDGE[1], WEDGE[2]], fill=(255, 70, 50), width=int(9 + 5 * pul))           # the fault
    d.line([(WEDGE[1][0] + 40, GY - 4), (WEDGE[2][0] - 20, 1300), (WEDGE[2][0] - 60, H)], fill=(255, 70, 50), width=int(5 + 3 * pul))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _dam_x(lay)
    if m > 0:
        lay = lay.rotate(-14 * m, center=(DAM_X, GY), resample=Image.BICUBIC)
    ST._paste(img, lay, int(110 * m), int(-20 * m))
    d = ImageDraw.Draw(img)
    if slide:                                                                      # water forced down the foliation and up under the wedge
        P = [(330, GY + 30), (430, 1080), (520, 1160), (600, 1225), (690, 1140), (760, 1040)]
        def at(u):
            n = u * (len(P) - 1); k = min(len(P) - 2, int(n)); return lerp(P[k][0], P[k + 1][0], n - k), lerp(P[k][1], P[k + 1][1], n - k)
        r = random.Random(9); reach = clamp(t / 1.4)
        for k in range(38):
            u = ((t * .5 + r.random()) % 1) * reach; x, y = at(u); z = r.uniform(6, 11)
            d.ellipse([x - z + 150 * m * u, y - z - 40 * m * u, x + z + 150 * m * u, y + z - 40 * m * u], fill=(150, 210, 240), outline=(40, 90, 130), width=3)
        for k in range(3):                                                         # uplift arrows
            x = 520 + k * 80; q = 30 * ((t * 1.4 + k * .3) % 1); y = 1200 - k * 50 - q
            if m < .5:
                d.polygon([(x - 14, y + 90), (x - 14, y + 30), (x - 34, y + 30), (x, y - 20), (x + 34, y + 30), (x + 14, y + 30), (x + 14, y + 90)], fill=(210, 238, 250), outline=INK, width=5)
        if a > 0:
            FX.dust_burst(img, 760, GY, a, s=.32, col="dust", seed=5, life=1.6)
            FX.debris(img, 640, GY - 60, a, n=18, s=.9, ground=GY + 200, kind="rock", seed=6)
            # the lake breaks through where the dam was
            g = clamp(a / .5); d = ImageDraw.Draw(img)
            d.polygon([(DAM_X - 8, 600), (DAM_X + 40 + 260 * g, GY - 10), (DAM_X - 8, GY - 10)], fill=LAKE[1], outline=INK, width=5)
            FX.toon_cloud(img, [(DAM_X + 40 + 240 * g * u, lerp(640, GY - 20, u), 30 + 30 * g) for u in (0, .25, .5, .75, 1)], NF, alpha=g, outline=5)
        SV.callout(img, 640, 1120, 780, 760, "UPLIFT", clamp((t - .3) / .3), col=(140, 210, 250))
    else:
        if t > 1.9: img = SV.freeze(img, clamp((t - 1.9) / .25) * .5)
        SV.callout(img, 690, 1120, 860, 760, "FAULT", clamp((t - 2.0) / .3), col=(255, 110, 80))
        SV.callout(img, 560, 1080, 250, 1180, "WEDGE", clamp((t - 3.3) / .3), col=SV.YEL)
    lab(img, 540, 380, "X-RAY · THE LEFT BANK", 54, INK, t, .05)
    return ST.grade(img, "night")


def s_wedge(t, D): return _xray(t, D, False)
def s_slide(t, D): return _xray(t, D, True)


# ------------------------------------------------------------------ 9 the toll among the broken blocks
def _blocks(L):
    d = ImageDraw.Draw(L); r = random.Random(21)
    for x, y, q in ((230, 1150, 150), (800, 1170, 170), (520, 1215, 90), (980, 1230, 80), (60, 1236, 70)):
        c = [(x + math.cos(j * 1.05 + r.uniform(-.2, .2)) * q * 1.2, y + math.sin(j * 1.05 + r.uniform(-.2, .2)) * q * .8) for j in range(6)]
        d.polygon(c, fill=CON, outline=INK, width=7)
        d.polygon([c[0], c[1], c[2], (x, y)], fill=CON_D)
        d.line([(x - q * .6, y - q * .2), (x + q * .3, y + q * .3)], fill=CON_D, width=6)
    d.rectangle([0, 1250, W, 1290], fill=(120, 100, 76))


def s_toll(t, D):
    s = canyon("dawn", 0.0, 12, dam=False); img = s.render(t, D, move="pan_left", amount=.3); dx, _ = pan(t, D, "pan_left", .3, .9)
    ST.stamp(img, "mblocks", _blocks, int(dx), 0)
    ST.god_rays(img, (900, 160), (540, 1100), (255, 220, 170), n=6, a=26, t=t)
    ST.person(img, 640 + dx, 1250, 380, ST.look("official", seed=3, head="hat", shirt=(90, 80, 70), coat=True),
              pose=ST.act(t, [(0, "stand"), (1.0, "hands_head")]), facing=-1, t=t, silhouette=True, rim=(255, 210, 150))
    SV.keep_box([120, 500, 960, 820], 22)
    v = SV.count_to(t, .2, 1.1, 423)
    SV.counter(img, 540, 660, v, label="PEOPLE KILLED", size=140)
    return ST.grade(img, "dawn")
