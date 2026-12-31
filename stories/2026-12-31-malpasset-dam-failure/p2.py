"""The St. Francis Dam (1928), PART 2: scene functions. Reuses Part 1's canyon, dam, torrent and cottage (p1.py = the
Part 1 shots.py). The recap collapse, 12 billion gallons, the 140 ft wave, the keeper's cottage, the power house, the
flood to the sea, the toll, the blamed west side, the real killer (the east hillside, an ancient landslide) in an X-ray
cutaway, and the middle section left standing."""
import math, random, os
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import footage as FT
from severity import W, H, INK, ease, clamp, lerp, mix
import p1
from p1 import (canyon, torrent, pan, lab, nt, edge_x, NW, NF, MUD, CON, CON_D, CON_L, RED_R, RED_D, RED_L,
                GRY_R, GRY_D, GRY_L, CREST, FOOT, LEFT, RIGHT, PAD)

T_GO = p1.T_GO
MUDW = ((70, 52, 36), (128, 98, 66), (188, 158, 118))           # muddy flood water
MUDF = ((150, 130, 104), (206, 190, 164), (240, 232, 214))


# ------------------------------------------------------------------ 0 recap hook: the collapse (Part 1's hook shot)
def s_hook(t, D):
    return p1.s_hook(t, D)


# ------------------------------------------------------------------ 0b before midnight: the clock stops at 11:57
def s_clock(t, D):
    k = .5; s = canyon("night", k, 10); img = s.render(t, D, move="push"); _, o = pan(t, D, "push", 1, .9)
    out = t > .55
    if out: img = Image.blend(img, Image.new("RGBA", (W, H), (4, 6, 16, 255)), .4 * clamp((t - .55) / .1))
    for x, y in ((300, 1150), (800, 1170)):
        d = ImageDraw.Draw(img); d.ellipse([x - 13, y - 13 + o, x + 13, y + 13 + o], fill=(50, 52, 66) if out else (255, 232, 160), outline=INK, width=4)
        if not out: SV.glow(img, x, y + o, 130, (255, 206, 120), .8); SV.emit_circle(x, y + o, 16)
    if .55 < t < 1.1: FX.sparks(img, 540, 560 + o, t - .55, n=24, s=1.0)
    SV.stopped_clock(img, 540, 900, 200, 11, 57, cracked=False)
    SV.keep_box([340, 700, 740, 1100], 200)
    lab(img, 540, 1170, "11:57 PM", 64, SV.RED, t, .05)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 1 stakes: 12 billion gallons break loose
def s_stakes(t, D):
    k = .45; s = canyon("night", k, 5, dam=False); img = s.render(t, D, move="push"); _, o = pan(t, D, "push", 1, .5)
    rest, _ = p1._chunks()
    torrent(img, t, 0.95 + t * .5, o)
    ST._paste(img, rest, 0, int(o))
    FX.debris(img, 820, 900 + o, 0.4 + t * .6, n=18, s=1.0, ground=1260, kind="concrete", seed=12)
    SV.keep_box([110, 330, 970, 560], 20)
    v = SV.count_to(t, .25, 1.2, 12e9)
    SV.counter(img, 540, 430, v, label="GALLONS BREAK LOOSE", size=96)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 2 the wave: 140 feet, a ruler beside it
def _ruler(L):
    d = ImageDraw.Draw(L); x = 930; y0, y1 = 1262, 1262 - 760
    d.rectangle([x - 16, y1, x + 16, y0], fill=(236, 226, 196), outline=INK, width=6)
    for i in range(15):
        y = lerp(y0, y1, i / 14); wd = 46 if i % 2 == 0 else 26
        d.line([(x - 16 - wd, y), (x + 16, y)], fill=INK, width=6 if i % 2 == 0 else 4)


def _pines(L):
    d = ImageDraw.Draw(L); r = random.Random(3)
    for x in (120, 250, 360, 470, 600, 700, 790):
        h = r.uniform(130, 190); y = 1250
        d.rectangle([x - 7, y - 40, x + 7, y], fill=(70, 50, 40), outline=INK, width=3)
        for j in range(3):
            q = h * (1 - j * .28); d.polygon([(x - 44 + j * 8, y - 30 - j * h * .25), (x, y - 30 - q), (x + 44 - j * 8, y - 30 - j * h * .25)], fill=nt((52, 78, 58), .45), outline=INK, width=4)


