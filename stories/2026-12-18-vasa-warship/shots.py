"""The Vasa (1628): scene functions. Stockholm harbour, the warship seen from the stern as she heels over, the short
maiden voyage, the stability test on the quay, an X-ray of the top-heavy hull, the wreck on the seabed."""
import math, random, os
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import mapkit as MK
from severity import W, H, INK, F, ease, clamp, lerp, mix

WOOD, WOOD_D, WOOD_L = (98, 64, 40), (66, 42, 28), (140, 96, 60)
GOLD, RED, SAIL, SAIL_D = (214, 172, 64), (168, 40, 30), (236, 226, 198), (196, 182, 150)
WATER_C = (52, 92, 128)
WL = 1180                       # waterline of the end-on ship


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


# ------------------------------------------------------------------ the harbour (custom far layer: 1628 Stockholm)
def _skyline(img, d, w):
    r = random.Random(7)
    far, near = (92, 104, 124), (70, 80, 98)
    d.polygon([(0, 1004), (0, 960)] + [(x, 958 + 14 * math.sin(x / 170) + r.uniform(-4, 4)) for x in range(0, w + 40, 40)] + [(w, 1004)], fill=far)
    x = 30
    while x < w:
        bw = r.uniform(30, 70); bh = r.uniform(30, 70)
        d.rectangle([x, 990 - bh, x + bw, 1004], fill=near, outline=mix(near, (0, 0, 0), 0.3))
        d.polygon([(x - 4, 990 - bh), (x + bw / 2, 990 - bh - bw * 0.5), (x + bw + 4, 990 - bh)], fill=(84, 62, 58))
        if r.random() < 0.14:                                    # church spire
            sx = x + bw / 2
            d.rectangle([sx - 10, 990 - bh - 70, sx + 10, 990 - bh], fill=near)
            d.polygon([(sx - 12, 990 - bh - 70), (sx, 990 - bh - 160), (sx + 12, 990 - bh - 70)], fill=(60, 86, 80))
        x += bw + r.uniform(2, 16)
    cx = w * 0.42                                                # the castle with its tall tower
    d.rectangle([cx - 140, 900, cx + 140, 1004], fill=(110, 104, 100), outline=INK, width=3)
    d.rectangle([cx - 26, 790, cx + 26, 900], fill=(118, 110, 104), outline=INK, width=3)
    d.polygon([(cx - 30, 790), (cx, 720), (cx + 30, 790)], fill=(60, 86, 80), outline=INK)
    for k in range(6):
        d.rectangle([cx - 120 + k * 46, 930, cx - 104 + k * 46, 950], fill=(255, 220, 150))


def harbour_set(mood="day", seed=3, quay=False):
    s = ST.sea_set(mood, seed=seed, horizon=1000)
    s.layers.insert(2, (ST.layer(("skyline", mood), _skyline, tex=0.1), 0.15))
    return s


