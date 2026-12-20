"""The Dona Paz (20 Dec 1987): scene functions. A ferry packed for Christmas, the collision with the tanker Vector in
the Tablas Strait, the burning sea, the X-ray of the overloaded ship, the dawn after."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import mapkit as MK
from severity import W, H, INK, F, ease, clamp, lerp, mix

WHITE, WHITE_D = (236, 234, 224), (190, 192, 186)
RUST, HULL_RED = (150, 92, 52), (140, 40, 34)
TANK, TANK_D = (70, 46, 44), (46, 30, 30)
WARM = (255, 214, 130)
WATER_C = (40, 64, 96)
WL = 1180


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


# ------------------------------------------------------------------ the ferry, side view, bow to the right (scale k)
def _ferry_draw(L, cx, wl, k, night=False, burnt=False):
    d = ImageDraw.Draw(L)
    P = lambda x, y: (cx + x * k, wl + y * k)
    PS = lambda pts: [P(*p) for p in pts]
    win = (255, 170, 80) if burnt else (WARM if night else (70, 90, 110))
    body = mix(WHITE, (60, 50, 50), 0.45) if burnt else WHITE
    body_d = mix(WHITE_D, (40, 30, 30), 0.45) if burnt else WHITE_D
    # funnel, kingposts and mast behind the decks
    d.polygon(PS([(-215, -330), (-205, -440), (-115, -440), (-105, -330)]), fill=body, outline=INK, width=max(3, int(6 * k)))
    d.rectangle([*P(-210, -425), *P(-110, -405)], fill=(40, 80, 150), outline=INK, width=max(2, int(3 * k)))
    d.rectangle([*P(-210, -445), *P(-110, -432)], fill=(30, 30, 34))
    for x in (300, 352):
        d.rectangle([*P(x - 7, -440), *P(x + 7, -160)], fill=body, outline=INK, width=max(2, int(4 * k)))
    d.rectangle([*P(290, -440), *P(362, -425)], fill=body, outline=INK, width=max(2, int(4 * k)))
    d.line([P(326, -425), P(326, -520)], fill=INK, width=max(2, int(5 * k)))
    d.line([P(326, -500), P(445, -205)], fill=(50, 50, 56), width=max(1, int(3 * k)))
    d.line([P(326, -500), P(-160, -440)], fill=(50, 50, 56), width=max(1, int(3 * k)))
    # upper decks
    d.rectangle([*P(-290, -330), *P(190, -250)], fill=body, outline=INK, width=max(3, int(6 * k)))
    d.polygon(PS([(110, -330), (110, -390), (230, -390), (262, -330)]), fill=body, outline=INK, width=max(3, int(6 * k)))
    d.rectangle([*P(125, -378), *P(236, -352)], fill=(30, 40, 54))
    d.rectangle([*P(-350, -250), *P(310, -160)], fill=body, outline=INK, width=max(3, int(6 * k)))
    d.rectangle([*P(-350, -175), *P(310, -160)], fill=body_d)
    for x in range(-330, 290, 40):
        d.rectangle([*P(x, -232), *P(x + 24, -196)], fill=win, outline=INK, width=max(1, int(3 * k)))
    for x in range(-270, 170, 40):
        d.rectangle([*P(x, -312), *P(x + 24, -280)], fill=win, outline=INK, width=max(1, int(3 * k)))
    # lifeboats on the top deck
    for x in (-250, -110, 20):
        d.rounded_rectangle([*P(x, -356), *P(x + 100, -330)], radius=max(2, int(10 * k)), fill=(230, 120, 40), outline=INK, width=max(2, int(4 * k)))
    # railings
    for y, x0, x1 in ((-250, -350, 310), (-330, -290, 190), (-160, -425, 395)):
        d.line([P(x0, y - 22), P(x1, y - 22)], fill=INK, width=max(1, int(3 * k)))
        for x in range(x0, x1, 30):
            d.line([P(x, y - 22), P(x, y)], fill=INK, width=max(1, int(2 * k)))
    # hull
    hull = PS([(-425, -160), (395, -160), (445, -205), (458, -196), (372, 40), (-395, 40), (-432, -40)])
    d.polygon(hull, fill=body, outline=INK, width=max(3, int(7 * k)))
    d.polygon(PS([(-418, -30), (380, -30), (372, 40), (-395, 40)]), fill=HULL_RED)
    d.polygon(PS([(-400, 10), (376, 10), (372, 40), (-395, 40)]), fill=mix(HULL_RED, (0, 0, 0), 0.35))
    d.line(hull + [hull[0]], fill=INK, width=max(3, int(7 * k)))
    for x in range(-380, 340, 34):
        d.ellipse([*P(x - 7, -102), *P(x + 7, -88)], fill=win, outline=INK, width=max(1, int(2 * k)))
    r = random.Random(4)
    for _ in range(26):                                                       # rust streaks
        x = r.uniform(-400, 380); y0 = r.uniform(-150, -80)
        d.line([P(x, y0), P(x + r.uniform(-2, 2), y0 + r.uniform(30, 90))], fill=RUST, width=max(1, int(r.uniform(2, 5) * k)))
    d.text(P(250, -140), "DOÑA PAZ", font=F("Inter-Black.otf", 30 * k), fill=(40, 60, 50))


def ferry_layer(cx, wl, k, night=False, burnt=False):
    return ST.cached(("ferry", cx, wl, k, night, burnt), lambda: _mk(lambda L: _ferry_draw(L, cx, wl, k, night, burnt)))


def _mk(fn):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fn(L); return ST.texture(L, 0.08, 3)


def decks(cx, wl, k):
    """(x0, x1, foot_y) of the three decks where passengers stand."""
    return [(cx - 410 * k, cx + 380 * k, wl - 160 * k), (cx - 340 * k, cx + 300 * k, wl - 250 * k), (cx - 280 * k, cx + 100 * k, wl - 330 * k)]


def ferry(img, t, cx, wl, k, dx=0, dy=0, ang=0.0, night=False, burnt=False, people=0, lost=None, react=None, rim=WARM, seed=21):
    lay = ferry_layer(cx, wl, k, night, burnt)
    if people or abs(ang) > 0.05:
        lay = lay.copy()
        if people:
            for i, (x0, x1, fy) in enumerate(decks(cx, wl, k)):
                n = int((x1 - x0) / (0.4 * 62 * k) * people)
                ST.crowd(lay, x0, x1, fy, n, 62 * k, seed=seed + i, t=t, col=(24, 22, 28), rim=rim, rows=1,
                         lost=lost, ghost=None if lost else 0.0, react=react)
        if abs(ang) > 0.05:
            lay = lay.rotate(ang, resample=Image.BICUBIC, center=(cx, wl))
    img.alpha_composite(lay, (int(dx), int(dy)))


# ------------------------------------------------------------------ the tanker Vector, bow to the left
def _tanker_draw(L, cx, wl, k):
    d = ImageDraw.Draw(L)
    P = lambda x, y: (cx + x * k, wl + y * k)
    ow = max(3, int(6 * k))
    d.rectangle([*P(150, -210), *P(270, -80)], fill=(214, 208, 196), outline=INK, width=ow)   # aft house
    for x in (165, 205, 240):
        d.rectangle([*P(x, -190), *P(x + 20, -165)], fill=(40, 50, 60), outline=INK, width=max(1, int(2 * k)))
    d.rectangle([*P(195, -270), *P(240, -210)], fill=(30, 30, 34), outline=INK, width=ow)       # funnel
    d.rectangle([*P(195, -255), *P(240, -240)], fill=(200, 160, 40))
    d.line([P(-200, -80), P(-200, -250)], fill=INK, width=max(2, int(5 * k)))                 # mast
    hull = [P(-335, -120), P(-290, -80), P(285, -80), P(300, -95), P(292, 40), P(-262, 40)]
    d.polygon(hull, fill=TANK, outline=INK, width=ow)
    d.polygon([P(-300, -20), P(292, -20), P(292, 40), P(-262, 40)], fill=TANK_D)
    d.line([P(-290, -96), P(150, -96)], fill=(160, 150, 130), width=max(2, int(6 * k)))         # deck pipes
    for x in range(-260, 140, 60):
        d.rectangle([*P(x, -104), *P(x + 30, -88)], fill=(170, 60, 40), outline=INK, width=max(1, int(2 * k)))
    for x in range(-300, 280, 36):
        d.line([P(x, -80), P(x, -96)], fill=INK, width=max(1, int(2 * k)))


def tanker(img, cx, wl, k, dx=0, dy=0):
    lay = ST.cached(("tanker", cx, wl, k), lambda: _mk(lambda L: _tanker_draw(L, cx, wl, k)))
    img.alpha_composite(lay, (int(dx), int(dy)))


# ------------------------------------------------------------------ water and fire on the water
def front_water(img, t, wl, seed=1, a=225, col=WATER_C, fire=0.0):
    lay = Image.new("RGBA", (W, H - wl + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = mix(col, (150, 60, 30), fire)
    pts = [(x, 40 + 10 * math.sin(x / 90 + t * 2.0 + seed) + 5 * math.sin(x / 37 - t * 2.8)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=c + (a,))
    for kk in range(5):
        yy = 120 + kk * 120
        d.line([(x, yy + 8 * math.sin(x / 70 + t * 1.5 + kk)) for x in range(-20, W + 40, 30)],
               fill=mix(c, (255, 200, 120) if fire else (255, 255, 255), 0.3) + (150,), width=4 + kk)
    d.line(pts, fill=mix((220, 236, 246), (255, 170, 80), fire) + (230,), width=7)
    img.alpha_composite(lay, (0, wl - 40))


def sea_fire(img, t, spots, wl):
    """spots: (x, t_start, scale). Flames on the water that grow in from t_start."""
    for i, (x, t0, s) in enumerate(spots):
        a = t - t0
        if a < 0: continue
        g = ease(clamp(a / 0.6))
        FX.fire(img, x, wl + 6, t, s=s * (0.3 + 0.7 * g), seed=10 + i, n=5, w=150)


def stars(img, d, w):
    r = random.Random(3)
    for _ in range(90):
        x = r.uniform(0, w); y = r.uniform(80, 900); rr = r.uniform(1, 3)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(220, 225, 240))


def night_sea(seed=1, mood="night"):
    s = ST.sea_set(mood, seed=seed, horizon=1000)
    if mood == "night":
        s.layers.insert(1, (ST.layer(("stars", seed), stars, tex=0.0), 0.05))
    return s


# ------------------------------------------------------------------ 0 hook: the sea itself on fire
def s_hook(t, D):
    s = night_sea(2, "fire")
    img = s.render(t, D, move="push")
    FX.smoke_plume(img, 560, 1020, t + 3, s=0.9, col="dark", wind=0.3, height=900)
    ferry(img, t, 560, 1150, 0.9, ang=-5, night=True, burnt=True)
    FX.fire(img, 430, 1150 - 0.9 * 330, t, s=0.7, seed=3, n=6, w=160)
    FX.fire(img, 700, 1150 - 0.9 * 250, t, s=0.55, seed=4, n=5)
    SV.glow(img, 540, 1180, 600, (255, 120, 40), 0.55)
    front_water(img, t, WL, seed=1, fire=0.6)
    sea_fire(img, t, [(90, -1, 0.9), (1000, -1, 0.9), (260, -1, 0.55), (560, -1, 0.5), (830, -1, 0.6)], WL + 30)
    ST.dust(img, t, n=50, col=(255, 170, 90), seed=6, region=(0, 300, W, 1200))
    return ST.grade(img, "fire")


# ------------------------------------------------------------------ 1 map
def s_map(t, D):
    return MK.atlas(t, D, 13.0, 121.75, "TABLAS STRAIT, PHILIPPINES",
                    route=[(11.244, 125.004), (11.78, 124.70), (12.35, 123.75), (12.70, 122.60)])


# ------------------------------------------------------------------ 2 stakes: packed and sailing home for Christmas
def lights(img, t, cx, wl, k, dx=0):
    d = ImageDraw.Draw(img)
    cols = [(255, 70, 60), (90, 220, 120), (255, 210, 70), (90, 160, 255)]
    x0, x1 = cx - 420 * k, cx + 440 * k
    top = (cx + 326 * k, wl - 520 * k)
    for j, (xa, ya) in enumerate(((x0, wl - 160 * k), (x1, wl - 200 * k))):     # strings from the mast to bow and stern
        for i in range(18):
            u = (i + 0.5) / 18
            x = lerp(top[0], xa, u) + dx; y = lerp(top[1], ya, u) + 30 * k * math.sin(u * math.pi)
            on = (math.floor(t * 3) + i + j) % 3 != 0
            c = cols[(i + j) % 4]
            rr = 6 * k
            d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c if on else mix(c, (0, 0, 0), 0.6), outline=INK)
            if on: SV.glow(img, x, y, 26 * k, c, 0.35)


def s_stakes(t, D):
    s = night_sea(3, "dusk")
    img = s.render(t, D, move="pan_right", amount=0.8)
    k = 0.82; dx = lerp(-90, 60, t / D); bob = 5 * math.sin(t * 2.2)
    ferry(img, t, 520, 1170, k, dx=dx, dy=bob, night=True, people=1.25, rim=(255, 190, 150))
    lights(img, t, 520, 1170 + bob, k, dx=dx)
    front_water(img, t, 1170, seed=2)
    SV.keep_box([170, 300, 910, 400], 14)
    SV._label(img, 540, 350, "HOME FOR CHRISTMAS", size=56, bg=SV.RED, p=pop(t, 0.2))
    if t > 1.0:
        SV.keep_box([290, 420, 790, 500], 14)
        SV._label(img, 540, 460, "20 DECEMBER 1987", size=44, bg=INK, p=pop(t, 1.0))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 3 packed: licensed 1,518, over 4,000 aboard
def _deck_near(img, d, w):
    d.polygon([(0, 1240), (w, 1240), (w, H), (0, H)], fill=(96, 98, 102), outline=INK)
    for k in range(10):
        y = 1250 + k * k * 8 + k * 20
        d.line([(0, y), (w, y)], fill=(80, 82, 86), width=3 + k // 3)
    for x in range(0, w + 60, 120):
        d.line([(x, 1240), (x + (x - w / 2) * 0.7, H)], fill=(84, 86, 90), width=3)
    d.rectangle([0, 1030, w, 1046], fill=(220, 220, 214), outline=INK, width=4)                # rail
    d.rectangle([0, 1130, w, 1140], fill=(200, 200, 194), outline=INK, width=3)
    for x in range(20, w, 110):
        d.rectangle([x, 1030, x + 12, 1240], fill=(210, 210, 204), outline=INK, width=3)


def _gifts(L):
    d = ImageDraw.Draw(L)
    for x, y, w_, h_, c in ((150, 1246, 120, 80, (200, 40, 40)), (275, 1246, 90, 110, (40, 140, 80)), (840, 1246, 130, 90, (40, 90, 190))):
        d.rectangle([x, y - h_, x + w_, y], fill=c, outline=INK, width=5)
        d.rectangle([x + w_ / 2 - 9, y - h_, x + w_ / 2 + 9, y], fill=(250, 210, 70), outline=INK, width=2)
        d.rectangle([x, y - h_ / 2 - 8, x + w_, y - h_ / 2 + 8], fill=(250, 210, 70), outline=INK, width=2)
        d.ellipse([x + w_ / 2 - 26, y - h_ - 20, x + w_ / 2, y - h_ + 4], outline=(250, 210, 70), width=7)
        d.ellipse([x + w_ / 2, y - h_ - 20, x + w_ / 2 + 26, y - h_ + 4], outline=(250, 210, 70), width=7)


def s_packed(t, D):
    s = ST.Set(night_sea(4, "night").layers + [(ST.layer("decknear", _deck_near, tex=0.12), 0.9)], "night")
    img = s.render(t, D, move="pan_left", amount=0.5)
    ST.crowd(img, -40, 1120, 1236, 22, 330, seed=41, t=t, col=(26, 24, 30), rim=(255, 200, 150), rows=2)
    ST.stamp(img, "gifts", _gifts)
    for i, (x, f) in enumerate(((420, 1), (660, -1))):
        ST.person(img, x, 1250, 440 if i == 0 else 420, ST.look("civilian", seed=60 + i), pose="stand", facing=f,
                  expression="neutral", t=t, light=(255, 210, 160))
    SV.glow(img, 540, 900, 500, (255, 190, 120), 0.18)
    SV.keep_box([270, 300, 810, 580], 20)
    TS = 3.8
    n = SV.count_to(t, 1.5, 1.2, 1518)
    if t > TS:
        n = SV.count_to(t, TS, 1.2, 4000, start=1518)
    lab = "LICENSED FOR" if t <= TS else "ABOARD"
    SV.counter(img, 540, 460, n, label=lab, size=130, col=(255, 90, 70) if t > TS else SV.YEL)
    if t > TS:
        SV._label(img, 540, 330, "OVER", size=40, bg=SV.RED, p=pop(t, TS))
    SV.keep_box([720, 520, 980, 780], 20)
    SV.gauge(img, 850, 650, 110, n / 4300, "CAPACITY", t=t, red_from=1518 / 4300, ticks=("0", "", "", "", "", "FULL x3"))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 4 impact: the tanker, then the fuel ignites
T_HIT = 1.5
T_IGN = 5.23   # set from story timing (seconds into the shot when "ignited" is said)


def s_impact(t, D):
    tig = T_IGN if T_IGN else D - 1.4
    s = night_sea(5, "night")
    img = s.render(t, D, move="push")
    k = 0.76
    a = clamp(t / T_HIT)
    fdx = lerp(-260, 0, ease(a) if t < T_HIT else 1) + (6 * math.sin(t * 30) * math.exp(-(t - T_HIT) * 4) if t > T_HIT else 0)
    tdx = lerp(300, 0, ease(a) if t < T_HIT else 1)
    tanker(img, 830, 1150, 0.85, dx=tdx)
    if t >= tig:
        FX.explosion(img, 650, 1080, t - tig + 0.1, s=1.6, seed=3)
        FX.smoke_plume(img, 700, 1100, t, s=1.0, col="dark", age=t - tig, height=900)
    ferry(img, t, 360, 1175, k, dx=fdx, night=True, people=1.0, react=T_HIT + 0.1, rim=(255, 190, 150),
          lost=(0, W) if t >= tig + 0.25 else None, seed=51)
    if T_HIT <= t:
        FX.sparks(img, 360 + 452 * k + fdx, 1050, t - T_HIT, s=0.9, seed=8)
        if t - T_HIT < 0.9: FX.splash(img, 360 + 440 * k + fdx, 1170, t - T_HIT, s=0.3, seed=9)
    if t >= tig:
        for i, x in enumerate((560, 720, 880, 420, 1000)):
            ag = t - tig - 0.25 - i * 0.12
            if ag > 0: FX.fire(img, x, 1150, t, s=min(1.0, 0.3 + ag * 1.2) * (0.9 if i < 3 else 0.6), seed=20 + i, n=5)
    front_water(img, t, WL, seed=3, fire=clamp((t - tig) / 0.6) * 0.6 if t > tig else 0.0)
    if 2.1 < t < tig:
        SV.keep_box([170, 300, 910, 560], 20)
        SV.counter(img, 540, 400, SV.count_to(t, 2.3, 1.2, 8800), label="BARRELS OF FUEL", size=130)
    if t >= tig:
        img = FX.impact_frame(img, t - tig, 650, 1080)
    return ST.grade(img, "fire" if t >= tig else "night")


# ------------------------------------------------------------------ 5 spread: burning oil reaches the ferry
def s_spread(t, D):
    s = night_sea(6, "fire")
    img = s.render(t, D, move="pan_left", amount=0.6)
    FX.smoke_plume(img, 820, 1080, t + 2, s=1.1, col="dark", wind=-0.2, height=1000)
    k = 0.68; ang = -lerp(2, 6, t / D)
    front = lerp(1200, 140, ease(clamp(t / (D * 0.75))))                    # the fire front moves left along the water
    ferry(img, t, 470, 1150, k, ang=ang, night=True, burnt=True, people=1.0, rim=(255, 150, 80), react=0.0,
          lost=(front - 40, W + 200) if front < 900 else None, seed=61)
    if front < 900:
        FX.smoke_plume(img, max(front, 240) + 120, 1120, t, s=0.8, col="dark", age=(900 - front) / 400, height=700)
    spots = [(x, (1200 - x) / (1200 - 140) * D * 0.75, 1.0 if i % 2 else 0.8) for i, x in enumerate(range(1080, 60, -130))]
    SV.glow(img, front, 1170, 500, (255, 120, 40), 0.5)
    front_water(img, t, WL, seed=4, fire=0.5)
    sea_fire(img, t, spots, WL + 20)
    return ST.grade(img, "fire")


# ------------------------------------------------------------------ 6 jackets: the empty locker
def _wall(img, d, w):
    d.rectangle([0, 0, w, H], fill=(120, 116, 104))
    for y in range(0, H, 160):
        d.line([(0, y), (w, y)], fill=(98, 94, 84), width=4)
    r = random.Random(2)
    for _ in range(40):
        x = r.uniform(0, w); y = r.uniform(0, H)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(90, 86, 78))
    d.polygon([(0, 1250), (w, 1250), (w, H), (0, H)], fill=(80, 78, 74), outline=INK)


def _locker(L):
    d = ImageDraw.Draw(L)
    d.rectangle([220, 520, 860, 1240], fill=(200, 110, 40), outline=INK, width=9)
    d.rectangle([250, 640, 830, 1210], fill=(30, 26, 26), outline=INK, width=6)                # empty inside
    for y in (800, 980):
        d.rectangle([250, y, 830, y + 14], fill=(140, 80, 30), outline=INK, width=3)          # empty shelves
    for x in range(300, 800, 110):
        d.line([(x, 660), (x, 700)], fill=(170, 170, 170), width=6)                            # empty hooks
        d.arc([x - 16, 690, x + 16, 720], 0, 180, fill=(170, 170, 170), width=6)
    d.polygon([(830, 640), (980, 600), (980, 1250), (830, 1210)], fill=(186, 100, 36), outline=INK, width=7)   # open door
    d.rectangle([250, 540, 830, 620], fill=(250, 240, 220), outline=INK, width=5)
    d.text((540, 580), "LIFE JACKETS", font=F("Inter-Black.otf", 56), fill=(170, 30, 30), anchor="mm")


def s_jackets(t, D):
    s = ST.Set([(ST.layer("wall", _wall, tex=0.12), 0.3)], "tense")
    img = s.render(t, D, move="push")
    ST.stamp(img, "locker", _locker)
    fl = 0.45 + 0.15 * math.sin(t * 13) + 0.1 * math.sin(t * 31)
    SV.glow(img, 1000, 1100, 700, (255, 120, 40), fl)
    FX.smoke_plume(img, 1060, 1300, t + 1, s=0.7, col="dark", wind=-0.4, height=600)
    ST.dust(img, t, n=40, col=(255, 170, 90), seed=8, region=(0, 300, W, 1240))
    img = SV.freeze(img, clamp((t - 0.9) / 0.3) * 0.6)
    SV.callout(img, 540, 900, 540, 430, "NONE FOUND", clamp((t - 1.0) / 0.4), col=SV.RED)
    return ST.grade(img, "fire")


# ------------------------------------------------------------------ 7 sink: gone within two hours
def s_sink(t, D):
    s = night_sea(7, "fire")
    img = s.render(t, D, move="push")
    FX.smoke_plume(img, 560, 1060, t + 4, s=1.2, col="dark", wind=0.25, height=1100)
    p = ease(clamp(t / D))
    ferry(img, t, 560, 1150, 0.9, ang=lerp(-6, -20, p), dy=lerp(0, 200, p), night=True, burnt=True)
    FX.fire(img, 430, 1150 - 0.9 * 330 + lerp(0, 200, p), t, s=0.7, seed=31, n=6, w=160)
    SV.glow(img, 540, 1180, 600, (255, 120, 40), 0.5)
    front_water(img, t, WL, seed=5, fire=0.6)
    sea_fire(img, t, [(90, -1, 0.9), (1000, -1, 0.9), (300, -1, 0.5), (800, -1, 0.55)], WL + 30)
    SV.keep_box([220, 290, 860, 560], 20)
    SV.counter(img, 540, 460, 2, label="HOURS", size=130, col=(255, 90, 70))
    SV._label(img, 540, 330, "WITHIN", size=40, bg=INK, p=pop(t, 0.1))
    return ST.grade(img, "fire")


# ------------------------------------------------------------------ 8 twist: x-ray of the overloaded ferry
def _section(L, cx, wl, k):
    d = ImageDraw.Draw(L)
    P = lambda x, y: (cx + x * k, wl + y * k)
    for y0, y1, x0, x1 in ((-150, 30, -400, 360), (-245, -165, -345, 305), (-325, -255, -285, 185)):
        d.rectangle([*P(x0, y0), *P(x1, y1)], outline=(235, 245, 255), width=5)
        for x in range(x0, x1, 110):
            d.line([P(x, y0), P(x, y1)], fill=(170, 200, 230), width=3)
    r = random.Random(7)
    dots = []
    for y0, y1, x0, x1 in ((-140, 20, -390, 350), (-238, -172, -338, 298), (-318, -262, -278, 178)):
        area = (y1 - y0) * (x1 - x0)
        for _ in range(int(area / 260)):
            dots.append((r.uniform(x0 + 8, x1 - 8), r.uniform(y0 + 8, y1 - 8)))
    r.shuffle(dots)
    for i, (x, y) in enumerate(dots):
        c = (235, 245, 255) if i < len(dots) * 0.36 else (255, 80, 60)
        rr = 6 * k
        X, Y = P(x, y)
        d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=c)


def tickets(img, t, t0):
    if t < t0: return
    r = random.Random(5)
    for i in range(10):
        x0 = r.choice((r.uniform(70, 200), r.uniform(880, 1010))); sp = r.uniform(260, 420); st = t0 + r.uniform(0, 0.8)
        if t < st: continue
        a = t - st
        y = 680 + a * sp
        if y > 1200: continue
        x = x0 + 40 * math.sin(a * 3 + i)
        tk = Image.new("RGBA", (130, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(tk)
        d.rectangle([2, 2, 127, 61], fill=(246, 226, 160), outline=INK, width=3)
        d.line([(96, 4), (96, 60)], fill=INK, width=2)
        d.text((48, 32), "TICKET", font=F("Inter-Black.otf", 22), fill=(120, 40, 30), anchor="mm")
        tk = tk.rotate(25 * math.sin(a * 4 + i), expand=True, resample=Image.BICUBIC)
        img.alpha_composite(tk, (int(x - tk.width / 2), int(y - tk.height / 2)))


def s_twist(t, D):
    s = night_sea(8, "dusk")
    cx, wl, k = 540, 1170, 0.95
    outside = s.render(t, D, move="push")
    ferry(outside, t, cx, wl, k, night=True)
    front_water(outside, t, wl, seed=6)
    inside = s.render(t, D, move="push")
    inside.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 40, 170)))
    ferry(inside, t, cx, wl, k, night=True)
    ST.stamp(inside, ("section", cx), lambda L: _section(L, cx, wl, k))
    inside = SV.blueprint(inside, keep=0.35)
    img = SV.xray(outside, inside, clamp((t - 0.3) / 0.8))
    img = SV.freeze(img, clamp((t - 1.2) / 0.3) * 0.6)
    tickets(img, t, D * 0.45)
    SV.callout(img, cx - 300 * k, wl - 60 * k, 320, 620, "LICENSED: 1,518", clamp((t - 1.3) / 0.4))
    SV.callout(img, cx + 200 * k, wl - 200 * k, 760, 780, "THOUSANDS MORE", clamp((t - 1.8) / 0.4), col=SV.RED)
    SV.callout(img, cx - 60 * k, wl - 290 * k, 600, 510, "NOT ON THE MANIFEST", clamp((t - D * 0.55) / 0.4), col=SV.RED)
    SV.keep_box([170, 300, 910, 400], 14)
    SV._label(img, 540, 350, "THE REAL KILLER", size=58, bg=SV.RED, p=pop(t, 0.1))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 9 toll: dawn, a Christmas present floating
def _present(L):
    d = ImageDraw.Draw(L)
    cx, y = 540, 1150
    d.polygon([(cx - 230, y - 200), (cx + 150, y - 230), (cx + 250, y - 150), (cx + 240, y + 60), (cx - 240, y + 60)], fill=(170, 36, 36), outline=INK, width=8)
    d.polygon([(cx + 150, y - 230), (cx + 250, y - 150), (cx + 240, y + 60), (cx + 140, y + 40)], fill=(120, 24, 26), outline=INK, width=6)
    d.polygon([(cx - 230, y - 200), (cx + 150, y - 230), (cx + 140, y + 40), (cx - 240, y + 60)], fill=(170, 36, 36), outline=INK, width=6)
    d.polygon([(cx - 70, y - 214), (cx - 20, y - 218), (cx - 26, y + 50), (cx - 76, y + 54)], fill=(230, 190, 70), outline=INK, width=4)
    d.polygon([(cx - 236, y - 90), (cx + 144, y - 110), (cx + 143, y - 66), (cx - 238, y - 44)], fill=(230, 190, 70), outline=INK, width=4)
    d.ellipse([cx - 130, y - 290, cx - 40, y - 210], outline=(230, 190, 70), width=14)
    d.ellipse([cx - 40, y - 296, cx + 50, y - 214], outline=(230, 190, 70), width=14)
    d.line([(cx - 210, y - 170), (cx + 120, y - 196)], fill=(200, 70, 70), width=4)
    # a soaked tag
    d.polygon([(cx + 60, y - 60), (cx + 130, y - 70), (cx + 132, y - 20), (cx + 62, y - 10)], fill=(238, 226, 196), outline=INK, width=3)


def s_toll(t, D):
    s = night_sea(9, "dawn")
    img = s.render(t, D, move="pan_left", amount=0.5)
    FX.smoke_plume(img, 860, 1000, t + 6, s=0.6, col="dark", wind=0.4, height=700)
    bob = 8 * math.sin(t * 1.8); tilt = 3 * math.sin(t * 1.3)
    lay = ST.cached("present", lambda: _mk(_present)).rotate(tilt, resample=Image.BICUBIC, center=(540, 1150))
    img.alpha_composite(lay, (0, int(bob)))
    r = random.Random(4); d = ImageDraw.Draw(img)
    for kk in range(5):
        x = 80 + kk * 230 + 20 * math.sin(t + kk); y = WL + 40 + r.uniform(0, 80) + 6 * math.sin(t * 2 + kk)
        if 300 < x < 780: continue
        d.rounded_rectangle([x - 50, y - 9, x + 50, y + 9], radius=6, fill=(110, 80, 56), outline=INK, width=3)
    front_water(img, t, WL, seed=7, a=200)
    ST.god_rays(img, (200, 700), (540, 1200), (255, 210, 170), n=5, a=26, t=t)
    SV.keep_box([220, 280, 860, 560], 20)
    if t < 2.55:
        SV.counter(img, 540, 460, SV.count_to(t, 0.15, 1.0, 4000), label="LIVES LOST", size=130, col=(255, 90, 70))
        SV._label(img, 540, 330, "MORE THAN", size=40, bg=INK, p=pop(t, 0.1))
    else:
        SV.counter(img, 540, 460, SV.count_to(t, 2.55, 0.6, 24), label="SURVIVED", size=130)
    return ST.grade(img, "dawn")