def s_height(t, D):
    s = canyon("night", .45, 6, dam=False); img = s.render(t, D, move="pan_left", amount=.4); dx, _ = pan(t, D, "pan_left", .4, .5)
    fx = lerp(-260, 640, ease(clamp(t / (D + .2))))
    if fx < 900: ST.stamp(img, "pines2", _pines, int(dx), 0)
    ST.stamp(img, "ruler", _ruler)
    hh = lerp(520, 760, ease(clamp(t / 1.1)))
    FX.flood_wave(img, fx, 1262, hh, t, s=1.2, col=NW, foam=NF, seed=7, length=2100)
    for k, (bx, by, q) in enumerate(((240, 900, 60), (520, 1010, 46))):                   # broken blocks of the dam in it
        x = fx - bx; y = by + 22 * math.sin(t * 5 + k * 2); c = [(math.cos(j * 1.05 + t * 2 + k) * q * (1 + .2 * (j % 2)), math.sin(j * 1.05 + t * 2 + k) * q * .85) for j in range(6)]
        ImageDraw.Draw(img).polygon([(x + p, y + r_) for p, r_ in c], fill=nt(CON, .3), outline=INK, width=6)
    v = SV.count_to(t, .3, 1.1, 140)
    SV.keep_box([180, 300, 900, 480], 20)
    SV.counter(img, 540, 380, v, label="FEET HIGH", size=110)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 3 the keeper's cottage, first in its path
T_HIT = 3.5
def s_cottage(t, D):
    s = canyon("night", .45, 4); mv = "push"; img = s.render(t, D, move=mv); _, dy = pan(t, D, mv, 1, .9)
    a = t - T_HIT
    fx = lerp(-700, 40, clamp(t / T_HIT)) if a < 0 else 40 + 900 * a
    if a < .35:
        ST.stamp(img, "cottage", p1._cottage, 0, dy)
        on = a < 0 or int(t * 20) % 2 == 0
        if on:
            for x in (172, 482): SV.glow(img, x, 1090 + dy, 150, (255, 200, 110), .55); SV.emit_circle(x, 1090 + dy, 40)
        d = ImageDraw.Draw(img); lx, ly = 890, 1150
        d.rectangle([lx - 11, ly + 28 + dy, lx + 11, 1258 + dy], fill=(84, 62, 46), outline=INK, width=5)
        d.rounded_rectangle([lx - 22, ly - 44 + dy, lx + 22, ly + 30 + dy], radius=8, fill=(255, 222, 140) if on else (60, 60, 70), outline=INK, width=5)
        if on: SV.glow(img, lx, ly + dy, 190, (255, 200, 110), .6); SV.emit_circle(lx, ly + dy, 26)
    hh = lerp(560, 800, clamp(t / 1.2))
    FX.flood_wave(img, fx, 1262 + dy, hh, t, s=1.25, col=NW, foam=NF, seed=5, length=2400)
    if a > 0:                                                                       # spray thrown over everything
        r = random.Random(6); g = 1 - math.exp(-a * 5); bl = []
        for i in range(26):
            an = r.uniform(-2.9, -.25); sp = r.uniform(140, 560); bl.append((320 + math.cos(an) * sp * g, 1000 + dy + math.sin(an) * sp * g + 380 * a * a, r.uniform(40, 90) * (.5 + .5 * g) * clamp(1.6 - a)))
        FX.toon_cloud(img, bl, NF, outline=6)
        FX.debris(img, 320, 960 + dy, a, n=26, s=1.1, ground=1270, kind="wood", seed=3)
    img = FX.impact_frame(img, a, 320, 1000)
    lab(img, 540, 380, "1/4 MILE BELOW THE DAM", 56, SV.RED, t, .15)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 4 minutes later: the power house is crushed