def front_water(img, t, wl, seed=1, a=215, col=WATER_C):
    """Water in front of the hull: the part of the ship below the waterline shows dimly through it."""
    lay = Image.new("RGBA", (W, H - wl + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(x, 40 + 12 * math.sin(x / 90 + t * 2.2 + seed) + 6 * math.sin(x / 37 - t * 3.1)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=col + (a,))
    for k in range(5):
        yy = 120 + k * 120
        d.line([(x, yy + 8 * math.sin(x / 70 + t * 1.6 + k)) for x in range(-20, W + 40, 30)], fill=mix(col, (255, 255, 255), 0.25) + (150,), width=4 + k)
    d.line(pts, fill=(220, 236, 246, 230), width=7)
    img.alpha_composite(lay, (0, wl - 40))


def quay(img, x0, x1, top=1235):
    d = ImageDraw.Draw(img)
    d.polygon([(x0, top), (x1, top), (x1 + 30, H), (x0, H)], fill=(96, 90, 84), outline=INK, width=6)
    r = random.Random(5)
    for row in range(8):
        y = top + 12 + row * 70
        off = 0 if row % 2 else 50
        for x in range(int(x0) - 100 + off, int(x1) + 30, 110):
            d.rectangle([x, y, x + 100, y + 62], fill=mix((112, 104, 96), (70, 66, 62), r.random() * 0.5), outline=(60, 56, 52), width=3)
    d.rectangle([x0, top - 10, x1 + 4, top + 8], fill=(134, 126, 116), outline=INK, width=4)


# ------------------------------------------------------------------ the ship seen from the stern (rotates as she heels)
def _ship_end_draw(L, cx, wl, sails=True):
    d = ImageDraw.Draw(L)
    # masts and rigging (behind the hull castle)
    top = wl - 980
    d.polygon([(cx - 14, wl - 300), (cx - 8, top), (cx + 8, top), (cx + 14, wl - 300)], fill=(120, 84, 52), outline=INK, width=4)
    for sx in (-1, 1):                                       # shrouds
        for k in range(5):
            d.line([(cx + sx * (190 + k * 8), wl - 300), (cx + sx * 12, wl - 700 - k * 10)], fill=(50, 40, 30), width=3)
    yards = [(wl - 470, 300, 210), (wl - 720, 220, 160), (wl - 900, 130, 90)]
    for i, (yy, hw, sh) in enumerate(yards):
        if sails:
            bel = 40 - i * 8
            d.polygon([(cx - hw, yy), (cx + hw, yy), (cx + hw - 14, yy + sh), (cx, yy + sh + bel), (cx - hw + 14, yy + sh)], fill=SAIL, outline=INK, width=5)
            d.polygon([(cx - hw + 14, yy + sh), (cx, yy + sh + bel), (cx + hw - 14, yy + sh), (cx + hw - 30, yy + sh * 0.6), (cx - hw + 30, yy + sh * 0.6)], fill=SAIL_D)
            for k in (-1, 0, 1):
                d.line([(cx + k * hw * 0.5, yy + 6), (cx + k * hw * 0.48, yy + sh - 4)], fill=SAIL_D, width=3)
        else:
            d.rounded_rectangle([cx - hw * 0.9, yy - 4, cx + hw * 0.9, yy + 24], radius=12, fill=SAIL_D, outline=INK, width=3)
        d.rounded_rectangle([cx - hw - 10, yy - 9, cx + hw + 10, yy + 7], radius=6, fill=(110, 76, 48), outline=INK, width=4)
    d.polygon([(cx + 8, top + 4), (cx + 120, top + 24), (cx + 8, top + 44)], fill=(40, 90, 170), outline=INK, width=3)
    d.line([(cx + 8, top + 24), (cx + 110, top + 24)], fill=(250, 210, 40), width=8)
    # hull: wide below the water, narrowing above it (tumblehome), then the tall stern castle
    hull = [(cx, wl + 200), (cx - 170, wl + 150), (cx - 216, wl + 20), (cx - 206, wl - 140), (cx - 178, wl - 300),
            (cx - 150, wl - 300), (cx - 136, wl - 510), (cx - 90, wl - 560), (cx, wl - 575), (cx + 90, wl - 560),
            (cx + 136, wl - 510), (cx + 150, wl - 300), (cx + 178, wl - 300), (cx + 206, wl - 140), (cx + 216, wl + 20),
            (cx + 170, wl + 150)]
    d.polygon(hull, fill=WOOD, outline=INK, width=7)
    d.polygon([(cx + 60, wl + 190), (cx + 170, wl + 150), (cx + 216, wl + 20), (cx + 206, wl - 140), (cx + 178, wl - 300),
               (cx + 150, wl - 300), (cx + 136, wl - 510), (cx + 100, wl - 548), (cx + 110, wl - 300), (cx + 150, wl - 140),
               (cx + 150, wl + 20)], fill=WOOD_D)                 # cel shade on the right
    for k in range(9):                                       # planks
        y = wl + 150 - k * 52
        hw = 200 if k < 6 else 176
        d.line([(cx - hw + 10, y), (cx + hw - 10, y)], fill=WOOD_L if k % 2 else WOOD_D, width=3)
    d.rectangle([cx - 120, wl - 520, cx + 120, wl - 300], fill=(150, 40, 34), outline=INK, width=5)   # painted red stern
    for row, yy in enumerate((wl - 470, wl - 400)):          # stern windows with warm light
        for k in range(-2, 3):
            x = cx + k * 44
            d.rounded_rectangle([x - 15, yy - 18, x + 15, yy + 18], radius=6, fill=(255, 214, 130), outline=GOLD, width=4)
    d.ellipse([cx - 52, wl - 360, cx + 52, wl - 310], fill=GOLD, outline=INK, width=4)                # the royal crest
    d.polygon([(cx - 28, wl - 336), (cx, wl - 356), (cx + 28, wl - 336), (cx, wl - 318)], fill=(40, 90, 170))
    for sx in (-1, 1):                                       # gold carvings at the corners
        d.line([(cx + sx * 132, wl - 305), (cx + sx * 126, wl - 510)], fill=GOLD, width=10)
        d.ellipse([cx + sx * 128 - 16, wl - 530, cx + sx * 128 + 16, wl - 498], fill=GOLD, outline=INK, width=3)
    d.line([(cx - 90, wl - 560), (cx, wl - 575), (cx + 90, wl - 560)], fill=GOLD, width=9)
    # gun muzzles out of the open gunports, two decks on each side, with the red port lids open above
    for yy, xx in ((wl - 60, 214), (wl - 180, 198)):
        for sx in (-1, 1):
            bx = cx + sx * xx
            d.rectangle([min(bx, bx + sx * 64), yy - 13, max(bx, bx + sx * 64), yy + 13], fill=(36, 36, 40), outline=INK, width=3)
            d.ellipse([bx + sx * 64 - 9, yy - 15, bx + sx * 64 + 9, yy + 15], fill=(20, 20, 22))
            d.polygon([(bx, yy - 26), (bx + sx * 40, yy - 64), (bx + sx * 54, yy - 56), (bx + sx * 12, yy - 16)], fill=RED, outline=INK)
    d.rectangle([cx - 180, wl - 312, cx + 180, wl - 296], fill=(120, 84, 52), outline=INK, width=3)   # deck rail


def ship_end(img, t, cx, wl, ang, sink=0.0, sails=True, crew=0, crew_lost=False, crew_seed=12):
    """Composite the stern-view ship heeled by ang degrees (+ = over to port, the left) and sunk by `sink` px."""
    base = ST.cached(("ship_end", cx, wl, sails), lambda: _mk_end(cx, wl, sails))
    lay = base.copy()
    if crew:
        ST.crowd(lay, cx - 150, cx + 150, wl - 300, crew, 105, seed=crew_seed, t=t, col=(26, 22, 26), rim=(255, 210, 150),
                 rows=1, lost=(cx - 400, cx + 400) if crew_lost else None, ghost=None if crew_lost else 0.0)
    top = max(0, wl - 1000)
    lay = lay.crop((0, top, W, min(H, wl + 300)))
    if abs(ang) > 0.05:
        lay = lay.rotate(ang, resample=Image.BICUBIC, center=(cx, wl - top))
    img.alpha_composite(lay, (0, int(top + sink)))


def _mk_end(cx, wl, sails):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _ship_end_draw(L, cx, wl, sails); return ST.texture(L, 0.08, 3)


def rot(cx, wl, x, y, ang, sink=0.0):
    a = math.radians(ang); dx, dy = x - cx, y - wl
    return cx + dx * math.cos(a) + dy * math.sin(a), wl - dx * math.sin(a) + dy * math.cos(a) + sink


def gust(img, t, t0, strength=1.0, y0=520, y1=1000):
    if t < t0: return
    SV.flow(img, t - t0, (W + 60, (y0 + y1) / 2), (-60, (y0 + y1) / 2 + 60), kind="air", strength=strength, spread=(y1 - y0) / 2, seed=4)


# ------------------------------------------------------------------ the ship seen from the side (sailing, and the wreck)
def _ship_side_draw(L, cx, wl, wreck=False):
    d = ImageDraw.Draw(L)
    hull_c, hull_d = ((104, 120, 106), (74, 88, 80)) if wreck else (WOOD, WOOD_D)
    masts = [(cx - 190, 560), (cx + 10, 690), (cx + 210, 610)]
    for mx, mh in masts:
        hh = 330 if wreck else mh
        d.polygon([(mx - 9, wl - 200), (mx - 6, wl - hh), (mx + 6, wl - hh), (mx + 9, wl - 200)], fill=(96, 80, 60) if wreck else (120, 84, 52), outline=INK, width=4)
        if wreck:
            d.polygon([(mx - 6, wl - hh), (mx + 2, wl - hh - 26), (mx + 6, wl - hh)], fill=(96, 80, 60), outline=INK)
            continue
        for i, (fy, sw, sh) in enumerate(((0.46, 190, 170), (0.74, 150, 120), (0.93, 90, 70))):
            yy = wl - mh * fy - 40
            d.polygon([(mx - sw / 2, yy), (mx + sw / 2, yy), (mx + sw / 2 + 24, yy + sh), (mx - sw / 2 + 24, yy + sh)], fill=SAIL, outline=INK, width=5)
            d.polygon([(mx + sw / 2 - 30, yy + 4), (mx + sw / 2, yy), (mx + sw / 2 + 24, yy + sh), (mx + sw / 2 - 6, yy + sh)], fill=SAIL_D)
            d.line([(mx - sw / 2 - 8, yy), (mx + sw / 2 + 8, yy)], fill=(110, 76, 48), width=10)
        d.polygon([(mx + 6, wl - mh), (mx + 90, wl - mh + 16), (mx + 6, wl - mh + 32)], fill=(40, 90, 170), outline=INK, width=3)
        d.line([(mx + 6, wl - mh + 16), (mx + 80, wl - mh + 16)], fill=(250, 210, 40), width=6)
    if not wreck:
        d.line([(cx + 330, wl - 150), (cx + 470, wl - 330)], fill=(110, 76, 48), width=12)      # bowsprit
        d.polygon([(cx + 340, wl - 190), (cx + 450, wl - 330), (cx + 470, wl - 230), (cx + 380, wl - 150)], fill=SAIL, outline=INK, width=4)
        for mx, mh in masts:                                                      # stays
            d.line([(mx, wl - mh * 0.95), (mx + 210, wl - mh * 0.95 + 160)], fill=(50, 40, 30), width=3)
    hull = [(cx - 340, wl - 330), (cx - 300, wl - 330), (cx - 250, wl - 240), (cx + 0, wl - 190), (cx + 260, wl - 210),
            (cx + 330, wl - 240), (cx + 360, wl - 160), (cx + 320, wl - 40), (cx + 250, wl + 70), (cx - 280, wl + 80),
            (cx - 320, wl + 20)]
    d.polygon(hull, fill=hull_c, outline=INK, width=7)
    d.polygon([(cx + 250, wl + 70), (cx - 280, wl + 80), (cx - 320, wl + 20), (cx - 300, wl - 10), (cx + 300, wl - 20)], fill=hull_d)
    for k in range(6):
        y = wl - 10 - k * 34
        d.line([(cx - 318 + k * 4, y), (cx + 330 - k * 2, y)], fill=WOOD_L if not wreck and k % 2 else hull_d, width=3)
    if not wreck:
        d.polygon([(cx - 340, wl - 330), (cx - 300, wl - 330), (cx - 260, wl - 240), (cx - 300, wl - 120), (cx - 330, wl - 120)], fill=(150, 40, 34), outline=INK, width=4)
        d.line([(cx - 336, wl - 300), (cx - 270, wl - 230), (cx + 0, wl - 180), (cx + 330, wl - 230)], fill=GOLD, width=8)
        d.polygon([(cx + 360, wl - 160), (cx + 410, wl - 200), (cx + 400, wl - 140)], fill=GOLD, outline=INK, width=3)   # the lion figurehead
    for row, yy in enumerate((wl - 50, wl - 125)):                 # two rows of gunports, lids open, guns run out
        for k in range(10):
            x = cx - 230 + k * 50 + row * 18
            d.rectangle([x - 14, yy - 14, x + 14, yy + 14], fill=(18, 16, 16), outline=INK, width=3)
            if not wreck:
                d.ellipse([x - 9, yy - 9, x + 9, yy + 9], fill=(46, 46, 50))
                d.polygon([(x - 16, yy - 18), (x + 16, yy - 18), (x + 18, yy - 46), (x - 14, yy - 46)], fill=RED, outline=INK)
    if wreck:                                                      # mud and weed on the old timbers
        r = random.Random(3)
        for _ in range(26):
            x = r.uniform(cx - 300, cx + 320); y = r.uniform(wl - 200, wl + 40)
            d.ellipse([x - 12, y - 5, x + 12, y + 5], fill=(70, 96, 70))


def ship_side(img, key, cx, wl, dx=0, dy=0, wreck=False):
    ST.stamp(img, ("ship_side", key, wreck), lambda L: _ship_side_draw(L, cx, wl, wreck), dx, dy)


# ------------------------------------------------------------------ 0 hook: she heels over in front of the crowd
CX = 780
def s_hook(t, D):
    s = harbour_set("day", 3)
    img = s.render(t, D, move="push")
    ang = lerp(16, 34, ease(clamp(t / D)))
    gust(img, t, 0.0, 0.9, 460, 900)
    ship_end(img, t, CX, WL, ang, sink=lerp(0, 40, t / D), crew=8)
    px, py = rot(CX, WL, CX - 214, WL - 60, ang, lerp(0, 40, t / D))
    front_water(img, t, WL)
    FX.splash(img, px - 30, WL - 10, 0.25 + (t * 0.5) % 0.9, s=0.3, seed=3)
    SV.flow(img, t, (px - 170, WL - 70), (px + 20, py), kind="water", strength=0.9, spread=40, seed=2)
    quay(img, -40, 300)
    ST.crowd(img, 10, 330, 1240, 4, 360, seed=31, t=t, col=(22, 22, 30), rim=(255, 210, 160), rows=1, react=0.4)
    if t > 3.4:
        hb = [600, 330, 1000, 410]; SV.keep_box(hb, 14)
        SV._label(img, 800, 370, "64 GUNS", size=56, bg=SV.RED, p=pop(t, 3.4))
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 1 map
def s_map(t, D):
    return MK.atlas(t, D, 59.3225, 18.0960, "STOCKHOLM, SWEDEN", year=1628, route=[(59.3270, 18.0760)])


# ------------------------------------------------------------------ 2 stakes: the maiden voyage, 1,300 metres
def s_stakes(t, D):
    s = harbour_set("day", 4)
    img = s.render(t, D, move="pan_right", amount=0.8)
    dx = lerp(-200, 110, t / D)
    bob = 6 * math.sin(t * 2.4)
    ship_side(img, "sail", 520, 1175, dx=dx, dy=bob)
    ST.crowd(img, 330 + dx, 630 + dx, 1175 - 190 + bob, 6, 90, seed=22, t=t, col=(26, 22, 26), rim=(255, 210, 150), rows=1)
    front_water(img, t, 1175, seed=2)
    FX.splash(img, 900 + dx, 1170, (t * 0.7) % 1.2 + 0.3, s=0.25, seed=5)
    quay(img, -40, 250)
    ST.crowd(img, 0, 260, 1240, 3, 400, seed=33, t=t, col=(22, 22, 30), rim=(255, 210, 160), rows=1)
    SV.keep_box([300, 300, 780, 560], 20)
    SV.counter(img, 540, 400, SV.count_to(t, 1.4, 2.0, 1300), label="METRES SAILED", size=130)
    if t < 1.4:
        SV._label(img, 540, 620, "MAIDEN VOYAGE · 10 AUG 1628", size=44, bg=INK, p=pop(t, 0.1))
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 3 impact: the gust, she heels, water floods in
T_HIT = 1.75
def _heel(t):
    if t < 0.3: return 3 * math.sin(t * 3)
    if t < T_HIT: return lerp(2, 14, ease((t - 0.3) / 0.6)) + lerp(0, 16, ease(clamp((t - 1.2) / (T_HIT - 1.2))))
    return 30 + 16 * ease(clamp((t - T_HIT) / 3.0))


def s_impact(t, D):
    s = harbour_set("storm", 5)
    img = s.render(t, D, move="push")
    gust(img, t, 0.15, 1.0 if t < 2.5 else 0.6, 420, 1000)
    ang = _heel(t); sink = 60 * ease(clamp((t - T_HIT) / 3.2))
    ship_end(img, t, CX, WL, ang, sink=sink, crew=8, crew_lost=t >= T_HIT)
    px, py = rot(CX, WL, CX - 214, WL - 60, ang, sink)
    front_water(img, t, WL, seed=3)
    if t >= T_HIT:
        a = t - T_HIT
        FX.splash(img, px - 40, WL - 6, a, s=1.0, seed=6)
        FX.splash(img, px + 60, WL - 6, a - 0.6, s=0.7, seed=7)
        SV.flow(img, a, (px - 260, WL - 60), (px + 40, py), kind="water", strength=1.0, spread=70, seed=5)
        if t > 2.9:
            SV.keep_box([90, 360, 650, 440], 14)
            SV._label(img, 370, 400, "OPEN GUNPORTS", size=54, bg=SV.RED, p=pop(t, 2.9))
            SV.callout(img, px + 30, py - 10, 250, 560, "WATER POURS IN", clamp((t - 3.2) / 0.4))
    img = FX.impact_frame(img, t - T_HIT, px, WL - 80)
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 4 toll: only the masts left, about 30 died
def s_toll(t, D):
    s = harbour_set("storm", 6)
    img = s.render(t, D, move="pan_left", amount=0.6)
    sink = lerp(260, 420, ease(t / D))
    ship_end(img, t, 900, WL, 50, sink=sink, sails=True)
    front_water(img, t, WL, seed=4, a=245)
    FX.splash(img, 600, WL - 6, 0.5 + t * 0.6, s=0.8, seed=9)
    r = random.Random(4); d = ImageDraw.Draw(img)
    for k in range(6):                                           # floating wreckage
        x = 140 + k * 150 + 20 * math.sin(t + k); y = WL + 30 + r.uniform(0, 60) + 6 * math.sin(t * 2 + k)
        d.rounded_rectangle([x - 46, y - 9, x + 46, y + 9], radius=6, fill=WOOD, outline=INK, width=3)
    quay(img, 760, 1120)
    ST.crowd(img, 780, 1100, 1240, 3, 380, seed=35, t=t, col=(22, 22, 30), rim=(220, 220, 240), rows=1, react=0.0)
    SV.keep_box([300, 300, 780, 600], 20)
    SV._label(img, 540, 330, "ABOUT", size=40, bg=INK, p=pop(t, 0.15))
    SV.counter(img, 540, 450, SV.count_to(t, 0.2, 0.9, 30), label="LIVES LOST", size=130, col=(255, 90, 70))
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 5 real: the ship herself (real photo insert)
_CLIP = None
def _clip():
    global _CLIP
    if _CLIP is None:
        import footage as FT
        _CLIP = FT.load_photo(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos", "vasa2.jpg"))
    return _CLIP


def s_real(t, D):
    import footage as FT
    return FT.real_insert(t, D, _clip(), "Photo: Peulle / Wikimedia Commons / CC BY-SA 4.0", label="REAL PHOTO")


# ------------------------------------------------------------------ 6 test: thirty men run across the deck
def _deck(L):
    d = ImageDraw.Draw(L)
    d.polygon([(-200, 1150), (W + 200, 1150), (W + 200, H + 300), (-200, H + 300)], fill=(150, 112, 74), outline=INK, width=6)
    for k in range(12):
        y = 1160 + k * k * 9 + k * 30
        d.line([(-200, y), (W + 200, y)], fill=(118, 86, 56), width=3 + k // 3)
    for x in range(-200, W + 240, 140):
        d.line([(x, 1150), (x + (x - 540) * 0.9, H + 300)], fill=(126, 92, 60), width=3)
    for sx in (-1, 1):                                            # bulwarks at both sides
        bx = 540 + sx * 760
        d.polygon([(bx - 70, 840), (bx + 70, 840), (bx + 70, H + 300), (bx - 70, H + 300)], fill=(150, 40, 34), outline=INK, width=6)
        d.rectangle([bx - 80, 830, bx + 80, 860], fill=GOLD, outline=INK, width=4)
    d.polygon([(500, 120), (580, 120), (600, 1150), (480, 1150)], fill=(120, 84, 52), outline=INK, width=6)    # mainmast
    d.polygon([(540, 120), (580, 120), (600, 1150), (545, 1150)], fill=(92, 64, 40))
    for k in range(4):
        d.rectangle([470, 1000 + k * 30, 610, 1012 + k * 30], fill=(70, 54, 40), outline=INK, width=2)    # mast bands


def _roll_test(t):
    amp = lerp(2.0, 7.0, clamp(t / 3.0))
    return amp * math.sin(t * 2 * math.pi / 1.5)


def s_test(t, D):
    s = harbour_set("day", 7)
    img = s.render(t, D, move="static")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ST.stamp(lay, "deck", _deck)
    h1, h2 = 340, 420
    for i in range(4):                                            # far group runs to the right
        x, tr = ST.walk_x(t, 0.0, -220 - i * 210, 2.2 * h1, h1)
        if -200 < x < W + 200:
            ST.person(lay, x, 1215, h1, ST.look("sailor", seed=40 + i), pose="run", facing=1, t=t + i * 0.13,
                      travel=tr, light=(255, 230, 190), expression="worried")
    for i in range(3):                                            # near group runs back to the left
        x, tr = ST.walk_x(t, 0.9, W + 220 + i * 240, -2.2 * h2, h2)
        if -200 < x < W + 200:
            ST.person(lay, x, 1330, h2, ST.look("sailor", seed=50 + i), pose="run", facing=-1, t=t + i * 0.17,
                      travel=abs(tr), light=(255, 230, 190), expression="worried")
    lay = lay.rotate(_roll_test(t), resample=Image.BICUBIC, center=(540, 1500))
    img.alpha_composite(lay)
    SV.keep_box([300, 300, 780, 560], 20)
    SV.counter(img, 540, 400, SV.count_to(t, 1.0, 0.9, 30), label="MEN RUNNING", size=130)
    if t < 1.2:
        SV._label(img, 540, 620, "THE STABILITY TEST", size=48, bg=INK, p=pop(t, 0.05))
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 7 roll: she rolls so hard the test is stopped
T_STOP = 1.75
def _roll_big(t):
    if t < T_STOP: amp = lerp(6, 19, ease(t / T_STOP))
    else: amp = 19 * math.exp(-(t - T_STOP) * 1.6)
    return amp * math.sin(t * 2 * math.pi / 1.4)


def s_roll(t, D):
    s = harbour_set("day", 8)
    img = s.render(t, D, move="pan_left", amount=0.5)
    cx = 440
    ang = _roll_big(t)
    ship_end(img, t, cx, WL, ang, sails=False, crew=10, crew_seed=14)
    front_water(img, t, WL, seed=5)
    quay(img, 760, 1130)
    h = 430
    pose = ST.act(t, [(0, "arms_crossed"), (T_STOP - 0.3, "wave")])
    ST.person(img, 930, 1245, h, ST.look("official", seed=3), pose=pose, facing=-1,
              expression="shocked" if t > T_STOP - 0.4 else "worried", t=t, light=(255, 230, 190))
    SV.keep_box([110, 300, 470, 640], 20)
    frac = abs(ang) / 22
    SV.gauge(img, 290, 480, 150, frac, "ROLL", t=t, ticks=("", "", "", "", "", "TIPPING"))
    if t > T_STOP:
        SV.keep_box([560, 520, 1030, 610], 14)
        SV._label(img, 795, 565, "TEST STOPPED", size=58, bg=SV.RED, p=pop(t, T_STOP))
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 8 xray: too tall, too heavy up top
def _section(L, cx, wl):
    d = ImageDraw.Draw(L)
    hull = [(cx, wl + 200), (cx - 170, wl + 150), (cx - 216, wl + 20), (cx - 206, wl - 140), (cx - 178, wl - 300),
            (cx - 150, wl - 300), (cx - 136, wl - 510), (cx - 90, wl - 560), (cx, wl - 575), (cx + 90, wl - 560),
            (cx + 136, wl - 510), (cx + 150, wl - 300), (cx + 178, wl - 300), (cx + 206, wl - 140), (cx + 216, wl + 20),
            (cx + 170, wl + 150)]
    d.polygon(hull, fill=(30, 40, 60), outline=(235, 245, 255), width=8)
    for yy, hw in ((wl + 60, 196), (wl - 110, 206), (wl - 240, 186), (wl - 300, 160)):   # decks
        d.line([(cx - hw, yy), (cx + hw, yy)], fill=(170, 200, 230), width=6)
    r = random.Random(2)                                          # the small heap of ballast stones in the hold
    for _ in range(26):
        x = r.uniform(cx - 110, cx + 110); y = r.uniform(wl + 120, wl + 175) + abs(x - cx) * 0.2
        d.ellipse([x - 16, y - 12, x + 16, y + 12], fill=(150, 150, 156), outline=INK, width=2)
    for yy in (wl - 30, wl - 160):                                # heavy bronze guns on both decks, high up
        for sx in (-1, 1):
            for k in range(2):
                gx = cx + sx * (70 + k * 70)
                d.rounded_rectangle([gx - 34, yy - 22, gx + 34, yy + 22], radius=8, fill=(230, 80, 60), outline=INK, width=4)
                d.ellipse([gx - 26, yy + 14, gx - 6, yy + 34], fill=(120, 90, 60), outline=INK)
                d.ellipse([gx + 6, yy + 14, gx + 26, yy + 34], fill=(120, 90, 60), outline=INK)
    d.line([(cx - 400, wl), (cx + 400, wl)], fill=(120, 200, 255), width=5)               # the waterline
    cgy = wl - 120                                                # the centre of gravity marker
    d.ellipse([cx - 34, cgy - 34, cx + 34, cgy + 34], fill=(255, 255, 255), outline=INK, width=5)
    d.pieslice([cx - 34, cgy - 34, cx + 34, cgy + 34], 0, 90, fill=INK)
    d.pieslice([cx - 34, cgy - 34, cx + 34, cgy + 34], 180, 270, fill=INK)


def s_xray(t, D):
    s = harbour_set("day", 9)
    cx = 540
    outside = s.render(t, D, move="push")
    ship_end(outside, t, cx, WL, 4 * math.sin(t * 1.5), sails=True)
    front_water(outside, t, WL, seed=6)
    inside = s.render(t, D, move="push")
    inside.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 40, 170)))
    ship_end(inside, t, cx, WL, 4 * math.sin(t * 1.5), sails=True)
    ST.stamp(inside, ("section", cx), lambda L: _section(L, cx, WL), *[0, 0])
    inside = SV.blueprint(inside, keep=0.35)
    img = SV.xray(outside, inside, clamp(t / 0.8))
    if t > 0.6:
        gust(img, t, 0.6, 0.7, 380, 900)
    img = SV.freeze(img, clamp((t - 1.0) / 0.3) * 0.7)
    SV.callout(img, cx + 90, WL - 560, 820, 640, "TOO TALL", clamp((t - 0.9) / 0.4))
    SV.callout(img, cx + 140, WL - 160, 790, 900, "HEAVY GUNS, HIGH UP", clamp((t - 1.5) / 0.4))
    SV.callout(img, cx - 30, WL - 120, 365, 760, "CENTRE OF GRAVITY TOO HIGH", clamp((t - 2.0) / 0.4))
    SV.callout(img, cx - 90, WL + 150, 270, 1150, "TOO LITTLE BALLAST", clamp((t - 2.4) / 0.4))
    if t > 2.9:
        SV.keep_box([150, 330, 930, 420], 14)
        SV._label(img, 540, 375, "SENT TO SEA ANYWAY", size=56, bg=SV.RED, p=pop(t, 2.9))
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 9 seabed: 333 years under the water
def _deep(img, d, w):
    for y in range(0, H, 8):
        k = y / H
        d.rectangle([0, y, w, y + 8], fill=mix((40, 92, 120), (6, 18, 34), k ** 0.8))


def _rocks(img, d, w):
    r = random.Random(9)
    d.polygon([(0, 1120)] + [(x, 1060 + 40 * math.sin(x / 210) + r.uniform(-10, 10)) for x in range(0, w + 40, 40)] + [(w, 1200), (0, 1200)], fill=(26, 46, 60))


def _mud(img, d, w):
    r = random.Random(4)
    d.polygon([(0, 1250)] + [(x, 1238 + 10 * math.sin(x / 120)) for x in range(0, w + 40, 40)] + [(w, H), (0, H)], fill=(58, 62, 52), outline=INK)
    for _ in range(60):
        x = r.uniform(0, w); y = r.uniform(1270, H)
        d.ellipse([x - 20, y - 5, x + 20, y + 5], fill=(48, 52, 44))
    for _ in range(14):                                          # weed
        x = r.uniform(0, w); hh = r.uniform(60, 140)
        d.line([(x, 1250), (x + 10, 1250 - hh * 0.5), (x - 6, 1250 - hh)], fill=(50, 90, 60), width=6)


def _cannon(L):
    d = ImageDraw.Draw(L)
    d.polygon([(150, 1200), (430, 1180), (436, 1222), (150, 1244)], fill=(70, 86, 72), outline=INK, width=5)
    d.ellipse([410, 1172, 452, 1230], fill=(50, 62, 54), outline=INK, width=4)
    d.ellipse([422, 1186, 442, 1216], fill=(14, 18, 18))
    d.ellipse([126, 1200, 166, 1244], fill=(70, 86, 72), outline=INK, width=4)
    for x in (220, 300, 370):
        d.line([(x, 1194 - (x - 150) * 0.07), (x, 1236 - (x - 150) * 0.07)], fill=(52, 64, 54), width=6)


def s_seabed(t, D):
    s = ST.Set([(ST.layer("deep", _deep, tex=0.05), 0.0), (ST.layer("rocks", _rocks, tex=0.1), 0.3),
                (ST.layer("mud", _mud, tex=0.12), 0.8)], "night")
    img = s.render(t, D, move="pan_left", amount=0.6)
    ship_side(img, "wreck", 600, 1205, dx=0, wreck=True)
    ST.stamp(img, "cannon", _cannon)
    ST.god_rays(img, (400, -100), (600, 1200), (150, 210, 230), n=6, a=40, t=t)
    SV.glow(img, 600, 1000, 420, (120, 190, 210), 0.35)
    r = random.Random(11); d = ImageDraw.Draw(img)
    for i in range(28):                                         # bubbles and silt
        x = r.uniform(80, 1000) + 10 * math.sin(t * 2 + i); y = (r.uniform(300, 1240) - t * 90 * r.uniform(0.5, 1.4)) % 1000 + 260
        rr = r.uniform(3, 9)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(200, 230, 245), width=2)
    for i in range(3):                                          # fish
        fx = (r.uniform(0, W) + t * (60 + i * 30)) % (W + 200) - 100; fy = 760 + i * 120
        d.polygon([(fx, fy), (fx - 40, fy - 14), (fx - 40, fy + 14)], fill=(30, 60, 80))
        d.polygon([(fx - 40, fy), (fx - 58, fy - 12), (fx - 58, fy + 12)], fill=(30, 60, 80))
    SV.keep_box([300, 300, 780, 560], 20)
    SV.counter(img, 540, 400, SV.count_to(t, 0.4, 2.4, 333), label="YEARS UNDERWATER", size=130)
    return ST.grade(img, "cold")
