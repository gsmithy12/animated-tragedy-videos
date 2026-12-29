"""The Centralia mine fire (Centralia, Pennsylvania, from May 1962): scene functions. The borough burned its rubbish
dump, which sat in an old strip-mine pit; the fire got into the anthracite seams and old mine tunnels under the town
and never went out. Carbon monoxide seeped into homes, Route 61 split, a backyard caved into a smoking hole about
150 ft deep (1981). A 1983 study put the cost of putting it out at $663 million; Congress paid to move the town
instead (545 homes and businesses acquired 1985-91). It could burn for up to 250 years. No deaths: no memorial lines."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import mapkit as MK
from severity import W, H, INK, ease, clamp, lerp, mix

PAD = ST.PAD
WL = W + 2 * PAD
SURF = 880                                   # surface line in the cross-section shots
SEAM1 = (SURF + 230, 70)                     # (top y at x=0 of the frame, thickness) of the upper coal seam
SEAM2 = (SURF + 520, 90)
SLOPE = 0.16                                 # seams dip to the right
COAL = (30, 28, 32)
TUN = (14, 12, 16)
EMBER = (255, 120, 40)


OX, OY = 0.0, 0.0                            # how far the near layers moved this frame (set by render())


def render(st, t, D, move="push", amount=1.0, depth=0.6):
    """Render a set and remember where its depth-`depth` layers moved, so drawings on them stay stuck to them."""
    global OX, OY
    p = ease(t / max(D, 0.01))
    dx = {"pan_right": -1, "pan_left": 1}.get(move, 0) * (p - 0.5) * 2 * PAD * 0.8 * amount
    dy = (-(p - 0.5) * 120 * amount) if move == "rise" else 0
    pdy = (-(p - 0.5) * 60 * depth) if move == "push" else 0
    OX, OY = dx * depth, dy * depth + pdy
    return st.render(t, D, move=move, amount=amount)


def seam_y(x, seam):
    return seam[0] + x * SLOPE * 0.5


# ------------------------------------------------------------------ drawing helpers
def _house(d, x, y, hw, hh, col, lit=False, r=None, lw=5):
    """A two-storey wooden coal-town house standing on y."""
    roof = (78, 62, 58)
    d.rectangle([x, y - hh, x + hw, y], fill=col, outline=INK, width=lw)
    d.rectangle([x + hw * 0.78, y - hh, x + hw, y], fill=mix(col, (0, 0, 0), 0.18))
    d.polygon([(x - 12, y - hh), (x + hw / 2, y - hh - hh * 0.42), (x + hw + 12, y - hh)], fill=roof, outline=INK)
    d.line([(x - 12, y - hh), (x + hw / 2, y - hh - hh * 0.42), (x + hw + 12, y - hh)], fill=INK, width=lw)
    d.rectangle([x + hw * 0.62, y - hh - hh * 0.36, x + hw * 0.74, y - hh - hh * 0.12], fill=(120, 70, 60), outline=INK, width=3)
    for i, wx in enumerate((x + hw * 0.16, x + hw * 0.58)):
        for j, wy in enumerate((y - hh * 0.86, y - hh * 0.46)):
            on = lit and ((i + j) % 2 == 0)
            d.rectangle([wx, wy, wx + hw * 0.24, wy + hh * 0.24], fill=(255, 214, 140) if on else (58, 66, 84), outline=INK, width=3)
            d.line([(wx + hw * 0.12, wy), (wx + hw * 0.12, wy + hh * 0.24)], fill=INK, width=2)
    d.rectangle([x - 6, y - hh * 0.2, x + hw + 6, y - hh * 0.17], fill=(110, 90, 70), outline=INK, width=2)   # porch roof
    for px in (x + 4, x + hw / 2, x + hw - 8):
        d.line([(px, y - hh * 0.17), (px, y)], fill=(110, 90, 70), width=5)


def _row(d, x0, x1, y, s=1.0, seed=1, lit=0.4):
    r = random.Random(seed)
    x = x0
    cols = [(176, 150, 120), (150, 160, 172), (196, 186, 162), (150, 124, 112), (170, 178, 150), (200, 200, 196)]
    while x < x1:
        hw = int(r.randint(150, 190) * s); hh = int(r.randint(170, 205) * s)
        _house(d, x, y, hw, hh, r.choice(cols), lit=r.random() < lit, lw=max(3, int(5 * s)))
        x += hw + int(r.randint(16, 34) * s)


def _strata(d, x0, x1, top, bottom):
    """Earth in section: soil, rock bands, two coal seams with old mine tunnels and timber props."""
    d.rectangle([x0, top, x1, bottom], fill=(104, 86, 68))
    d.rectangle([x0, top, x1, top + 14], fill=(70, 92, 50))
    r = random.Random(5)
    for k in range(5):
        yy = top + 70 + k * 180
        d.polygon([(x0, yy), (x1, yy + (x1 - x0) * SLOPE * 0.5), (x1, yy + (x1 - x0) * SLOPE * 0.5 + 90), (x0, yy + 90)],
                  fill=mix((96, 88, 80), (120, 100, 80), k % 2))
    for (sy, th) in (SEAM1, SEAM2):
        a, b = sy - PAD * SLOPE * 0.5, sy + (x1 - PAD) * SLOPE * 0.5
        d.polygon([(x0, a), (x1, b), (x1, b + th), (x0, a + th)], fill=COAL, outline=INK)
        for tx in range(int(x0) + 40, int(x1), 260):                   # tunnels with timber props
            ty = sy + (tx - PAD) * SLOPE * 0.5
            d.rectangle([tx, ty + 8, tx + 170, ty + th - 6], fill=TUN)
            for px in (tx + 14, tx + 84, tx + 154):
                d.line([(px, ty + 8), (px, ty + th - 6)], fill=(120, 84, 50), width=6)
            d.line([(tx, ty + 10), (tx + 170, ty + 10)], fill=(120, 84, 50), width=6)
    for _ in range(60):
        rx, ry = r.uniform(x0, x1), r.uniform(top + 30, bottom)
        d.ellipse([rx - 6, ry - 4, rx + 6, ry + 4], fill=(80, 70, 62))


def section_set(mood="night", seed=1, pit=False):
    """Cross-section: the town on top, the coal seams and old tunnels underneath."""
    def town(img, d, w):
        _row(d, 260, w - 40, SURF, s=0.9, seed=seed, lit=0.5 if mood == "night" else 0.1)
    def under(img, d, w):
        _strata(d, 0, w, SURF, H)
        d.rectangle([0, SURF - 8, w, SURF + 6], fill=(60, 60, 64))          # the road
        for k in range(0, w, 70):
            d.line([(k, SURF - 1), (k + 34, SURF - 1)], fill=(220, 210, 160), width=3)
        if pit:                                                       # the old strip-mine pit with the dump, left
            d.polygon([(0, SURF - 6), (330, SURF - 6), (420, SURF + 250), (0, SURF + 250)], fill=(52, 46, 42), outline=INK)
            for k in range(9):
                rx = 60 + k * 36
                d.polygon([(rx, SURF + 250), (rx + 20, SURF + 200 - (k % 3) * 16), (rx + 46, SURF + 250)], fill=(110, 100, 86), outline=INK)
    layers = [(ST.sky(mood, seed, 0.45), 0.0), (ST.ridge(SURF - 120, 90, mix((40, 46, 74) if mood == "night" else (140, 150, 170), (0, 0, 0), 0.1), seed, 0.9, edge_a=30, tex=0.08), 0.15),
              (ST.layer(("town", seed, mood), town), 0.6), (ST.layer(("under", pit), under), 0.6)]
    return ST.Set(layers, mood)


def burn(img, t, x0, x1, seam=SEAM1, s=1.0, seed=1):
    """The coal seam burning between frame x0 and x1: a red glow inside it and small flames in the tunnels."""
    if x1 <= x0: return
    sy, th = seam
    r = random.Random(seed)
    d = ImageDraw.Draw(img)
    for x in range(int(x0) - 200, int(x1), 46):
        y = sy + x * SLOPE * 0.5 + th * 0.5
        fl = 0.6 + 0.4 * math.sin(t * 9 + x * 0.05)
        d.rectangle([x + OX, y - th * 0.3 + OY, x + 40 + OX, y + th * 0.3 + OY], fill=mix(COAL, EMBER, 0.55 * fl))
    for x in range(int(x0) - 170, int(x1), 150):
        y = sy + x * SLOPE * 0.5 + th * 0.5
        SV.glow(img, x + OX, y + OY, 90 * s, (255, 110, 40), 0.55)
        SV.emit_circle(x + OX, y + OY, 26 * s)
    for x in range(int(x0) + 60 - 260, int(x1) - 20, 260):
        y = sy + x * SLOPE * 0.5 + th - 8
        FX.fire(img, x + OX, y + OY, t, s=0.28 * s, seed=seed + x % 997, n=4, w=130, embers=False)


def crack(img, x, y, p, w=260, seed=3):
    """A jagged split opening across the ground at (x, y); p 0..1."""
    if p <= 0: return
    r = random.Random(seed)
    d = ImageDraw.Draw(img)
    x, y = x + OX, y + OY
    n = 9
    top = [(x - w / 2 + w * k / (n - 1), y - r.uniform(0, 8)) for k in range(n)]
    bot = [(px + r.uniform(-6, 6), py + 10 + 26 * p * math.sin(math.pi * k / (n - 1))) for k, (px, py) in enumerate(top)]
    d.polygon(top + bot[::-1], fill=(12, 8, 8), outline=INK)
    SV.glow(img, x, y + 12, 120 * p, (255, 110, 40), 0.35 * p)


# ------------------------------------------------------------------ 0 hook: the road splits over the burning seams
T_HOOK = 0.7
def s_hook(t, D):
    img = render(section_set("night", 3), t, D, move="push")
    burn(img, t, 0, W, SEAM1, seed=1)
    burn(img, t, 0, W, SEAM2, s=1.2, seed=2)
    a = t - T_HOOK
    crack(img, 560, SURF, ease(clamp(a / 0.5)), w=300)
    FX.smoke_plume(img, 560, SURF, t, s=0.9, col="white", seed=4, wind=0.25, height=700, age=max(0.0, a) + 0.01 if a > 0 else 0.0)
    FX.smoke_plume(img, 250, SURF, t, s=0.55, col="grey", seed=7, wind=0.3, height=600, age=1.5 + t)
    if a > 0:
        FX.ground_shock(img, 560, SURF, a, s=1.0)
        FX.debris(img, 560, SURF - 10, a, n=14, s=0.7, ground=SURF + 6, kind="concrete", seed=5, power=0.8)
    img = FX.impact_frame(img, a - 0.02, 560, SURF, hot_r=300)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 1 map
def s_map(t, D):
    return MK.atlas(t, D, 40.8043, -76.3402, "CENTRALIA, PA, USA", year=1962)


# ------------------------------------------------------------------ 2 stakes: over a thousand people lived on top
def street_set(mood="day", seed=5, y=1240, houses=True):
    def town(img, d, w):
        _row(d, -20, w + 20, y - 40, s=1.75, seed=seed, lit=0.2)
    def road(img, d, w):
        d.rectangle([0, y - 40, w, y + 10], fill=(150, 146, 136), outline=INK, width=4)      # pavement
        d.rectangle([0, y + 10, w, H], fill=(70, 70, 74))
        for k in range(0, w, 160):
            d.rectangle([k, y + 160, k + 80, y + 172], fill=(230, 220, 170))
    L = [(ST.sky(mood, seed, 0.5), 0.0), (ST.ridge(y - 380, 110, (110, 120, 120), seed, 0.9, edge_a=30, tex=0.08, trees=30), 0.15)]
    if houses: L.append((ST.layer(("street_t", seed, y), town), 0.55))
    L.append((ST.layer(("street_r", y), road), 0.8))
    return ST.Set(L, mood)


def s_stakes(t, D):
    img = render(street_set("day", 5), t, D, move="pan_right", amount=0.6)
    ST.crowd(img, 80, 1000, 1250, 10, 330, seed=4, t=t, rim=(255, 230, 190), rows=2)
    SV.keep_box([230, 330, 850, 630], 20)
    SV.counter(img, 540, 470, SV.count_to(t, 0.1, 1.0, 1017), label="RESIDENTS IN 1980", size=140)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 3 dump: the rubbish burning in the old strip-mine pit
FIRE_Y = 1220
def pit_set(seed=7):
    def far(img, d, w):
        d.polygon([(0, 900), (w * 0.3, 760), (w * 0.6, 840), (w, 740), (w, 1000), (0, 1000)], fill=(70, 74, 86), outline=INK)
    def pit(img, d, w):
        d.rectangle([0, 960, w, H], fill=(84, 72, 62))
        d.polygon([(0, 980), (300, 980), (420, 1180), (w - 420, 1180), (w - 300, 980), (w, 980), (w, H), (0, H)], fill=(96, 84, 72))
        d.polygon([(300, 980), (420, 1180), (w - 420, 1180), (w - 300, 980)], fill=(56, 48, 44), outline=INK)
        r = random.Random(3)
        for k in range(22):                                          # rock ledges on the pit walls
            x = r.uniform(310, w - 310); y = r.uniform(990, 1160)
            d.line([(x - 40, y), (x + 40, y + 6)], fill=(40, 34, 30), width=4)
        d.rectangle([420, 1180, w - 420, 1300], fill=(64, 56, 50))
        for k in range(18):                                          # the rubbish heaps
            x = 450 + k * ((w - 900) / 18); hh = r.uniform(30, 80)
            c = r.choice([(130, 120, 100), (90, 86, 80), (150, 130, 90), (110, 100, 110)])
            d.polygon([(x - 50, 1250), (x, 1250 - hh), (x + 60, 1250)], fill=c, outline=INK)
        d.rectangle([0, 1300, w, H], fill=(92, 82, 70))
        # the black coal showing in the pit wall, right: the seam
        d.polygon([(w - 410, 1150), (w - 330, 1010), (w - 300, 1030), (w - 380, 1170)], fill=COAL, outline=INK)
    return ST.Set([(ST.sky("dusk", seed, 0.5), 0.0), (ST.layer(("pitfar",), far), 0.2), (ST.layer(("pit",), pit), 0.7)], "dusk")


def s_dump(t, D):
    img = render(pit_set(), t, D, move="pan_left", amount=0.5, depth=0.7)
    for x, s in ((380, 0.9), (560, 1.1), (730, 0.8)):
        FX.fire(img, x + OX, FIRE_Y + 20 + OY, t, s=s, seed=int(x))
        SV.emit_circle(x + OX, FIRE_Y - 40 + OY, 60)
    FX.smoke_plume(img, 560 + OX, FIRE_Y - 80 + OY, t, s=0.9, col="dark", seed=3, wind=0.3, height=900, age=2 + t)
    for x, sd in ((150, 3), (930, 8)):
        ST.person(img, x + OX, 990 + OY, 380, ST.look("firefighter", seed=sd), pose="stand", facing=1 if x < 540 else -1, t=t,
                  light=(255, 170, 90), light_side=1 if x < 540 else -1, expression="neutral")
    SV.callout(img, 820 + OX, 1080 + OY, 760, 560, "OLD STRIP-MINE PIT", clamp((t - 0.4) / 0.4))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 4 twist: x-ray: the coal under the town
def s_twist(t, D):
    out = render(street_set("dusk", 9, y=SURF + 40), t, D, move="push")
    inside = render(section_set("dusk", 9, pit=True), t, D, move="push")
    burn(inside, t, 0, 260 + 300 * ease(clamp(t / D)), SEAM1, seed=4)
    FX.fire(inside, 200, SURF + 230, t, s=0.5, seed=2)
    img = SV.xray(out, inside, clamp((t - 0.15) / 0.45))
    SV.callout(img, 700, int(SEAM1[0] + 700 * SLOPE * 0.5 + 30), 680, 1500, "COAL SEAM", clamp((t - 2.5) / 0.4), col=(255, 160, 90))
    SV.callout(img, 640, int(SEAM2[0] + 640 * SLOPE * 0.5 + 45), 380, 1700, "OLD MINE TUNNELS", clamp((t - 1.2) / 0.4))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 5 creep: the fire spreads under the houses
def s_creep(t, D):
    img = render(section_set("night", 11, pit=True), t, D, move="pan_right", amount=0.4)
    front = lerp(320, 1080, ease(clamp(t / D))) - OX
    burn(img, t, 0, front, SEAM1, seed=5)
    burn(img, t, 0, front * 0.8, SEAM2, s=1.1, seed=6)
    SV.flow(img, t, (300 + OX, SEAM1[0] + 300 * SLOPE * 0.5 + 35 + OY), (front + OX, SEAM1[0] + front * SLOPE * 0.5 + 35 + OY), kind="fire",
            strength=0.7, spread=20, n=40, seed=2)
    SV.glow(img, front + OX, SEAM1[0] + front * SLOPE * 0.5 + 35 + OY, 160, (255, 140, 60), 0.7)
    FX.smoke_plume(img, 160 + OX, SURF + OY, t, s=0.5, col="grey", seed=9, height=500, age=2 + t)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 6 gas + road: CO seeps into a house, the road splits
T_SPLIT = 2.4
def _bighouse(L):
    d = ImageDraw.Draw(L)
    _house(d, 250, 1120, 580, 560, (176, 150, 120), lit=True, lw=7)
    d.rectangle([250, 1120, 830, 1250], fill=(66, 58, 52), outline=INK, width=6)      # the basement, cut open
    d.rectangle([300, 1140, 400, 1230], fill=(90, 80, 70), outline=INK, width=4)       # the furnace
    d.rectangle([600, 1170, 700, 1240], fill=(110, 96, 80), outline=INK, width=4)      # coal bin


def s_gas(t, D):
    img = render(street_set("night", 13, y=1250, houses=False), t, D, move="push", depth=0.8)
    ST.stamp(img, "cen_bighouse", _bighouse, dx=OX, dy=OY)
    SV.flow(img, t, (520, 1330), (520, 1150), kind="gas", strength=0.9, spread=260, n=50, seed=3)
    SV.flow(img, t, (520, 1180), (520, 640), kind="gas", strength=0.6 * clamp(t / 0.8), spread=220, n=36, seed=4)
    SV.callout(img, 400, 1190, 300, 470, "CARBON MONOXIDE", clamp((t - 0.3) / 0.4), col=(190, 255, 170))
    a = t - T_SPLIT
    if a > 0:
        crack(img, 540, 1400, ease(clamp(a / 0.4)), w=760, seed=8)
        FX.ground_shock(img, 540, 1400, a, s=0.8)
        FX.smoke_plume(img, 700, 1400, t, s=0.6, col="white", seed=6, height=500, age=a)
        SV.callout(img, 820, 1410, 800, 1720, "ROUTE 61", clamp((a - 0.3) / 0.4))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7 impact: a backyard caves into a smoking hole
T_CAVE = 1.05
def yard_set(seed=15):
    def back(img, d, w):
        _row(d, 60, w - 60, 1040, s=1.3, seed=seed, lit=0.3)
    def yard(img, d, w):
        d.rectangle([0, 1040, w, H], fill=(84, 112, 62))
        for k in range(0, w, 46):                                    # the picket fence
            d.rectangle([k, 1000, k + 26, 1090], fill=(226, 222, 210), outline=INK, width=3)
        d.rectangle([0, 1020, w, 1032], fill=(226, 222, 210), outline=INK, width=3)
        d.rectangle([0, 1060, w, 1072], fill=(226, 222, 210), outline=INK, width=3)
        d.line([(PAD + 100, 1180), (PAD + 100, 900)], fill=(110, 90, 70), width=10)      # clothes-line posts and line
        d.line([(PAD + 980, 1200), (PAD + 980, 900)], fill=(110, 90, 70), width=10)
        d.line([(PAD + 100, 910), (PAD + 980, 925)], fill=INK, width=3)
        for k, c in enumerate([(200, 70, 60), (240, 240, 230), (80, 120, 180), (230, 200, 80)]):
            x = PAD + 220 + k * 180
            d.rectangle([x, 914 + k * 2, x + 90, 990 + k * 2], fill=c, outline=INK, width=3)
    return ST.Set([(ST.sky("overcast", seed, 0.5), 0.0), (ST.layer(("yb", seed), back), 0.4), (ST.layer(("yard",), yard), 0.8)], "overcast")


def s_impact(t, D):
    img = render(yard_set(), t, D, move="push", depth=0.8)
    a = t - T_CAVE
    cx, cy = 560 + OX, 1200 + OY
    if a > 0:
        p = ease(clamp(a / 0.35))
        d = ImageDraw.Draw(img)
        rw, rh = 330 * p, 90 * p
        d.ellipse([cx - rw - 30, cy - rh - 10, cx + rw + 30, cy + rh + 14], fill=(96, 76, 56), outline=INK, width=6)   # broken lip
        d.ellipse([cx - rw, cy - rh, cx + rw, cy + rh], fill=(10, 8, 8))
        SV.glow(img, cx, cy + 20, 260 * p, (255, 100, 40), 0.35)
        FX.dust_burst(img, cx, cy, a, s=0.9, col="dust", seed=4, width=1.0, life=2.2)
        FX.debris(img, cx, cy - 10, a, n=18, s=0.8, ground=cy + 60, kind="concrete", seed=6, power=0.9)
        FX.smoke_plume(img, cx, cy, t, s=1.0, col="white", seed=5, wind=0.2, height=900, age=a)
    img = FX.impact_frame(img, a - 0.02, cx, cy, hot_r=380)
    return ST.grade(img, "overcast")


# ------------------------------------------------------------------ 8 deep: the hole in section, 150 ft
def s_deep(t, D):
    img = render(section_set("overcast", 17), t, D, move="rise", amount=0.5)
    burn(img, t, 0, W, SEAM1, seed=7)
    burn(img, t, 0, W, SEAM2, s=1.1, seed=8)
    d = ImageDraw.Draw(img)
    p = ease(clamp(t / 0.9))
    bot = SURF + (1760 - SURF) * p
    d.polygon([(470 + OX, SURF + OY), (650 + OX, SURF + OY), (610 + OX, bot + OY), (510 + OX, bot + OY)], fill=(10, 8, 8), outline=INK)
    FX.smoke_plume(img, 560 + OX, SURF + OY, t, s=0.8, col="white", seed=5, height=800, age=1.5 + t)
    SV.glow(img, 560 + OX, bot + OY, 140, (255, 100, 40), 0.6)
    SV.keep_box([90, 320, 460, 630], 20)
    SV.counter(img, 275, 470, SV.count_to(t, 0.3, 1.0, 150), label="FEET DEEP", size=150)
    return ST.grade(img, "overcast")


# ------------------------------------------------------------------ 9 cost: putting it out, $663 million
def s_cost(t, D):
    img = render(section_set("day", 19), t, D, move="pan_left", amount=0.5)
    burn(img, t, 0, W, SEAM1, seed=9)
    burn(img, t, 0, W, SEAM2, s=1.1, seed=10)
    d = ImageDraw.Draw(img)
    for k, x in enumerate((300 + OX, 560 + OX, 820 + OX)):                          # drill rigs on the surface boring down to the fire
        d.polygon([(x - 40, SURF), (x, SURF - 260), (x + 40, SURF)], outline=(200, 60, 40), width=8)
        d.line([(x, SURF - 260), (x, SURF + 200 * ease(clamp(t / D)) + 40 * k)], fill=(60, 60, 64), width=8)
        d.rectangle([x - 50, SURF - 40, x + 50, SURF], fill=(220, 180, 50), outline=INK, width=4)
    ST.person(img, 430 + OX, SURF + OY, 230, ST.look("worker", seed=3), pose="point", facing=1, t=t, light=(255, 240, 210))
    SV.keep_box([170, 300, 910, 610], 20)
    SV.counter(img, 540, 450, SV.count_to(t, 1.2, 1.2, 663), label="MILLION DOLLARS", size=150)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 10 bought: the houses go, one by one (545)
HXS = [(-20 + k * 200) for k in range(7)]
def _hs(L, k):
    d = ImageDraw.Draw(L)
    r = random.Random(40 + k)
    _house(d, HXS[k], 1200, 180, 330, r.choice([(176, 150, 120), (150, 160, 172), (196, 186, 162), (170, 178, 150)]), lw=6)


def s_bought(t, D):
    img = render(street_set("overcast", 21, y=1240, houses=False), t, D, move="pan_right", amount=0.3, depth=0.8)
    for k in range(7):
        tk = 0.5 + k * (D - 1.2) / 7
        if t < tk:
            ST.stamp(img, f"cen_h{k}", lambda L, k=k: _hs(L, k), dx=OX, dy=OY)
        elif t < tk + 1.6:
            FX.dust_burst(img, HXS[k] + 90 + OX, 1200 + OY, t - tk, s=0.55, col="dust", seed=k, width=0.8, life=1.6)
    x, travel = ST.walk_x(t, 0.0, 1150, -0.9 * 300, 300)
    travel = abs(travel)
    x += OX
    ST.person(img, x, 1245, 290, ST.look("civilian", seed=11), silhouette=True, pose="walk", facing=-1, t=t, travel=travel)
    ST.person(img, x + 110, 1245, 262, ST.look("civilian", seed=12, hair_style="long"), silhouette=True, pose="walk", facing=-1,
              t=t + 0.2, travel=travel)
    SV.keep_box([230, 320, 850, 620], 20)
    SV.counter(img, 540, 460, SV.count_to(t, 2.6, 1.6, 545), label="PROPERTIES BOUGHT", size=140)
    return ST.grade(img, "overcast")


# ------------------------------------------------------------------ 11 years: the empty town, still smoking (the sign)
def _sign(L):
    d = ImageDraw.Draw(L)
    for px in (230, 590):
        d.rectangle([px, 900, px + 22, 1260], fill=(120, 110, 100), outline=INK, width=4)
    d.rectangle([150, 700, 690, 960], fill=(240, 200, 50), outline=INK, width=8)
    d.rectangle([170, 720, 670, 940], outline=INK, width=4)
    f = SV.F(SV.BLACK, 66)
    d.text((420, 785), "DANGER", font=f, fill=(200, 30, 30), anchor="mm")
    d.text((420, 870), "MINE FIRE", font=SV.F(SV.BLACK, 58), fill=INK, anchor="mm")


def s_years(t, D):
    img = render(street_set("overcast", 23, y=1240, houses=False), t, D, move="pan_left", amount=0.5, depth=0.8)
    ST.stamp(img, "cen_sign", _sign, dx=OX, dy=OY)
    for x, sd in ((820, 1), (980, 2), (120, 3)):
        FX.smoke_plume(img, x + OX, 1250 + OY, t, s=0.5, col="white", seed=sd, wind=0.3, height=600, age=2 + t)
    SV.keep_box([700, 330, 1040, 630], 20)
    SV.counter(img, 870, 470, SV.count_to(t, 1.3, 1.2, 250), label="YEARS", size=150)
    return ST.grade(img, "overcast")