T_STA = 1.6
def s_station(t, D):
    s = canyon("night", .45, 8, dam=False); img = s.render(t, D, move="pan_left", amount=.5)
    if t < T_STA + .1:
        ST.stamp(img, "station", p1._station)
        for x in (590, 690, 790, 900): SV.glow(img, x, 1010, 120, (255, 200, 110), .5); SV.emit_circle(x, 1010, 30)
    fx = lerp(-160, 1500, clamp(t / (D + .2)) ** .9); hh = lerp(600, 740, clamp(t / 1.2))
    FX.flood_wave(img, fx, 1262, hh, t, s=1.2, col=NW, foam=NF, seed=9, length=2100)
    a = t - T_STA
    if a > 0:
        r = random.Random(4); g = 1 - math.exp(-a * 5); bl = []
        for i in range(24):
            an = r.uniform(-2.9, -.25); sp = r.uniform(120, 520); bl.append((720 + math.cos(an) * sp * g, 930 + math.sin(an) * sp * g + 420 * a * a, r.uniform(34, 80) * (.5 + .5 * g) * clamp(1.5 - a)))
        FX.toon_cloud(img, bl, NF, outline=6)
        FX.debris(img, 700, 860, a, n=26, s=1.1, ground=1260, kind="concrete", seed=9)
        FX.sparks(img, 740, 760, a, n=26, s=1.1)
    lab(img, 540, 380, "POWER HOUSE NO. 2", 60, INK, t, .1)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 5 the flood runs more than 50 miles to the sea
def _valley(img, d, w):
    r = random.Random(2)
    d.polygon([(0, 1000), (w * .55, 960), (w, 930), (w, H), (0, H)], fill=(150, 140, 96), outline=INK, width=5)
    d.polygon([(w * .72, 940), (w, 900), (w, 990), (w * .8, 990)], fill=(70, 130, 170), outline=INK, width=4)   # the ocean, far right
    for i in range(14):                                                               # field furrows to the bottom
        y = 1270 + i * i * 3.4
        d.line([(0, y), (w, y - 20)], fill=(128, 118, 80), width=5)
    for _ in range(150):                                                              # orchard rows
        x = r.uniform(0, w); y = r.uniform(1010, 1880); s = 8 + (y - 1000) / 14
        d.ellipse([x - s, y - s * .8, x + s, y + s * .5], fill=r.choice([(70, 96, 52), (92, 120, 64)]), outline=INK, width=3)


def _farms(L):
    d = ImageDraw.Draw(L)
    for x, y, s in ((300, 1150, 1.0), (640, 1110, .8), (880, 1190, 1.1)):
        d.rectangle([x - 70 * s, y - 80 * s, x + 70 * s, y], fill=(210, 196, 170), outline=INK, width=5)
        d.polygon([(x - 86 * s, y - 76 * s), (x, y - 140 * s), (x + 86 * s, y - 76 * s)], fill=(150, 70, 56), outline=INK, width=5)
        d.rectangle([x - 20 * s, y - 50 * s, x + 20 * s, y], fill=(90, 60, 44), outline=INK, width=4)


def s_sea(t, D):
    lays = [(ST.sky("dawn", 9, .5), 0), (lambda q: ST.clouds(q, "dawn", 9, y0=140, y1=480, n=6, speed=6), .1),
            (ST.layer(("far", 0.0), p1._far(0.0), tex=.1), .25), (ST.layer("valley", _valley, tex=.12), .6)]
    s = ST.Set(lays, "dawn"); img = s.render(t, D, move="pan_right", amount=.5); dx, _ = pan(t, D, "pan_right", .5, .6)
    fx = lerp(-200, 1500, clamp(t / (D + .3)))
    if fx < 900: ST.stamp(img, "farms", _farms, int(dx), 0)
    FX.flood_wave(img, fx, 1262, 400, t, s=1.1, col=MUDW, foam=MUDF, seed=4, length=2400)
    if fx > 300: FX.debris(img, fx - 200, 1120, (t * .9) % 1.2, n=14, s=.9, ground=1262, kind="wood", seed=int(t * .9 / 1.2) + 2)
    ST.god_rays(img, (1000, 300), (400, 1200), (255, 214, 170), n=5, a=24, t=t)
    # the route panel: dam -> Pacific, the line runs as the flood does
    SV.keep_box([90, 300, 990, 560], 22); d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 300, 990, 560], radius=22, fill=(246, 238, 220), outline=INK, width=6)
    g = ease(clamp((t - .15) / 1.6)); x0, x1, y = 170, 910, 470
    for i in range(30):
        u0, u1 = i / 30, (i + .55) / 30
        if u0 < g: d.line([(lerp(x0, x1, u0), y), (lerp(x0, x1, min(u1, g)), y)], fill=SV.RED, width=10)
    d.ellipse([x0 - 18, y - 18, x0 + 18, y + 18], fill=INK); d.ellipse([x1 - 18, y - 18, x1 + 18, y + 18], fill=(70, 130, 170) if g < .98 else SV.RED, outline=INK, width=5)
    f = SV.F(SV.BLACK, 34); d.text((x0 - 30, y + 26), "DAM", font=f, fill=INK); d.text((x1 - 110, y + 26), "PACIFIC", font=f, fill=INK)
    d.text((540, 370), "%d MILES" % int(round(50 * g)) if g < 1 else "MORE THAN 50 MILES", font=SV.F(SV.BLACK, 64), fill=INK, anchor="mm")
    lab(img, 540, 640, "THE SEA · 5:30 AM", 50, SV.RED, t, 1.7)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 6 the toll: a sleeping camp, lights going out
