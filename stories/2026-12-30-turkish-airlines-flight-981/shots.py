"""Turkish Airlines Flight 981 (1974): scene functions. A DC-10's rear cargo door blows out over France; the cabin
floor above the hold collapses and cuts the control cables to the tail; 77 seconds later it hits Ermenonville forest;
346 dead. The twist: the same door had blown off a DC-10 over Windsor in 1972; the handle could be forced shut while
the latches stayed open; a support plate was ordered, the records said this jet had it, it didn't."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import mapkit as MK
from severity import W, H, INK, ease, clamp, lerp, mix

RED = (214, 44, 40)
WIN = (40, 52, 72)
GRN = (110, 220, 120)


# ------------------------------------------------------------------ the DC-10, side view, NOSE TO THE LEFT
# (so we see its left side, where the aft cargo door is). Plane units: +x towards the nose, centre line y 0.
CW, CH = 1400, 900
DOOR = (-330, -250, 6, 46)            # aft cargo door: x0, x1, y0, y1 (plane units, lower left side behind the wing)


def _P(s):
    ox, oy = CW * s / 2, CH * s / 2
    return lambda x, y: (ox - x * s, oy + y * s)


def _plane_draw(L, s, livery="thy", door=True, dusk=False):
    d = ImageDraw.Draw(L); P = _P(s)
    lw = max(3, int(6 * s))
    top_c, belly_c = (240, 240, 236), (178, 184, 192)
    cheat, fin_c = (RED, RED) if livery == "thy" else ((40, 70, 150), (200, 204, 212))
    if livery != "thy": top_c, belly_c = (206, 210, 216), (160, 166, 176)
    dim = (lambda c: mix(c, (120, 80, 90), 0.25)) if dusk else (lambda c: c)
    # far wing and far tailplane
    d.polygon([P(90, -12), P(220, -12), P(-40, -170), P(-140, -172)], fill=dim((150, 156, 166)), outline=INK, width=lw)
    d.polygon([P(-430, -40), P(-480, -40), P(-600, -110), P(-560, -112)], fill=dim((160, 166, 176)), outline=INK, width=lw)
    # fin with the tail engine through its base
    d.polygon([P(-400, -112), P(-520, -330), P(-585, -334), P(-560, -110)], fill=dim(fin_c), outline=INK, width=lw)
    if livery == "thy":
        d.ellipse(B(P(-470, -260), P(-530, -200)), fill=dim((245, 245, 240)), outline=INK, width=max(2, lw // 2))
    d.rounded_rectangle(B(P(-370, -114), P(-600, -66)), radius=int(22 * s), fill=dim((214, 216, 222)), outline=INK, width=lw)
    d.ellipse(B(P(-360, -112), P(-386, -68)), fill=(30, 32, 38), outline=INK, width=max(2, lw // 2))
    # wide-body fuselage
    top = [P(-560, -40), P(-430, -56), P(400, -58), P(470, -50), P(515, -30), P(538, 0)]
    bot = [P(538, 0), P(515, 30), P(460, 52), P(-280, 58), P(-460, 24), P(-566, -8)]
    d.polygon(top + bot, fill=dim(belly_c), outline=INK, width=lw)
    d.polygon(top + [P(538, 2), P(-566, -6)], fill=dim(top_c))
    d.line(top, fill=INK, width=lw)
    d.line([P(-560, 2), P(400, 2), P(526, 8)], fill=dim(cheat), width=max(4, int(12 * s)))
    # windows and passenger doors
    for k in range(24):
        x = -380 + k * 32
        if any(abs(x - dx) < 22 for dx in (-330, 30, 400)): continue
        d.rounded_rectangle(B(P(x + 7, -32), P(x - 7, -18)), radius=max(2, int(5 * s)), fill=WIN, outline=INK, width=max(1, lw // 3))
    for dx in (-330, 30, 400):
        d.rounded_rectangle(B(P(dx + 16, -44), P(dx - 16, 0)), radius=max(2, int(6 * s)), outline=INK, width=max(2, lw // 2))
    # cockpit
    d.polygon([P(470, -44), P(512, -28), P(504, -16), P(464, -22)], fill=dim((60, 80, 110)), outline=INK, width=max(2, lw // 2))
    # the aft cargo door (closed): outline, handle recess and the small vent door
    if door:
        x0, x1, y0, y1 = DOOR
        d.rounded_rectangle(B(P(x0, y0), P(x1, y1)), radius=max(2, int(4 * s)), outline=INK, width=max(2, lw // 2))
        d.rectangle(B(P(x1 + 18, y1 - 14), P(x1 + 8, y1 - 4)), fill=dim((150, 156, 166)), outline=INK, width=max(1, lw // 3))
    # near wing with its engine pod
    d.polygon([P(70, 22), P(240, 22), P(-30, 260), P(-150, 266)], fill=dim((198, 202, 210)), outline=INK, width=lw)
    d.line([P(200, 36), P(-50, 248)], fill=dim((150, 156, 166)), width=max(2, lw // 2))
    d.polygon([P(170, 60), P(130, 60), P(110, 90), P(160, 90)], fill=dim((170, 174, 182)), outline=INK, width=max(2, lw // 2))
    d.rounded_rectangle(B(P(260, 78), P(90, 132)), radius=int(24 * s), fill=dim((214, 216, 222)), outline=INK, width=lw)
    d.ellipse(B(P(270, 80), P(244, 130)), fill=(30, 32, 38), outline=INK, width=max(2, lw // 2))
    # near tailplane
    d.polygon([P(-450, -20), P(-500, -16), P(-630, 46), P(-580, 48)], fill=dim((200, 204, 212)), outline=INK, width=lw)


def plane_sprite(s, livery="thy", door=True, dusk=False):
    def mk():
        L = Image.new("RGBA", (int(CW * s), int(CH * s)), (0, 0, 0, 0))
        _plane_draw(L, s, livery, door, dusk)
        if not door:                                    # the hole where the door was
            P = _P(s); d = ImageDraw.Draw(L); x0, x1, y0, y1 = DOOR
            d.rounded_rectangle(B(P(x0, y0), P(x1, y1)), radius=max(2, int(4 * s)), fill=(26, 22, 24), outline=INK, width=max(2, int(4 * s)))
            d.line([P(x0 - 10, y0 + 12), P(x1 + 30, y0 + 20)], fill=(70, 60, 58), width=max(2, int(5 * s)))   # sagging floor edge
        return ST.texture(L, 0.06, 3)
    return ST.cached(("dc10", s, livery, door, dusk), mk)


def B(a, b):
    return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]


def put(img, spr, x, y, ang=0.0):
    if abs(ang) > 0.05: spr = spr.rotate(ang, resample=Image.BICUBIC, expand=False)
    img.alpha_composite(spr, (int(x - spr.size[0] / 2), int(y - spr.size[1] / 2)))


def at(x, y, s, px, py, ang=0.0):
    """Screen point of plane point (px, py) for a plane drawn at (x, y), scale s, rotated ang degrees (CCW)."""
    sx, sy = -px * s, py * s
    a = math.radians(-ang)
    return x + sx * math.cos(a) - sy * math.sin(a), y + sx * math.sin(a) + sy * math.cos(a)


def door_piece(img, x, y, s, ang):
    pts = [(-46, -22), (46, -22), (46, 22), (-46, 22)]
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    P = [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    d = ImageDraw.Draw(img)
    d.polygon(P, fill=(180, 186, 194), outline=INK, width=max(3, int(5 * s)))
    d.line([P[0], P[2]], fill=(140, 146, 156), width=max(2, int(3 * s)))


def blowout(img, t, t_hit, x, y, s, ang=0.0, livery="thy", dusk=False):
    """The plane; at t_hit the aft cargo door blows off with a burst of white vapour and tumbles away behind."""
    if t < t_hit:
        put(img, plane_sprite(s, livery, True, dusk), x, y, ang); return
    a = t - t_hit
    put(img, plane_sprite(s, livery, False, dusk), x, y, ang)
    hx, hy = at(x, y, s, (DOOR[0] + DOOR[1]) / 2, (DOOR[2] + DOOR[3]) / 2, ang)
    FX.dust_burst(img, hx + 30 * s * a, hy + 10 * s, a, s=0.42 * s, col="white", seed=4, life=1.2)
    SV.flow(img, t, (hx, hy), (hx + 520 * s, hy + 200 * s), kind="air", strength=max(0.0, 1.0 - a / 1.6), spread=70 * s, n=30, seed=2)
    door_piece(img, hx + 460 * s * a, hy + 90 * s * a + 300 * s * a * a, s * 1.1, a * 380)
    FX.debris(img, hx, hy, a, n=12, s=0.6 * s, ground=H + 400, kind="steel", seed=8, power=0.8)


# ------------------------------------------------------------------ sky set: midday over the fields of France
def _fields(img, d, w, y0, seed, big):
    r = random.Random(seed)
    cols = [(150, 170, 100), (176, 160, 104), (120, 150, 90), (190, 176, 120), (110, 134, 84)]
    y = y0
    while y < H + 40:
        x = -60; hh = big * r.uniform(0.6, 1.0)
        while x < w + 60:
            ww = big * r.uniform(2.0, 4.0)
            d.polygon([(x, y), (x + ww, y - 8), (x + ww + 20, y + hh), (x + 10, y + hh + 6)], fill=r.choice(cols), outline=(90, 100, 70), width=3)
            x += ww
        y += hh
        big *= 1.25


def high_sky(mood="day", seed=1):
    far = ST.layer(("t9_fields_far", mood, seed), lambda im, d, w: _fields(im, d, w, 1260, seed, 50), tex=0.08)
    deck_c = {"day": (240, 242, 248), "dusk": (236, 200, 186)}[mood]

    def deck(im, d, w):
        r = random.Random(seed + 3); x = -100
        while x < w + 100:
            rr = r.uniform(70, 140)
            yy = 1180 + r.uniform(-60, 120)
            d.ellipse([x - rr, yy - rr * 0.5, x + rr, yy + rr * 0.6], fill=deck_c, outline=mix(deck_c, (100, 110, 130), 0.35), width=4)
            x += rr * r.uniform(1.6, 3.0)
    near = ST.layer(("t9_deck", mood, seed), deck, tex=0.06)

    def wisps(t):
        lay = Image.new("RGBA", (W + 440, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed + 9)
        for k in range(7):
            yy = r.uniform(250, 1050); ln = r.uniform(260, 520)
            x = (r.uniform(0, W + 900) + t * r.uniform(700, 1100)) % (W + 900) - 400
            d.rounded_rectangle([x, yy, x + ln, yy + r.uniform(10, 22)], radius=10, fill=(255, 255, 255, 70))
        return lay
    layers = [(ST.sky(mood, seed, 0.66), 0.0), (lambda t: ST.clouds(t, mood, seed, y0=200, y1=900, n=6, speed=-30), 0.1),
              (far, 0.3), (near, 0.7), (wisps, 0.0)]
    return ST.Set(layers, mood)


# ------------------------------------------------------------------ forest set: Ermenonville, pines and birches
def _pines(img, d, w, base, hmin, hmax, col, seed, dense):
    r = random.Random(seed); x = -40
    while x < w + 40:
        h = r.uniform(hmin, hmax); ww = h * 0.32
        for k in range(4):
            yy = base - h + k * h * 0.22
            d.polygon([(x, yy), (x - ww * (0.4 + 0.2 * k), yy + h * 0.32), (x + ww * (0.4 + 0.2 * k), yy + h * 0.32)],
                      fill=mix(col, (255, 255, 255), 0.04 * k), outline=mix(col, INK, 0.5), width=3)
        d.rectangle([x - 6, base - h * 0.1, x + 6, base + 10], fill=mix(col, (60, 40, 30), 0.5))
        x += ww * dense * r.uniform(0.7, 1.2)


def forest_set(mood="day", seed=1, smoke=False):
    far = ST.layer(("t9_pfar", seed), lambda im, d, w: _pines(im, d, w, 1120, 150, 240, (70, 96, 84), seed, 0.9), tex=0.08)
    mid = ST.layer(("t9_pmid", seed), lambda im, d, w: (d.rectangle([0, 1180, w, H], fill=(96, 112, 64)),
                                                           _pines(im, d, w, 1210, 260, 380, (46, 72, 56), seed + 1, 1.1)), tex=0.1)

    def near(im, d, w):
        d.rectangle([0, 1330, w, H], fill=(120, 110, 66))
        r = random.Random(seed + 5)
        for k in range(90):
            x = r.uniform(0, w); y = r.uniform(1340, H)
            d.line([(x, y), (x + r.uniform(-14, 14), y - r.uniform(20, 50))], fill=(170, 150, 90), width=3)
    nl = ST.layer(("t9_pnear", seed), near, tex=0.12)
    return ST.Set([(ST.sky(mood, seed, 0.6), 0.0), (lambda t: ST.clouds(t, mood, seed, y0=200, y1=700, n=5, speed=6), 0.1),
                   (far, 0.3), (mid, 0.55), (nl, 0.9)], mood)


# ------------------------------------------------------------------ 0 hook: the cargo door tears off
T_HOOK = 0.75
def s_hook(t, D):
    img = high_sky("day", 2).render(t, D, move="push")
    x = 580 - 30 * t; y = 840 + 8 * math.sin(t * 1.4)
    ang = 3 * ease(clamp((t - T_HOOK - 0.3) / 1.2))
    blowout(img, t, T_HOOK, x, y, 0.8, ang)
    ST.god_rays(img, (900, 200), (540, 900), (255, 250, 230), n=4, a=20, t=t)
    hx, hy = at(x, y, 0.8, -290, 26, ang)
    img = FX.impact_frame(img, t - T_HOOK, hx, hy)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 1 map: Orly to the Ermenonville forest
def s_map(t, D):
    img = MK.atlas(t, D, 49.1417, 2.633, "ERMENONVILLE, FRANCE", year=1974,
                   route=[(48.7262, 2.3652), (48.85, 2.75), (48.96, 2.88), (49.1417, 2.633)])
    SV.keep_box([310, 360, 770, 600], 20)
    SV.counter(img, 540, 470, SV.count_to(t, 0.3, 1.3, 346), label="PEOPLE ON BOARD", size=110)
    return img


# ------------------------------------------------------------------ 2 stakes: 346 people on board (boarding at Orly)
def s_stakes(t, D):
    s = ST.outdoor_set("concrete", "day", seed=5, horizon=1000, mountains=False, trees=0)
    img = s.render(t, D, move="pan_left", amount=0.5)
    ST.contact_shadow(img, 560, 1130, 950, a=120)
    put(img, plane_sprite(0.78), 560, 880)
    d = ImageDraw.Draw(img)                                    # stairs up to the forward door
    fx_, fy_ = at(560, 880, 0.78, 400, -10)
    d.polygon([(fx_ - 20, fy_), (fx_ + 20, fy_), (fx_ + 120, 1128), (fx_ + 50, 1128)], fill=(230, 230, 226), outline=INK, width=5)
    for k in range(8):
        yy = fy_ + 20 + k * 30
        d.line([(fx_ - 14 + k * 11, yy), (fx_ + 22 + k * 12, yy)], fill=INK, width=3)
    ST.crowd(img, 230, 520, 1130, 8, 150, seed=21, t=t, col=(30, 30, 40), rim=(255, 230, 190), rows=1)
    x, travel = ST.walk_x(t, 0, 760, -0.9 * 400, 400)
    ST.person(img, x, 1250, 400, ST.look("civilian", seed=11), pose="walk", facing=-1, t=t, travel=travel, light=(800, 250))
    x2, tr2 = ST.walk_x(t, 0, 960, -0.9 * 380, 380)
    ST.person(img, x2, 1256, 380, ST.look("civilian", seed=14), pose="walk", facing=-1, t=t, travel=tr2, light=(800, 250))
    SV.keep_box([300, 390, 780, 660], 20)
    SV.counter(img, 540, 520, SV.count_to(t, 0.15, 1.1, 346), label="PEOPLE ON BOARD", size=130)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 3/4 the cutaway: cabin floor over the hold, cables under it
CX, CY, CS = -504, 900, 3.6                 # a close-up of the rear fuselage: the door in the middle of the screen


def _cut(L, sag, snap, hole):
    """Blueprint inside: cabin floor, seats, the hold below, control cables running aft under the floor."""
    d = ImageDraw.Draw(L)
    P = lambda px, py: at(CX, CY, CS, px, py)
    top, bot = P(0, -58)[1], P(0, 58)[1]
    d.rectangle([-20, top, W + 20, bot], fill=(26, 40, 70))
    x0, x1 = sorted((P(DOOR[0] - 60, 0)[0], P(DOOR[1] + 60, 0)[0]))      # the floor section over the door (screen x0 < x1)
    fy = P(0, 6)[1]
    xs = list(range(-20, W + 40, 20))
    pts = []
    for x in xs:
        dip = 0.0
        if x0 - 40 < x < x1 + 40:
            u = clamp((x - (x0 - 40)) / (x1 - x0 + 80)); dip = sag * 150 * math.sin(math.pi * u)
        pts.append((x, fy + dip))
    d.line(pts, fill=(160, 200, 240), width=8)                                       # cabin floor
    for k in range(9):                                                               # seat rows on it
        x = 20 + k * 118
        dy = next(py for px, py in pts if px >= x) - fy
        d.rounded_rectangle([x, fy + dy - 120, x + 60, fy + dy - 8], radius=14, outline=(150, 190, 230), width=5)
    d.text((W / 2, fy + 70), "CARGO HOLD", font=SV.F(SV.BLACK, 34), fill=(120, 160, 200), anchor="mm")
    # control cables (to the tail on the right side of the screen... the tail is to the right because the nose is left)
    for k, cy in enumerate((fy + 16, fy + 30)):
        col = (255, 210, 60) if snap <= 0 else mix((255, 210, 60), (255, 70, 60), clamp(snap * 3))
        if snap <= 0:
            seg = [(x, py + 16 + 14 * k) for x, py in pts]
            d.line(seg, fill=col, width=6)
        else:
            gap = 30 + 90 * clamp(snap * 2)
            mid = (x0 + x1) / 2
            left = [(x, py + 16 + 14 * k) for x, py in pts if x < mid - gap]
            right = [(x, py + 16 + 14 * k + 40 * clamp(snap * 2) * clamp((x - mid) / 300)) for x, py in pts if x > mid + gap]
            if len(left) > 1: d.line(left, fill=col, width=6)
            if len(right) > 1: d.line(right, fill=col, width=6)
    if hole:
        dx0, dy0 = P(DOOR[0], DOOR[2]); dx1, dy1 = P(DOOR[1], DOOR[3])
        d.rectangle([min(dx0, dx1), dy0, max(dx0, dx1), dy1], fill=(10, 14, 24), outline=(255, 90, 70), width=5)
    return x0, x1, fy


def _cutaway(t, D, sag, snap, seed, move):
    outside = high_sky("day", seed).render(t, D, move=move, amount=0.4)
    put(outside, plane_sprite(CS, door=False), CX, CY)
    inside = outside.copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x0, x1, fy = _cut(lay, sag, snap, True); inside.alpha_composite(lay)
    inside = SV.blueprint(inside, keep=0.55)
    return outside, inside, x0, x1, fy


def s_floor(t, D):
    sag = ease(clamp((t - 0.35) / 0.7))
    outside, inside, x0, x1, fy = _cutaway(t, D, sag, 0.0, 6, "pan_left")
    mid = (x0 + x1) / 2
    SV.flow(inside, t, (mid, fy - 60), (mid, fy + 160), kind="air", strength=0.9, spread=150, n=40, seed=3)
    hx, hy = at(CX, CY, CS, (DOOR[0] + DOOR[1]) / 2, 30)
    SV.flow(inside, t, (hx, hy), (hx + 300, hy + 260), kind="air", strength=1.0, spread=90, n=30, seed=4)
    img = SV.xray(outside, inside, clamp(t / 0.35))
    if t > 0.9:
        SV.callout(img, mid, fy + 90 * sag, 300, 560, "CABIN FLOOR", clamp((t - 0.9) / 0.35), col=(255, 120, 100))
    return ST.grade(img, "cold")


T_SNAP = 0.55
def s_cables(t, D):
    snap = max(0.0, t - T_SNAP)
    outside, inside, x0, x1, fy = _cutaway(t, D, 1.0, snap, 7, "push")
    mid = (x0 + x1) / 2
    if snap > 0:
        FX.sparks(inside, mid, fy + 24, snap, n=20, s=0.9, seed=5)
    img = SV.xray(outside, inside, 1.0)
    img = FX.impact_frame(img, t - T_SNAP, mid, fy + 24, dur=0.08, hot_r=260)
    img = SV.freeze(img, clamp((t - 1.0) / 0.3) * 0.6)
    SV.callout(img, mid + 160, fy + 36, 760, 600, "CONTROL CABLES", clamp((t - 0.2) / 0.35), col=(255, 210, 60))
    if t > 1.1:
        SV.callout(img, W - 60, fy + 40, 800, 1180, "TO THE TAIL", clamp((t - 1.1) / 0.35))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 5 impact: 77 seconds, then the forest
T_IMP = 2.7
def s_impact(t, D):
    img = forest_set("day", 3).render(t, D, move="pan_left", amount=0.6)
    u = clamp(t / T_IMP)
    x = lerp(1180, 520, u); y = lerp(380, 1150, u ** 1.4); ang = lerp(14, 24, u)
    if t < T_IMP:
        put(img, plane_sprite(0.5, door=False), x, y, ang)
        SV.flow(img, t, (x + 160, y - 120), (x + 600, y - 420), kind="air", strength=0.8, spread=60, n=30, seed=6)
    a = t - T_IMP
    if a >= 0:
        FX.dust_burst(img, 520, 1200, a, s=0.75, col="dark", seed=6, life=3.0)
        FX.debris(img, 520, 1170, a, n=26, s=1.0, ground=1330, kind="wood", seed=9, power=1.2)
        FX.debris(img, 540, 1160, a, n=14, s=0.8, ground=1330, kind="steel", seed=10, power=1.0)
        FX.smoke_plume(img, 560, 1200, t, s=0.9, col="dark", seed=4, age=a)
    img = FX.impact_frame(img, a, 520, 1180)
    SV.keep_box([300, 300, 780, 560], 20)
    SV.counter(img, 540, 430, SV.count_to(t, 0.0, T_IMP, 77), label="SECONDS", size=130)
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 6 nobody survived: the quiet forest, a suitcase
def _case(L):
    d = ImageDraw.Draw(L)
    d.polygon([(360, 1290), (720, 1262), (740, 1420), (372, 1450)], fill=(120, 70, 44), outline=INK, width=7)
    d.polygon([(360, 1290), (720, 1262), (700, 1236), (350, 1262)], fill=(150, 92, 58), outline=INK, width=6)
    d.line([(366, 1360), (730, 1336)], fill=(80, 46, 30), width=8)
    d.rounded_rectangle([500, 1220, 580, 1250], radius=12, outline=INK, width=8)
    for bx in (440, 640):
        d.rectangle([bx - 8, 1270, bx + 8, 1300], fill=(200, 180, 120), outline=INK, width=3)
    # broken, leaning trunks behind it
    for x0, x1, y1 in ((120, 300, 900), (980, 800, 860), (860, 1000, 980)):
        d.polygon([(x0 - 16, 1240), (x0 + 16, 1240), (x1 + 10, y1), (x1 - 10, y1)], fill=(96, 74, 54), outline=INK, width=5)
        d.polygon([(x1 - 10, y1), (x1 + 10, y1), (x1 + 26, y1 - 20), (x1 - 4, y1 - 34)], fill=(196, 160, 110), outline=INK, width=4)


def s_none(t, D):
    img = forest_set("day", 8).render(t, D, move="push", amount=0.7)
    FX.smoke_plume(img, 820, 1150, t, s=0.7, col="dark", seed=12, age=6 + t)
    ST.stamp(img, "t9_case", _case)
    ST.god_rays(img, (200, 200), (560, 1200), (255, 236, 200), n=5, a=22, t=t)
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ the door close-up (twist, handle, records)
DX0, DY0, DX1, DY1 = 200, 560, 880, 1060


def _skin(L):
    d = ImageDraw.Draw(L)
    d.polygon([(-40, 360), (W + 40, 330), (W + 40, 1240), (-40, 1270)], fill=(206, 210, 216), outline=INK, width=8)
    d.line([(-40, 470), (W + 40, 452)], fill=RED, width=26)
    for k in range(4):
        y0 = 560 + k * 180
        d.line([(-40, y0 + 8), (W + 40, y0 - 8)], fill=(186, 190, 198), width=4)
    d.rounded_rectangle([DX0, DY0, DX1, DY1], radius=26, fill=(190, 196, 204), outline=INK, width=9)
    d.line([(DX0 + 20, DY0 + 30), (DX1 - 20, DY0 + 30)], fill=(150, 156, 166), width=6)              # hinge at the top
    for x in range(DX0 + 30, DX1 - 10, 40):
        for y in (DY0 - 24, DY1 + 24):
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(170, 172, 178), outline=INK, width=2)
    d.rounded_rectangle([700, 900, 840, 1030], radius=14, fill=(120, 126, 136), outline=INK, width=6)  # handle recess
    d.rectangle([600, 920, 680, 980], fill=(170, 176, 186), outline=INK, width=5)                       # vent door
    d.text((540, 640), "CARGO", font=SV.F(SV.BLACK, 40), fill=(120, 126, 136), anchor="mm")


def handle(img, ang):
    """The door handle, pivot in its recess: ang 0 = closed (flush), 90 = open (sticking out)."""
    a = math.radians(-ang)
    px, py = 770, 1010
    tip = (px + 0 * math.cos(a) - 110 * math.sin(a) * 0, py - 100 * math.cos(math.radians(ang)) + 0)
    tip = (px + 120 * math.sin(math.radians(ang)), py - 100 * math.cos(math.radians(ang)))
    d = ImageDraw.Draw(img)
    d.line([(px, py), tip], fill=INK, width=30); d.line([(px, py), tip], fill=(230, 200, 60), width=18)
    d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=(80, 80, 86), outline=INK, width=4)


def _latches(L, close, plate):
    """X-ray inside the door: four C-shaped latch hooks along the bottom and the spools they should wrap round."""
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([DX0, DY0, DX1, DY1], radius=26, outline=(160, 200, 240), width=6)
    for k in range(4):
        x = DX0 + 110 + k * 150
        sx, sy = x, DY1 + 26
        d.ellipse([sx - 20, sy - 20, sx + 20, sy + 20], outline=(160, 200, 240), width=6)                   # spool on the frame
        rot = lerp(80, 0, close)
        hx, hy = x - 34, DY1 - 40
        a0 = math.radians(rot)
        pts = []
        for j in range(12):
            th = math.radians(-60 + j * 22) + a0
            pts.append((sx + 44 * math.cos(th) - 0 * math.sin(th), sy + 44 * math.sin(th)))
        col = GRN if close > 0.95 else (255, 90, 70)
        d.line(pts, fill=col, width=10)
        d.line([(hx, hy), pts[0]], fill=col, width=10)
    d.line([(DX0 + 80, DY1 - 40), (DX1 - 80, DY1 - 40)], fill=(160, 200, 240), width=5)                     # torque tube
    d.line([(770, 1010), (DX1 - 80, DY1 - 40)], fill=(160, 200, 240), width=5)                              # linkage to the handle
    if plate:
        d.rectangle([720, 940, 860, 990], fill=(90, 220, 140), outline=INK, width=4)


# ------------------------------------------------------------------ 7 twist: the real killer was a missing fix
def s_twist(t, D):
    s = ST.interior_set("hangar", "night", seed=11, floor_y=1250, window=False)
    img = s.render(t, D, move="push")
    ST.stamp(img, "t9_skin", _skin)
    handle(img, 0)
    ST.god_rays(img, (540, 120), (540, 900), (255, 236, 200), n=5, a=26, t=t)
    g = clamp((t - 2.0) / 0.4)
    SV.glow(img, 790, 965, 140, (255, 70, 50), 0.25 + 0.45 * g * (0.8 + 0.2 * math.sin(t * 8)))
    SV.emit_circle(790, 965, 60)
    d = ImageDraw.Draw(img)
    if g > 0:
        d.rectangle([720, 940, 860, 990], outline=(255, 90, 70) + (int(255 * g),), width=6)
    ST.person(img, 170, 1300, 440, ST.look("official", seed=9), silhouette=True, pose=ST.act(t, [(0, "stand"), (1.9, "point")]),
              facing=1, t=t, rim=(255, 230, 200))
    if t > 2.3:
        SV.callout(img, 790, 965, 560, 1170, "NO SUPPORT PLATE", clamp((t - 2.3) / 0.4), col=(255, 120, 100))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 8 Windsor 1972: the same door off another DC-10
T_WIN = 2.8
def s_windsor(t, D):
    img = high_sky("dusk", 9).render(t, D, move="pan_right", amount=0.5)
    x = 600 - 40 * t; y = 860
    blowout(img, t, T_WIN, x, y, 0.72, 0.0, livery="aa", dusk=True)
    hx, hy = at(x, y, 0.72, -290, 26)
    img = FX.impact_frame(img, t - T_WIN, hx, hy, dur=0.08, hot_r=300)
    SV._label(img, 540, 480, "OVER WINDSOR, CANADA · 1972", size=46, p=clamp((t - 0.2) / 0.3))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 9 the handle closed, the latches open (x-ray, freeze)
def s_handle(t, D):
    s = ST.interior_set("hangar", "day", seed=13, floor_y=1250, window=True)
    outside = s.render(t, D, move="push", amount=0.5)
    ST.stamp(outside, "t9_skin", _skin)
    c = ease(clamp((t - 0.2) / 0.7))
    handle(outside, lerp(90, 0, c))
    inside = Image.new("RGBA", (W, H), (14, 26, 50, 255))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _latches(lay, 0.25 * c, False); inside.alpha_composite(lay)
    inside = SV.blueprint(inside, keep=0.5)
    img = SV.xray(outside, inside, clamp((t - 0.5) / 0.5) * 0.85)
    handle(img, lerp(90, 0, c))
    img = SV.freeze(img, clamp((t - 1.8) / 0.3) * 0.6)
    SV.callout(img, 790, 960, 700, 560, "HANDLE: CLOSED", clamp((t - 1.1) / 0.35), col=GRN)
    SV.callout(img, DX0 + 110, DY1 + 20, 360, 1180, "LATCHES: OPEN", clamp((t - 2.0) / 0.35), col=(255, 110, 90))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 10 the fix: a steel support plate (blueprint)
def s_plate(t, D):
    s = ST.interior_set("hangar", "day", seed=17, floor_y=1250, window=True)
    outside = s.render(t, D, move="pan_right", amount=0.5)
    ST.stamp(outside, "t9_skin", _skin)
    handle(outside, 0)
    inside = outside.copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _latches(lay, 0.25, False); inside.alpha_composite(lay)
    inside = SV.blueprint(inside, keep=0.5)
    img = SV.xray(outside, inside, clamp(t / 0.35))
    u = ease(clamp((t - 0.4) / 0.8))                       # the plate slides in from the right and settles over the linkage
    px = lerp(1200, 790, u)
    d = ImageDraw.Draw(img)
    d.rectangle([px - 70, 940, px + 70, 990], fill=(90, 220, 140), outline=INK, width=5)
    for bx in (px - 50, px + 50):
        d.ellipse([bx - 8, 957, bx + 8, 973], fill=(40, 120, 70), outline=INK, width=2)
    SV.glow(img, px, 965, 110, (120, 255, 160), 0.35 * u)
    SV.callout(img, px, 965, 600, 600, "STEEL SUPPORT PLATE", clamp((t - 1.2) / 0.35), col=GRN)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 11 the fix ordered; the records said done; it wasn't
T_STAMP, T_REVEAL = 0.6, 2.35
def _book(L):
    d = ImageDraw.Draw(L)
    d.polygon([(110, 600), (540, 640), (970, 600), (990, 1200), (540, 1250), (90, 1200)], fill=(236, 226, 200), outline=INK, width=8)
    d.line([(540, 640), (540, 1250)], fill=(170, 150, 120), width=6)
    for k in range(12):
        y = 700 + k * 40
        d.line([(140, y), (510, y + 16)], fill=(190, 180, 160), width=3)
        d.line([(570, y + 16), (950, y)], fill=(190, 180, 160), width=3)
    f = SV.F(SV.BLACK, 30)
    d.text((570, 760), "AFT CARGO DOOR", font=f, fill=(60, 50, 40))
    d.text((570, 810), "SUPPORT PLATE", font=f, fill=(60, 50, 40))
    d.text((140, 760), "MAINTENANCE", font=f, fill=(60, 50, 40))
    d.text((140, 810), "RECORD", font=f, fill=(60, 50, 40))


def s_records(t, D):
    s = ST.interior_set("office", "night", seed=15, floor_y=1300, window=False)
    img = s.render(t, D, move="push", amount=0.6)
    ST.stamp(img, "t9_book", _book)
    ST.god_rays(img, (760, 120), (700, 900), (255, 230, 180), n=4, a=24, t=t)
    p = SV.pop(t, T_STAMP, 0.25)
    if p > 0:
        sc = lerp(1.8, 1.0, clamp((t - T_STAMP) / 0.15))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        f = SV.F(SV.BLACK, int(96 * sc))
        d.rounded_rectangle([760 - 170 * sc, 960 - 70 * sc, 760 + 170 * sc, 960 + 70 * sc], radius=16, outline=(40, 150, 70, 230), width=10)
        d.text((760, 960), "DONE", font=f, fill=(40, 150, 70, 230), anchor="mm")
        lay = lay.rotate(-8, center=(760, 960), resample=Image.BICUBIC)
        img.alpha_composite(lay)
    if t > T_REVEAL - 0.3:
        outside = img
        inside = Image.new("RGBA", (W, H), (14, 26, 50, 255))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _skin(lay); _latches(lay, 0.25, False)
        inside.alpha_composite(lay); inside = SV.blueprint(inside, keep=0.45)
        img = SV.xray(outside, inside, clamp((t - T_REVEAL + 0.3) / 0.35))
        g = clamp((t - T_REVEAL) / 0.25)
        if g > 0:
            d = ImageDraw.Draw(img); c = (255, 70, 60, int(255 * g))
            d.rectangle([720, 940, 860, 990], outline=c, width=7)
            d.line([(700, 920), (880, 1010)], fill=c, width=14); d.line([(880, 920), (700, 1010)], fill=c, width=14)
            SV.callout(img, 790, 965, 560, 1180, "NEVER FITTED", g, col=(255, 120, 100))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 11 end: the forest, the memorial stone, the lines
def _stone(L):
    d = ImageDraw.Draw(L)
    d.polygon([(470, 1250), (500, 900), (560, 870), (620, 905), (640, 1250)], fill=(170, 168, 160), outline=INK, width=7)
    d.line([(560, 875), (580, 1250)], fill=(140, 138, 130), width=4)
    d.rectangle([250, 1240, 860, 1300], fill=(150, 148, 142), outline=INK, width=6)
    for x in range(250, 860, 76):
        d.line([(x, 1240), (x, 1300)], fill=(120, 118, 112), width=3)


def s_end(t, D):
    img = forest_set("dawn", 12).render(t + 2.0, D + 2.0, move="push", amount=0.6)
    ST.stamp(img, "t9_stone", _stone)
    ST.god_rays(img, (980, 220), (540, 1100), (255, 220, 170), n=6, a=28, t=t)
    g = ease(clamp((t - 0.2) / 0.5))
    if g > 0:
        img = Image.blend(img, Image.new("RGBA", (W, H), (10, 10, 16, 255)), 0.35 * g)
        SV.keep_box([140, 440, 940, 860], 24); d = ImageDraw.Draw(img)
        d.rounded_rectangle([140, 440, 940, 860], radius=24, fill=(20, 18, 24), outline=(230, 220, 200), width=4)
        for k, (txt, sz, col) in enumerate((("In memory of", 46, (230, 220, 200)), ("the 346 people", 72, (255, 255, 255)),
                                             ("who lost their lives", 46, (230, 220, 200)),
                                             ("Ermenonville Forest, France · 3 March 1974", 30, (200, 190, 170)))):
            d.text((540, 520 + k * 95 + (10 if k == 3 else 0)), txt, font=SV.F(SV.BLACK, sz), fill=col + (int(255 * g),), anchor="mm")
    return ST.grade(img, "dawn")
