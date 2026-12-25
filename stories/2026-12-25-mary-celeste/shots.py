"""The Mary Celeste (1872): scene functions. The brigantine found drifting with nobody aboard: the boarding, the ten
people gone, the untouched food, the alcohol in the hold (X-ray), the empty lifeboat cradle, the ship that was never
sinking, the pump in pieces (freeze), the captain's doubt, the flight in the lifeboat into the mist, the log left behind."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
from severity import W, H, INK, F, ease, clamp, lerp, mix

HULL, HULL_D, STRIPE = (38, 40, 46), (24, 26, 30), (206, 186, 128)
WOOD, WOOD_D, WOOD_L = (120, 84, 54), (84, 58, 38), (156, 116, 78)
MAST, SAIL, SAIL_D = (150, 110, 70), (232, 222, 196), (190, 176, 146)
HOUSE = (222, 214, 194)
WATER_C = (56, 82, 104)
WL = 1180


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


# ------------------------------------------------------------------ water in front of a hull (as in the Vasa video)
def front_water(img, t, wl, seed=1, a=220, col=WATER_C):
    lay = Image.new("RGBA", (W, H - wl + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(x, 40 + 12 * math.sin(x / 90 + t * 2.0 + seed) + 6 * math.sin(x / 37 - t * 2.9)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=col + (a,))
    for k in range(5):
        yy = 120 + k * 120
        d.line([(x, yy + 8 * math.sin(x / 70 + t * 1.5 + k)) for x in range(-20, W + 40, 30)], fill=mix(col, (255, 255, 255), 0.22) + (150,), width=4 + k)
    d.line(pts, fill=(214, 228, 236, 230), width=7)
    img.alpha_composite(lay, (0, wl - 40))


# ------------------------------------------------------------------ the brigantine, side view, bow to the right
def _ship_draw(L, cx, wl, s):
    d = ImageDraw.Draw(L)
    P = lambda x, y: (cx + x * s, wl + y * s)
    lw = max(3, int(7 * s))
    # rigging behind the sails
    for mx, top in ((180, -760), (-110, -800)):
        for k in range(4):
            d.line([P(mx, top + 60 + k * 10), P(mx - 70 + k * 46, -128)], fill=(46, 40, 34), width=max(2, int(3 * s)))
    d.line([P(-110, -800), P(180, -560)], fill=(46, 40, 34), width=max(2, int(3 * s)))      # main topmast stay
    d.line([P(-440, -200), P(-110, -800)], fill=(46, 40, 34), width=max(2, int(2 * s)))      # topping lift
    # masts
    for mx, top in ((180, -760), (-110, -800)):
        d.polygon([P(mx - 9, -110), P(mx - 5, top), P(mx + 5, top), P(mx + 9, -110)], fill=MAST, outline=INK, width=max(2, int(4 * s)))
        d.rectangle([*P(mx - 14, top + 250), *P(mx + 14, top + 262)], fill=WOOD_D, outline=INK)
    # bowsprit and the two headsails still set (the jib and the fore-topmast staysail)
    d.line([P(400, -150), P(610, -232)], fill=MAST, width=max(4, int(12 * s)))
    d.polygon([P(596, -226), P(196, -640), P(400, -250)], fill=SAIL, outline=INK, width=lw)
    d.polygon([P(596, -226), P(470, -360), P(400, -250)], fill=SAIL_D)
    d.polygon([P(430, -160), P(192, -520), P(300, -195)], fill=SAIL, outline=INK, width=lw)
    d.line([P(420, -180), P(240, -430)], fill=SAIL_D, width=max(2, int(3 * s)))
    # foremast yards: the foresail and upper topsail blown away (bare yards), topgallant furled
    for yy, hw, furled in ((-300, 175, False), (-540, 125, False), (-640, 92, True)):
        d.rounded_rectangle([*P(180 - hw, yy - 7), *P(180 + hw, yy + 7)], radius=int(6 * s), fill=WOOD, outline=INK, width=max(2, int(4 * s)))
        if furled:
            d.rounded_rectangle([*P(180 - hw * 0.85, yy + 4), *P(180 + hw * 0.85, yy + 22)], radius=int(9 * s), fill=SAIL_D, outline=INK, width=max(2, int(3 * s)))
    d.rounded_rectangle([*P(180 - 150, -437), *P(180 + 150, -423)], radius=int(6 * s), fill=WOOD, outline=INK, width=max(2, int(4 * s)))
    # mainmast: gaff, boom, the mainsail furled on the boom
    d.line([P(-110, -560), P(-390, -470)], fill=WOOD, width=max(4, int(11 * s)))
    d.line([P(-110, -175), P(-450, -205)], fill=WOOD, width=max(4, int(12 * s)))
    d.rounded_rectangle([*P(-430, -236), *P(-120, -196)], radius=int(16 * s), fill=SAIL_D, outline=INK, width=max(2, int(4 * s)))
    for k in range(5):
        x = -400 + k * 66
        d.line([P(x, -238), P(x + 8, -194)], fill=(120, 100, 80), width=max(2, int(4 * s)))
    # deckhouse and galley above the rail
    d.rectangle([*P(-280, -196), *P(-120, -112)], fill=HOUSE, outline=INK, width=lw)
    d.rectangle([*P(-280, -206), *P(-112, -194)], fill=WOOD_D, outline=INK, width=max(2, int(3 * s)))
    for k in range(3):
        d.rectangle([*P(-262 + k * 52, -176), *P(-232 + k * 52, -146)], fill=(70, 80, 96), outline=INK, width=max(2, int(3 * s)))
    d.rectangle([*P(40, -170), *P(120, -112)], fill=HOUSE, outline=INK, width=lw)
    d.rectangle([*P(96, -200), *P(110, -170)], fill=(60, 58, 56), outline=INK)
    # hull
    hull = [P(-405, -132), P(-418, -50), P(-378, 30), P(-220, 64), P(220, 64), P(372, 22), P(442, -152), P(400, -144), P(0, -112)]
    d.polygon(hull, fill=HULL, outline=INK, width=lw)
    d.polygon([P(-378, 30), P(-220, 64), P(220, 64), P(372, 22), P(380, 0), P(-390, 0)], fill=(130, 70, 50))     # copper bottom
    d.line([P(-405, -112), P(0, -94), P(410, -124)], fill=STRIPE, width=max(3, int(9 * s)))
    d.line([P(-400, -70), P(0, -52), P(400, -80)], fill=HULL_D, width=max(2, int(4 * s)))
    d.line([P(-405, -132), P(0, -112), P(400, -144)], fill=(70, 72, 78), width=max(2, int(5 * s)))   # rail cap
    d.polygon([P(400, -144), P(442, -152), P(426, -120)], fill=STRIPE, outline=INK)              # bow trim
    d.line([P(-405, -132), P(-418, -50)], fill=INK, width=lw)


def _mk_ship(cx, wl, s):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _ship_draw(L, cx, wl, s); return ST.texture(L, 0.08, 3)


def torn_topsail(d, t, cx, wl, s):
    """The lower fore-topsail, torn loose, hanging from its yard and flogging in the wind."""
    P = lambda x, y: (cx + x * s, wl + y * s)
    top = -425
    pts = [P(40, top), P(320, top)]
    for k in range(8, -1, -1):
        x = 40 + k * 35
        hang = 150 + 30 * math.sin(k * 1.7) + 26 * math.sin(t * 7.5 + k * 0.9)
        pts.append(P(x + 18 * math.sin(t * 5 + k), top + hang))
    d.polygon(pts, fill=SAIL, outline=INK, width=max(2, int(5 * s)))
    for k in range(3):
        x = 100 + k * 80
        d.line([P(x, top + 10), P(x + 10 * math.sin(t * 6 + k), top + 120)], fill=SAIL_D, width=max(2, int(4 * s)))


def ship(img, t, cx, wl, s=0.8, roll=1.0, drift=0.0, crew=0, crew_lost=False):
    base = ST.cached(("mc_ship", cx, wl, s), lambda: _mk_ship(cx, wl, s))
    lay = base.copy()
    torn_topsail(ImageDraw.Draw(lay), t, cx, wl, s)
    if crew:
        ST.crowd(lay, cx - 330 * s, cx + 330 * s, wl - 118 * s, crew, 120 * s, seed=12, t=t, col=(26, 24, 28),
                 rim=(230, 220, 200), rows=1, lost=(0, W) if crew_lost else None, ghost=None if crew_lost else 0.0)
    ang = roll * (2.2 * math.sin(t * 1.3) + 0.8 * math.sin(t * 2.7))
    top = max(0, int(wl - 860 * s))
    lay = lay.crop((0, top, W, min(H, int(wl + 120 * s))))
    lay = lay.rotate(ang, resample=Image.BICUBIC, center=(cx, wl - top))
    bob = 8 * math.sin(t * 1.9)
    img.alpha_composite(lay, (int(drift), int(top + bob)))


# ------------------------------------------------------------------ the lifeboat (yawl) with people in it
def yawl(img, t, x, wl, s=1.0, people=0, seed=40, lost=False, rowing=True):
    d = ImageDraw.Draw(img)
    bob = 6 * math.sin(t * 2.3 + x * 0.01)
    if people:
        ST.crowd(img, x - 100 * s, x + 100 * s, wl - 30 * s + bob, people, 110 * s, seed=seed, t=t, col=(24, 22, 26),
                 rim=(220, 220, 230), rows=1, lost=(0, W) if lost else None, ghost=None if lost else 0.0)
    hull = [(x - 160 * s, wl - 52 * s + bob), (x + 170 * s, wl - 58 * s + bob), (x + 140 * s, wl + 10 * s + bob), (x - 130 * s, wl + 12 * s + bob)]
    d.polygon(hull, fill=(150, 120, 86), outline=INK, width=max(3, int(6 * s)))
    d.line([(x - 156 * s, wl - 40 * s + bob), (x + 164 * s, wl - 46 * s + bob)], fill=(110, 84, 58), width=max(2, int(5 * s)))
    if rowing and people and not lost:
        for k, ox in enumerate((-70, 30)):
            a = math.sin(t * 3.2 + k * 0.4)
            ax, ay = x + ox * s, wl - 50 * s + bob
            d.line([(ax, ay), (ax + (60 + 70 * a) * s, wl + 30 * s + bob)], fill=(130, 100, 70), width=max(3, int(7 * s)))


# ------------------------------------------------------------------ 0 hook: they board her, nobody is there
def s_hook(t, D):
    s = ST.sea_set("overcast", seed=3, horizon=960)
    img = s.render(t, D, move="push")
    ship(img, t, 600, WL, 0.82, roll=1.2)
    front_water(img, t, WL)
    bx = lerp(300, 380, ease(clamp(t / 1.4)))
    yawl(img, t, bx, WL + 50, 0.95, people=3, seed=41, rowing=t < 1.4)
    # one sailor of the boarding party already climbing over the rail
    hx, hy = 520, WL - 112 * 0.82 + 8 * math.sin(t * 1.9)
    ST.person(img, hx, hy + 8, 150, ST.look("sailor", seed=7), silhouette=True, pose=ST.act(t, [(0, "reach"), (1.2, "point")]),
              facing=1, t=t, rim=(230, 220, 200))
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 1 stakes: ten people, gone
def s_stakes(t, D):
    s = ST.sea_set("overcast", seed=5, horizon=900)
    img = s.render(t, D, move="pan_left", amount=0.6)
    ship(img, t, 560, 1170, 0.78, roll=0.9, crew=7, crew_lost=t > 1.1)
    front_water(img, t, 1170, seed=2)
    a = clamp(1 - abs(t - 1.1) / 0.6)                    # a bank of mist sweeps the deck as they vanish
    if a > 0:
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
        for k in range(10):
            yy = 1080 - k * 14
            bd.rounded_rectangle([-60, yy - 30 - k * 6, W + 60, yy + 70], radius=60, fill=(206, 212, 220, int(26 * a)))
        img.alpha_composite(band)
    SV.keep_box([300, 300, 780, 560], 20)
    SV.counter(img, 540, 400, SV.count_to(t, 0.1, 0.9, 10), label="PEOPLE ABOARD", size=130)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 2 galley: six months of food, untouched
def _table(L):
    d = ImageDraw.Draw(L)
    d.polygon([(110, 1040), (970, 1040), (1040, 1170), (40, 1170)], fill=(132, 92, 58), outline=INK, width=6)
    d.rectangle([40, 1170, 1040, 1200], fill=(96, 66, 42), outline=INK, width=5)
    for x in (90, 990):
        d.rectangle([x - 20, 1200, x + 20, 1420], fill=(96, 66, 42), outline=INK, width=5)
    # plates, bread, cups, a jug, a pot
    for k, (x, y) in enumerate(((250, 1100), (470, 1080), (690, 1100), (880, 1080))):
        d.ellipse([x - 70, y - 22, x + 70, y + 22], fill=(236, 232, 220), outline=INK, width=4)
        d.ellipse([x - 44, y - 13, x + 44, y + 13], fill=(206, 200, 186))
        if k in (0, 2):
            d.ellipse([x - 30, y - 22, x + 30, y + 4], fill=(196, 140, 70), outline=INK, width=3)
    d.ellipse([340, 1010, 470, 1070], fill=(206, 150, 80), outline=INK, width=4)           # a loaf
    for k in range(3): d.arc([360 + k * 30, 1020, 400 + k * 30, 1060], 200, 340, fill=(150, 100, 50), width=4)
    d.rectangle([560, 960, 620, 1060], fill=(170, 186, 196), outline=INK, width=4)           # water jug
    d.polygon([(560, 960), (590, 930), (620, 960)], fill=(170, 186, 196), outline=INK)
    d.arc([600, 975, 650, 1030], 270, 90, fill=INK, width=6)
    for x in (780, 330):                                                                        # tin cups
        d.rectangle([x - 26, 1030, x + 26, 1078], fill=(150, 156, 160), outline=INK, width=4)
    d.ellipse([720, 990, 860, 1050], fill=(60, 60, 64), outline=INK, width=4)                # cooking pot
    d.rectangle([730, 1020, 850, 1060], fill=(60, 60, 64), outline=INK, width=4)


def _casks(L):
    d = ImageDraw.Draw(L)
    for k, (x, y, r) in enumerate(((170, 860, 110), (390, 880, 100), (880, 860, 110))):
        d.ellipse([x - r, y - r * 1.25, x + r, y + r * 1.25], fill=(140, 96, 58), outline=INK, width=5)
        d.ellipse([x - r * 0.62, y - r * 0.8, x + r * 0.62, y + r * 0.8], fill=(160, 114, 70), outline=INK, width=3)
        for f in (-0.75, 0.75):
            d.arc([x - r, y - r * 1.25, x + r, y + r * 1.25], 90 + f * 50 - 20, 90 + f * 50 + 20, fill=(70, 70, 74), width=6)
        d.line([(x - r * 0.9, y - r * 0.5), (x + r * 0.9, y - r * 0.5)], fill=(70, 70, 74), width=6)
        d.line([(x - r * 0.9, y + r * 0.5), (x + r * 0.9, y + r * 0.5)], fill=(70, 70, 74), width=6)


def lantern(img, x, y, t, swing=1.0):
    a = math.radians(14 * swing * math.sin(t * 1.6))
    lx, ly = x + 180 * math.sin(a), y + 180 * math.cos(a)
    d = ImageDraw.Draw(img)
    d.line([(x, y), (lx, ly)], fill=INK, width=5)
    SV.glow(img, lx, ly + 40, 300, (255, 190, 110), 0.7)
    d.rectangle([lx - 34, ly, lx + 34, ly + 80], fill=(255, 214, 140), outline=INK, width=5)
    d.polygon([(lx - 40, ly), (lx, ly - 34), (lx + 40, ly)], fill=(60, 56, 50), outline=INK)
    d.rectangle([lx - 40, ly + 78, lx + 40, ly + 92], fill=(60, 56, 50), outline=INK)
    SV.emit_circle(lx, ly + 40, 40)
    return lx, ly + 40


def s_galley(t, D):
    s = ST.interior_set("cabin", "night", seed=4, floor_y=1180, window=False)
    img = s.render(t, D, move="pan_right", amount=0.5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ST.stamp(lay, "mc_casks", _casks)
    ST.stamp(lay, "mc_table", _table)
    lay = lay.rotate(2.0 * math.sin(t * 1.3), resample=Image.BICUBIC, center=(540, 1300))   # the ship rolling
    img.alpha_composite(lay)
    lx, ly = lantern(img, 760, 140, t)
    ST.god_rays(img, (lx, ly), (540, 1100), (255, 200, 130), n=5, a=26, t=t)
    SV.keep_box([280, 330, 800, 590], 20)
    SV.counter(img, 540, 430, SV.count_to(t, 0.2, 0.6, 6), label="MONTHS OF SUPPLIES", size=130)
    return ST.grade(img, "fire")


# ------------------------------------------------------------------ 3 hold: 1,701 barrels of alcohol (X-ray)
def _hold(L, cx, wl, s):
    d = ImageDraw.Draw(L)
    P = lambda x, y: (cx + x * s, wl + y * s)
    hull = [P(-405, -132), P(-418, -50), P(-378, 30), P(-220, 64), P(220, 64), P(372, 22), P(442, -152), P(400, -144), P(0, -112)]
    d.polygon(hull, fill=(26, 36, 56), outline=(235, 245, 255), width=6)
    d.line([P(-400, -110), P(410, -120)], fill=(170, 200, 230), width=5)                      # main deck
    rr = 16 * s
    for row in range(5):
        y = 40 - row * 30
        x0, x1 = -330 + row * 12, 330 - row * 16
        x = x0
        while x < x1:
            bx, by = P(x, y)
            d.ellipse([bx - rr, by - rr * 1.1, bx + rr, by + rr * 1.1], fill=(230, 160, 70), outline=INK, width=2)
            d.line([(bx - rr * 0.8, by), (bx + rr * 0.8, by)], fill=(120, 80, 40), width=2)
            x += 34
    for x in (-300, -100, 100, 300):
        d.line([P(x, -110), P(x, 60)], fill=(120, 160, 200), width=3)


def s_hold(t, D):
    s = ST.sea_set("overcast", seed=6, horizon=900)
    cx, wl, sc = 540, 1180, 1.05
    outside = s.render(t, D, move="push")
    ship(outside, t, cx, wl, sc, roll=0.4)
    front_water(outside, t, wl, seed=3, a=170)
    inside = s.render(t, D, move="push")
    inside.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 40, 170)))
    ship(inside, t, cx, wl, sc, roll=0.0)
    ST.stamp(inside, ("mc_hold", cx), lambda L: _hold(L, cx, wl, sc))
    inside = SV.blueprint(inside, keep=0.35)
    img = SV.xray(outside, inside, clamp((t - 0.1) / 0.7))
    SV.keep_box([280, 300, 800, 560], 20)
    SV.counter(img, 540, 400, SV.count_to(t, 0.3, 1.4, 1701), label="BARRELS OF ALCOHOL", size=130)
    if t > 1.6:
        SV.callout(img, cx + 200, wl - 20, 800, 760, "BOUND FOR GENOA", clamp((t - 1.6) / 0.4))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ deck seen from the stern (lifeboat, pump, captain)
def _deck(L):
    d = ImageDraw.Draw(L)
    d.polygon([(-200, 1060), (W + 200, 1060), (W + 200, H + 300), (-200, H + 300)], fill=(150, 116, 80), outline=INK, width=6)
    for k in range(12):
        y = 1070 + k * k * 8 + k * 26
        d.line([(-200, y), (W + 200, y)], fill=(122, 92, 62), width=3 + k // 3)
    for x in range(-200, W + 240, 130):
        d.line([(x, 1060), (x + (x - 540) * 0.9, H + 300)], fill=(128, 96, 66), width=3)
    for sx in (-1, 1):                                            # bulwarks
        bx = 540 + sx * 600
        d.polygon([(bx - 80, 860), (bx + 80, 860), (bx + 80, H + 300), (bx - 80, H + 300)], fill=(46, 48, 54), outline=INK, width=6)
        d.rectangle([bx - 90, 848, bx + 90, 878], fill=(206, 186, 128), outline=INK, width=4)


def _hatch(L):
    d = ImageDraw.Draw(L)
    d.polygon([(300, 1080), (780, 1080), (840, 1235), (240, 1235)], fill=(110, 80, 52), outline=INK, width=7)
    d.polygon([(330, 1096), (750, 1096), (800, 1215), (280, 1215)], fill=(90, 64, 42), outline=INK, width=4)
    for k in range(1, 5):
        x0, x1 = lerp(330, 750, k / 5), lerp(280, 800, k / 5)
        d.line([(x0, 1096), (x1, 1215)], fill=(70, 50, 34), width=4)
    for x0, x1 in ((380, 340), (700, 740)):                     # the two empty chocks the boat sat in
        d.polygon([(x0 - 40, 1104), (x0 + 40, 1104), (x1 + 50, 1208), (x1 - 50, 1208)], fill=(150, 110, 70), outline=INK, width=5)
        d.chord([x0 - 70, 1076, x0 + 70, 1160], 0, 180, fill=(90, 64, 42), outline=INK, width=4)


def deck_set(seed=7, mood="overcast"):
    return ST.sea_set(mood, seed=seed, horizon=820)


def deck_render(t, D, seed=7, mood="overcast", move="push", amount=1.0):
    img = deck_set(seed, mood).render(t, D, move=move, amount=amount)
    ST.stamp(img, "mc_deck", _deck)
    return img


def rope(img, t, x0, y0, length, seed=0, swing=1.0, col=(176, 150, 104)):
    d = ImageDraw.Draw(img)
    pts = []
    for k in range(14):
        f = k / 13
        a = swing * (0.35 * math.sin(t * 2.4 + seed) * f + 0.12 * math.sin(t * 5 + f * 4 + seed))
        pts.append((x0 + math.sin(a) * length * f, y0 + math.cos(a) * length * f))
    d.line(pts, fill=INK, width=14, joint="curve")
    d.line(pts, fill=col, width=8, joint="curve")


T_HIT = 1.75
def s_boat(t, D):
    img = deck_render(t, D, 7)
    ST.stamp(img, "mc_hatch", _hatch)
    # the boat's falls hanging slack over the starboard rail where the boat was lowered
    rope(img, t, 1100, 850, 520, seed=1)
    rope(img, t, 1050, 850, 470, seed=2.4)
    d = ImageDraw.Draw(img)
    d.line([(1030, 852), (900, 1000), (760, 1040)], fill=INK, width=14)
    d.line([(1030, 852), (900, 1000), (760, 1040)], fill=(176, 150, 104), width=8)
    if t >= T_HIT:                                              # a sea breaks over the rail as it sinks in
        FX.splash(img, 980, 1010, t - T_HIT, s=0.9, seed=6)
        FX.splash(img, 110, 1030, t - T_HIT - 0.15, s=0.6, seed=7)
    if t > 1.5:
        SV.keep_box([300, 420, 780, 500], 14)
        SV._label(img, 540, 460, "MAIN HATCH", size=50, bg=INK, p=pop(t, 1.5))
        SV.callout(img, 640, 1130, 760, 640, "BOAT'S CRADLE: EMPTY", clamp((t - 1.8) / 0.4))
    img = FX.impact_frame(img, t - T_HIT, 540, 1150)
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 4 twist: she was never sinking
def s_twist(t, D):
    s = ST.sea_set("overcast", seed=8, horizon=960)
    img = s.render(t, D, move="pan_right", amount=0.6)
    ship(img, t, 600, WL, 0.8, roll=0.6)
    front_water(img, t, WL, seed=4)
    SV.keep_box([340, 280, 740, 640], 20)
    v = SV.needle(t, 0.2, 0.55, 0.12)
    SV.gauge(img, 540, 460, 160, v, "SINKING?", readout="NO", t=t, ticks=("NO", "", "", "", "", "YES"))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 5 pump: one pump in pieces, a sounding rod beside it
def _pump(L):
    d = ImageDraw.Draw(L)
    # the pump barrel standing at the foot of the mainmast
    d.rectangle([460, 620, 560, 1180], fill=(126, 92, 60), outline=INK, width=7)
    d.rectangle([505, 620, 560, 1180], fill=(98, 70, 46))
    for y in (680, 900, 1120):
        d.rectangle([450, y, 570, y + 22], fill=(80, 80, 86), outline=INK, width=4)
    d.ellipse([450, 596, 570, 646], fill=(40, 30, 24), outline=INK, width=5)
    d.rectangle([380, 1176, 640, 1200], fill=(96, 70, 46), outline=INK, width=4)
    # the parts taken out and laid on the deck
    d.line([(620, 1230), (900, 1190)], fill=INK, width=20)
    d.line([(620, 1230), (900, 1190)], fill=(150, 150, 156), width=12)                       # plunger rod
    d.ellipse([880, 1160, 960, 1220], fill=(110, 76, 50), outline=INK, width=5)             # plunger box
    d.ellipse([200, 1180, 300, 1230], fill=(90, 90, 96), outline=INK, width=5)               # valve
    d.ellipse([228, 1192, 272, 1218], fill=(40, 40, 44))
    for x, y in ((330, 1215), (370, 1205), (700, 1240), (760, 1232)):                        # bolts
        d.rectangle([x - 12, y - 8, x + 12, y + 8], fill=(70, 70, 74), outline=INK, width=3)
    d.line([(120, 1245), (420, 1225)], fill=INK, width=16)                                    # the sounding rod and its line
    d.line([(120, 1245), (420, 1225)], fill=(70, 74, 80), width=9)
    for k in range(4):
        d.ellipse([30 + k * 8, 1215 + k * 6, 130 - k * 8, 1262 - k * 4], outline=(176, 150, 104), width=6)


def s_pump(t, D):
    img = deck_render(t, D, 9)
    d = ImageDraw.Draw(img)
    d.polygon([(490, 0), (590, 0), (600, 640), (480, 640)], fill=MAST, outline=INK, width=6)       # mainmast behind
    ST.stamp(img, "mc_pump", _pump)
    img = SV.freeze(img, clamp((t - 0.6) / 0.3) * 0.7)
    SV.callout(img, 520, 700, 820, 520, "ONE PUMP, TAKEN APART", clamp((t - 0.7) / 0.4))
    SV.callout(img, 300, 1235, 300, 1000, "SOUNDING ROD", clamp((t - 1.5) / 0.4))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 6 doubt: how much water was in her?
def s_doubt(t, D):
    img = deck_render(t, D, 10, "storm", "pan_left", 0.5)
    ST.stamp(img, "mc_hatch_open", lambda L: _open_hatch(L))
    pose = ST.act(t, [(0, "kneel"), (1.4, "hands_head")])
    ST.person(img, 790, 1240, 440, ST.look("official", seed=5), silhouette=True, pose=pose, facing=-1, t=t, rim=(220, 226, 240))
    SV.keep_box([110, 300, 470, 660], 20)
    jit = 0.5 + 0.35 * math.sin(t * 3.1) + 0.12 * math.sin(t * 7.7)
    SV.gauge(img, 290, 470, 150, jit, "WATER IN HOLD", readout="?", t=t, ticks=("", "", "", "", "", ""))
    return ST.grade(img, "storm")


def _open_hatch(L):
    d = ImageDraw.Draw(L)
    d.polygon([(250, 1080), (650, 1080), (700, 1235), (200, 1235)], fill=(110, 80, 52), outline=INK, width=7)
    d.polygon([(280, 1098), (620, 1098), (664, 1214), (236, 1214)], fill=(10, 10, 14), outline=INK, width=4)
    d.polygon([(280, 1098), (620, 1098), (624, 1118), (276, 1118)], fill=(40, 34, 30))


# ------------------------------------------------------------------ 7 flee: into the lifeboat, into the mist
def s_flee(t, D):
    s = ST.sea_set("overcast", seed=11, horizon=940)
    img = s.render(t, D, move="pan_left", amount=0.7)
    ship(img, t, 760, 1150, 0.62, roll=0.8)
    front_water(img, t, 1150, seed=5)
    bx = lerp(430, 230, ease(clamp(t / D)))
    gone = t > 2.75
    yawl(img, t, bx, 1232, 0.95, people=7, seed=44, lost=gone)
    SV.fog_creep(img, t, clamp((t - 1.3) / 1.4), 1290, col=(206, 210, 218), alpha=235, height=420, from_left=True, seed=6)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 8 drift: the log left behind, the ship sails on
def _desk(L):
    d = ImageDraw.Draw(L)
    d.polygon([(60, 1060), (1020, 1060), (1080, 1210), (0, 1210)], fill=(118, 80, 50), outline=INK, width=6)
    d.rectangle([0, 1210, 1080, 1250], fill=(88, 60, 38), outline=INK, width=5)
    # the open log book
    d.polygon([(260, 1000), (540, 1020), (540, 1150), (230, 1130)], fill=(240, 232, 210), outline=INK, width=5)
    d.polygon([(540, 1020), (820, 1000), (850, 1130), (540, 1150)], fill=(230, 220, 196), outline=INK, width=5)
    for k in range(6):
        d.line([(280, 1035 + k * 17), (520, 1048 + k * 17)], fill=(110, 110, 130), width=3)
        if k < 3: d.line([(560, 1048 + k * 17), (800, 1035 + k * 17)], fill=(110, 110, 130), width=3)
    d.ellipse([880, 1060, 960, 1110], fill=(30, 30, 40), outline=INK, width=4)               # ink well
    d.line([(860, 1040), (960, 960)], fill=(236, 230, 210), width=6)                          # quill
    d.rectangle([90, 1040, 210, 1110], fill=(70, 76, 80), outline=INK, width=5)               # the log slate
    d.rectangle([102, 1052, 198, 1098], fill=(46, 52, 56))
    for k in range(3): d.line([(110, 1062 + k * 12), (180 - k * 20, 1062 + k * 12)], fill=(200, 200, 200), width=2)


def _porthole(L):
    d = ImageDraw.Draw(L)
    d.ellipse([340, 300, 740, 700], fill=(170, 130, 60), outline=INK, width=8)
    d.ellipse([370, 330, 710, 670], fill=(0, 0, 0, 0), outline=INK, width=6)


def s_drift(t, D):
    s = ST.interior_set("cabin", "day", seed=12, floor_y=1180, window=False)
    img = s.render(t, D, move="push")
    # the sea seen through the porthole, tilting as she sails on
    sea = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sea)
    hz = 500 + 60 * math.sin(t * 1.3)
    tilt = 70 * math.sin(t * 1.1)
    d.rectangle([340, 300, 740, 700], fill=(150, 170, 190))
    d.polygon([(340, hz - tilt), (740, hz + tilt), (740, 700), (340, 700)], fill=(56, 82, 104))
    for k in range(4):
        y = hz + 30 + k * 40
        d.line([(340, y - tilt * 0.9), (740, y + tilt * 0.9)], fill=(110, 140, 160), width=4)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([370, 330, 710, 670], fill=255)
    img.paste(sea, (0, 0), m)
    ST.stamp(img, "mc_port", _porthole)
    ST.god_rays(img, (540, 500), (540, 1150), (230, 236, 240), n=5, a=26, t=t)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ST.stamp(lay, "mc_desk", _desk)
    lay = lay.rotate(1.6 * math.sin(t * 1.1), resample=Image.BICUBIC, center=(540, 1300))
    img.alpha_composite(lay)
    if t > 0.5:
        SV.keep_box([230, 800, 850, 880], 14)
        SV._label(img, 540, 840, "THE LOG, LEFT BEHIND", size=50, bg=INK, p=pop(t, 0.5))
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 1 empty: the boarding party finds nobody
def _coils(L):
    d = ImageDraw.Draw(L)
    for cx, cy in ((250, 1160), (620, 1210)):
        for k in range(5):
            d.ellipse([cx - 110 + k * 12, cy - 34 + k * 4, cx + 110 - k * 12, cy + 34 - k * 4], outline=INK, width=13)
            d.ellipse([cx - 110 + k * 12, cy - 34 + k * 4, cx + 110 - k * 12, cy + 34 - k * 4], outline=(176, 150, 104), width=7)
    d.rectangle([470, 1120, 610, 1200], fill=(84, 60, 40), outline=INK, width=5)            # a closed companionway
    d.polygon([(460, 1120), (540, 1070), (620, 1120)], fill=(110, 80, 52), outline=INK, width=5)


def s_empty(t, D):
    img = deck_render(t, D, 13, "overcast", "pan_right", 0.6)
    ST.stamp(img, "mc_coils", _coils)
    pose = ST.act(t, [(0, "stand"), (0.6, "hands_head")])
    ST.person(img, 800, 1245, 420, ST.look("sailor", seed=8), silhouette=True, pose=pose, facing=-1, t=t, rim=(230, 220, 200))
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 5b gone: and so was everyone
def s_gone(t, D):
    s = ST.sea_set("overcast", seed=14, horizon=1000)
    img = s.render(t, D, move="rise", amount=0.8)
    ship(img, t, 540, 1190, 0.7, roll=1.0, drift=lerp(30, -30, t / D))
    front_water(img, t, 1190, seed=6)
    return ST.grade(img, "cold")