def _camp(L):
    d = ImageDraw.Draw(L)
    for i, x in enumerate((120, 300, 480, 660, 840, 1000)):
        y = 1230 - (i % 2) * 30; s = .9 + .1 * (i % 3)
        d.polygon([(x - 80 * s, y), (x, y - 120 * s), (x + 80 * s, y)], fill=nt((214, 200, 170), .5), outline=INK, width=5)
        d.line([(x, y - 120 * s), (x, y)], fill=nt((150, 130, 100), .5), width=4)
        d.polygon([(x - 18 * s, y), (x, y - 50 * s), (x + 18 * s, y)], fill=(255, 210, 130), outline=INK, width=3)


def s_toll(t, D):
    k = .5; s = canyon("night", k, 11, dam=False); img = s.render(t, D, move="pan_right", amount=.3)
    fx = lerp(-300, 1500, clamp(t / 1.5))
    ST.stamp(img, "camp", _camp)
    for i, x in enumerate((120, 300, 480, 660, 840, 1000)):
        if x > fx - 40: SV.glow(img, x, 1200 - (i % 2) * 30, 90, (255, 200, 110), .5); SV.emit_circle(x, 1200 - (i % 2) * 30, 18)
    FX.flood_wave(img, fx, 1262, 520, t, s=1.1, col=NW, foam=NF, seed=12, length=2600)
    if t > .9:
        img = Image.blend(img, Image.new("RGBA", (W, H), (4, 6, 16, 255)), .35 * clamp((t - .9) / .4))
        SV.keep_box([120, 560, 960, 860], 22)
        v = SV.count_to(t, 1.0, 1.0, 400)
        lab(img, 540, 520, "MORE THAN", 52, INK, t, 1.0)
        SV.counter(img, 540, 700, v, label="PEOPLE KILLED", size=130)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7 the blame: the leaking west side (freeze)
def s_blame(t, D):
    s = p1.abutment("dusk"); mv = "push"; img = s.render(t, D, move=mv); _, dy = pan(t, D, mv, 1, .5)
    p1.leak(img, t, 752, 780 + dy, 1.2, .5)
    ST.god_rays(img, (1000, 200), (300, 1200), (255, 200, 150), n=5, a=26, t=t)
    E = ST.look("official", seed=4, shirt=(84, 74, 64), trousers=(70, 62, 54), head="hat", coat=True)
    ST.person(img, 300, 1240, 420, E, pose=ST.act(t, [(0, "stand"), (.9, "point")]), facing=1, t=t, silhouette=True, rim=(255, 190, 130))
    if t > 1.2:
        img = SV.freeze(img, clamp((t - 1.2) / .25) * .45)
        SV.callout(img, 740, 790 + dy, 520, 560, "BLAMED IN 1928", clamp((t - 1.3) / .3), col=SV.YEL)
    lab(img, 540, 380, "THE WEST SIDE", 60, INK, t, .1)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 8 real photo insert
CLIP = None
INSERT_CREDIT = "Photo: Wikimedia Commons / public domain"
INSERT_LABEL = "THE REAL DAM"
def s_real(t, D):
    global CLIP
    if CLIP is None: CLIP = FT.load_photo("photos/insert.jpg")
    return FT.real_insert(t, D, CLIP, INSERT_CREDIT, INSERT_LABEL)


# ------------------------------------------------------------------ 9 twist: the real killer was the other hillside
def s_twist(t, D):
    k = .3; s = canyon("dusk", k, 8); img = s.render(t, D, move="pan_right", amount=.35); dx, _ = pan(t, D, "pan_right", .35, .5)
    p1.leak(img, t, 262 + dx, 830, 1.2, .5)
    g = ease(clamp((t - .15) / .4)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    zone = [(966, 520), (1080, 420), (1080, 1210), (700, 1210), (690, 1120), (780, 940), (880, 740)]
    pul = .5 + .5 * math.sin(t * 7)
    d.polygon([(x + dx, y) for x, y in zone], fill=(220, 40, 30, int((90 + 60 * pul) * g)), outline=(255, 90, 60, int(255 * g)), width=9)
    for i in range(6):
        y = 640 + i * 95; d.line([(900 - i * 34 + dx, y), (1080 + dx, y - 90)], fill=(255, 130, 90, int(200 * g)), width=6)
    img.alpha_composite(lay); d = ImageDraw.Draw(img); r = random.Random(3)
    for i in range(12):
        ph = (t * .7 + r.random()) % 1; x = 1040 - 40 * r.random() - 300 * ph + dx; y = 700 + 480 * ph + 60 * r.random() - 26 * abs(math.sin(ph * 14)); z = r.uniform(7, 15)
        if g > .3: d.polygon([(x - z, y), (x, y - z), (x + z, y - 2), (x + z * .5, y + z)], fill=GRY_L, outline=INK, width=3)
    SV.callout(img, 250 + dx, 850, 260, 640, "BLAMED", clamp((t + .05) / .2))
    SV.callout(img, 860 + dx, 860, 760, 470, "THE REAL KILLER", clamp((t - .3) / .3), col=(255, 110, 80))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 10 X-ray: an ancient landslide, woken by the lake
SLIP = [(560, 1130), (640, 1190), (760, 1200), (880, 1140), (980, 1020), (1050, 860), (1080, 700)]
T_SLIDE = 3.0


def _hill_x(L):
    d = ImageDraw.Draw(L); r = random.Random(5)
    top = [(540, 560), (700, 520), (860, 430), (1000, 330), (1080, 290)]
    d.polygon(top + [(1080, H), (0, H), (0, 1180), (540, 1180)], fill=GRY_R, outline=INK, width=7)
    for _ in range(80):                                                               # schist bands
        x = r.uniform(0, W); y = r.uniform(600, 1800); q = r.uniform(60, 160)
        if y < 1190 and x < 560: continue
        d.line([(x, y), (x + q, y - q * .45)], fill=r.choice([GRY_D, GRY_L]), width=int(r.uniform(4, 9)))


def _slide_mass(k):
    def mk():
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); r = random.Random(8)
        top = [(560, 560), (700, 520), (860, 430), (1000, 330), (1080, 290)]
        poly = top + [(1080, 700)] + SLIP[::-1][1:]
        d.polygon(poly, fill=(150, 128, 104))
        for _ in range(40):
            x = r.uniform(600, 1070); y = r.uniform(560, 1150); s = r.uniform(10, 26)
            d.ellipse([x - s, y - s * .7, x + s, y + s * .7], fill=r.choice([(120, 100, 82), (176, 156, 128)]), outline=(80, 64, 52), width=3)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.paste(L, (0, 0), m)
        ImageDraw.Draw(out).line(top, fill=INK, width=7)
        return out
    return ST.cached(("slide", k), mk)


def s_xray(t, D):
    s = ST.Set([(ST.sky("dusk", 6, .4), 0), (lambda q: ST.clouds(q, "dusk", 6, y0=120, y1=420, n=5), .1), (ST.layer(("far", 0.3), p1._far(0.3), tex=.1), .3)], "dusk")
    img = s.render(t, D, move="push"); d = ImageDraw.Draw(img)
    wy = 600                                                                           # the full lake behind the dam
    pts = [(x, wy + 6 * math.sin(x / 40 + t * 3)) for x in range(0, 430, 20)]
    d.polygon([(0, 1180)] + pts + [(420, 1180)], fill=(52, 116, 160)); d.line(pts, fill=(200, 232, 244), width=8)
    ST.stamp(img, "hillx", _hill_x)
    a = max(0.0, t - T_SLIDE); m = ease(clamp(a / 1.0)) * 70
    mass = _slide_mass(0).rotate(-6 * m / 70, center=(760, 1200), resample=Image.BICUBIC)
    ST._paste(img, mass, int(-m * 1.0), int(m * .55))
    # the dam's end block, sitting on the slide, tips with it
    blk = [(420, 540), (560, 540 + 0), (580, 1180), (420, 1180)]
    def dm(L):
        q = ImageDraw.Draw(L); q.polygon(blk, fill=CON, outline=INK, width=8)
        for i in range(9): y = 600 + i * 64; q.line([(424, y), (566, y)], fill=CON_D, width=5)
        q.rectangle([410, 520, 580, 548], fill=CON_L, outline=INK, width=5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dm(lay)
    lay = lay.rotate(4 * m / 70, center=(580, 1180), resample=Image.BICUBIC)
    ST._paste(img, lay, int(-m * .3), 0)
    d = ImageDraw.Draw(img)
    pulse = .5 + .5 * math.sin(t * 8)                                                  # the old slip surface
    sl = [(x - m * 1.0 * (1 if x > 560 else 0), y + m * .55 * (1 if x > 560 else 0)) for x, y in SLIP]
    for i in range(len(SLIP) - 1):
        if i % 1 == 0: d.line([SLIP[i], SLIP[i + 1]], fill=(255, 80, 60), width=int(8 + 4 * pulse))
    # water seeping under the dam and along the slip surface (X-ray flow)
    P = [(380, 1100), (470, 1200), (560, 1140)] + SLIP[1:]
    def at(u):
        n = u * (len(P) - 1); k = min(len(P) - 2, int(n)); return lerp(P[k][0], P[k + 1][0], n - k), lerp(P[k][1], P[k + 1][1], n - k)
    r = random.Random(9); reach = clamp(t / 2.2)
    for k in range(40):
        u = ((t * .45 + r.random()) % 1) * reach; x, y = at(u); z = r.uniform(6, 11)
        d.ellipse([x - z, y - z, x + z, y + z], fill=(150, 210, 240), outline=(40, 90, 130), width=3)
    for k in range(3):
        y = 800 + k * 110; q = 30 * ((t * 1.4 + k * .3) % 1); x = 200 + q
        d.polygon([(x, y - 14), (x + 90, y - 14), (x + 90, y - 34), (x + 150, y), (x + 90, y + 34), (x + 90, y + 14), (x, y + 14)], fill=(210, 238, 250), outline=INK, width=5)
    if a > 0:
        FX.dust_burst(img, 760, 1210, a, s=.32, col="dust", seed=5, life=1.6)
        FX.debris(img, 600, 900, a, n=16, s=.9, ground=1250, kind="rock", seed=6)
    SV.callout(img, 880, 800, 700, 640, "ANCIENT LANDSLIDE", clamp((t - .2) / .3), col=(255, 110, 80))
    lab(img, 540, 380, "X-RAY · THE EAST SIDE", 54, INK, t, .05)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 11 aftermath: only the middle left standing
def _tomb(k):
    def mk():
        dam = p1._dam_sprite(k); m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon([(440, CREST - 40), (630, CREST - 40), (636, 700), (610, 820), (628, 960), (600, 1100), (612, FOOT + 40), (470, FOOT + 40), (452, 1000), (470, 880), (446, 720)], fill=255)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0)); out.paste(dam, (0, 0), m); return out
    return ST.cached(("tomb", k), mk)


def _rubble(L):
    d = ImageDraw.Draw(L); r = random.Random(14)
    for _ in range(22):
        x = r.choice([r.uniform(60, 400), r.uniform(680, 1040)]); y = r.uniform(1160, 1250); q = r.uniform(26, 70)
        c = [(x + math.cos(j * 1.1 + r.random()) * q, y + math.sin(j * 1.1 + r.random()) * q * .6) for j in range(6)]
        d.polygon(c, fill=r.choice([CON, CON_D, CON_L]), outline=INK, width=5)


def s_after(t, D):
    s = canyon("dawn", 0.0, 12, dam=False); img = s.render(t, D, move="push", amount=.8); _, o = pan(t, D, "push", .8, .5)
    ST._paste(img, _tomb(0.0), 0, int(o))
    ST.stamp(img, "rubble", _rubble, 0, int(o * .9))
    ST.god_rays(img, (900, 160), (540, 1100), (255, 220, 170), n=6, a=30, t=t)
    ST.dust(img, t, n=50, col=(255, 236, 200))
    ST.person(img, 780, 1250, 380, ST.look("official", seed=3, head="hat", shirt=(90, 80, 70), coat=True), pose=ST.act(t, [(0, "stand"), (1.2, "hands_head")]), facing=-1, t=t, silhouette=True, rim=(255, 210, 150))
    lab(img, 540, 380, "ALL THAT WAS LEFT", 64, SV.RED, t, .2)
    return ST.grade(img, "dawn")
