"""The de Havilland Comet crashes (1954): scene functions. The world's first jet airliner tears apart at 27,000 ft off
Elba; the fleet is fixed and flies again; another breaks up at night; the real killer was the small ADF aerial window
in the roof: every flight the cabin swelled with pressure, cracks crept from punched rivet holes at its corner; the
water-tank test fuselage split open."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
from severity import W, H, INK, ease, clamp, lerp, mix

TOP, BELLY, CHEAT = (238, 238, 234), (176, 182, 190), (34, 52, 96)
WIN = (40, 52, 72)
RED = (226, 60, 50)


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


# ------------------------------------------------------------------ the Comet 1, side view, nose to the right
# drawn once onto a canvas CW x CH (plane units: fuselage x -540..520, centre line y 0), scale s
CW, CH = 1300, 760


def _plane_draw(L, s, gear=False, night=False, glow_adf=False):
    d = ImageDraw.Draw(L)
    ox, oy = CW * s / 2, CH * s / 2
    P = lambda x, y: (ox + x * s, oy + y * s)
    lw = max(3, int(6 * s))
    dim = (lambda c: mix(c, (40, 50, 80), 0.45)) if night else (lambda c: c)
    # far wing (behind the fuselage)
    d.polygon([P(60, -10), P(150, -10), P(-60, -150), P(-130, -150)], fill=dim((150, 156, 166)), outline=INK, width=lw)
    # tailplane far side
    d.polygon([P(-430, -30), P(-470, -30), P(-560, -90), P(-520, -90)], fill=dim((160, 166, 176)), outline=INK, width=lw)
    if gear:
        for gx, gh in ((330, 170), (10, 190)):
            d.rectangle([*P(gx - 7, 30), *P(gx + 7, gh - 20)], fill=(90, 92, 98), outline=INK, width=max(2, lw // 2))
            d.ellipse([*P(gx - 30, gh - 50), *P(gx + 30, gh + 10)], fill=(30, 30, 34), outline=INK, width=lw)
            d.ellipse([*P(gx - 12, gh - 32), *P(gx + 12, gh - 8)], fill=(120, 120, 126))
    # fin
    d.polygon([P(-400, -38), P(-505, -235), P(-560, -240), P(-545, -30)], fill=dim(TOP), outline=INK, width=lw)
    d.line([P(-470, -180), P(-540, -185)], fill=dim(CHEAT), width=max(3, int(8 * s)))
    # fuselage: a long tube, rounded nose, tapering tail
    top = [P(-545, -30), P(-420, -42), P(380, -44), P(450, -36), P(500, -20), P(522, 0)]
    bot = [P(522, 0), P(500, 22), P(440, 40), P(-300, 44), P(-450, 18), P(-548, -6)]
    d.polygon(top + bot, fill=dim(BELLY), outline=INK, width=lw)
    d.polygon(top + [P(522, 0), P(-548, -4)], fill=dim(TOP))
    d.line(top, fill=INK, width=lw)
    d.line([P(-545, 2), P(380, 2), P(510, 6)], fill=dim(CHEAT), width=max(4, int(12 * s)))
    # passenger windows
    for k in range(17):
        x = -300 + k * 34
        if 140 < x < 210: continue
        d.rounded_rectangle([*P(x - 9, -24), *P(x + 9, -10)], radius=max(2, int(5 * s)), fill=(255, 226, 150) if night else WIN,
                            outline=INK, width=max(1, lw // 3))
    # cockpit
    d.polygon([P(452, -34), P(492, -22), P(484, -12), P(446, -18)], fill=dim((60, 80, 110)), outline=INK, width=max(2, lw // 2))
    d.polygon([P(420, -40), P(448, -34), P(444, -18), P(418, -22)], fill=dim((60, 80, 110)), outline=INK, width=max(2, lw // 2))
    # the two ADF aerial windows on the roof, just ahead of the wing
    for ax in (250, 300):
        d.rounded_rectangle([*P(ax - 16, -50), *P(ax + 16, -40)], radius=max(2, int(3 * s)),
                            fill=(255, 90, 70) if glow_adf else dim((90, 110, 130)), outline=INK, width=max(1, lw // 2))
    # near wing with the engines buried in its root (intakes at the leading edge)
    d.polygon([P(40, 18), P(190, 18), P(-40, 230), P(-150, 236)], fill=dim((196, 200, 208)), outline=INK, width=lw)
    d.line([P(160, 30), P(-60, 222)], fill=dim((150, 156, 166)), width=max(2, lw // 2))
    for k, (ix, iy) in enumerate(((182, 14), (168, 40))):
        d.ellipse([*P(ix - 26, iy - 13), *P(ix + 26, iy + 13)], fill=(30, 32, 38), outline=INK, width=max(2, lw // 2))
    d.polygon([P(20, 30), P(-40, 30), P(-60, 52), P(14, 50)], fill=(60, 60, 66), outline=INK)    # jet pipes
    # tailplane near side
    d.polygon([P(-440, -20), P(-480, -16), P(-590, 40), P(-548, 40)], fill=dim((200, 204, 212)), outline=INK, width=lw)


def plane_sprite(s, gear=False, night=False, glow_adf=False):
    def mk():
        L = Image.new("RGBA", (int(CW * s), int(CH * s)), (0, 0, 0, 0))
        _plane_draw(L, s, gear, night, glow_adf)
        return ST.texture(L, 0.06, 3)
    return ST.cached(("comet", s, gear, night, glow_adf), mk)


SPLIT = 205      # plane units: the break line, just ahead of the wing (through the roof windows' area)


def _halves(s, night):
    def mk():
        spr = plane_sprite(s, False, night)
        sx = int(CW * s / 2 + SPLIT * s)
        mask = Image.new("L", spr.size, 0); md = ImageDraw.Draw(mask)
        # a jagged tear line
        r = random.Random(5); pts = []
        for k in range(12):
            y = spr.size[1] * k / 11
            pts.append((sx + r.uniform(-14, 14) * s, y))
        md.polygon([(sx + 400, 0)] + [(spr.size[0], 0), (spr.size[0], spr.size[1])] + [(sx + 400, spr.size[1])], fill=255)
        md.polygon(pts + [(spr.size[0], spr.size[1]), (spr.size[0], 0)], fill=255)
        front = Image.new("RGBA", spr.size, (0, 0, 0, 0)); front.paste(spr, (0, 0), mask)
        inv = mask.point(lambda v: 255 - v)
        rear = Image.new("RGBA", spr.size, (0, 0, 0, 0)); rear.paste(spr, (0, 0), inv)
        # the torn edges show the dark inside of the tube
        for im, sign in ((front, 1), (rear, -1)):
            dd = ImageDraw.Draw(im)
            ed = [(x + sign * 4 * s, y) for x, y in pts if CH * s / 2 - 46 * s < y < CH * s / 2 + 46 * s]
            if len(ed) > 1: dd.line(ed, fill=(30, 26, 26), width=max(3, int(10 * s)))
        return front, rear
    return ST.cached(("comet_halves", s, night), mk)


def put(img, spr, x, y, ang=0.0, pivot=None):
    """Paste a plane-canvas sprite with its plane origin at (x, y), rotated by ang degrees about pivot (plane units)."""
    if abs(ang) > 0.05:
        c = None
        if pivot is not None:
            s = spr.size[0] / CW
            c = (spr.size[0] / 2 + pivot[0] * s, spr.size[1] / 2 + pivot[1] * s)
        spr = spr.rotate(ang, resample=Image.BICUBIC, center=c)
    img.alpha_composite(spr, (int(x - spr.size[0] / 2), int(y - spr.size[1] / 2)))


def plane(img, x, y, s, ang=0.0, gear=False, night=False, glow_adf=False):
    put(img, plane_sprite(s, gear, night, glow_adf), x, y, ang)


def roof_strip(img, x, y, s, ang, col=TOP):
    """A torn piece of the roof skin with one window cut-out, tumbling."""
    pts = [(-70, -16), (60, -22), (78, 6), (10, 18), (-60, 14)]
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    P = [(x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s) for px, py in pts]
    d = ImageDraw.Draw(img)
    d.polygon(P, fill=col, outline=INK, width=max(3, int(5 * s)))
    wx, wy = x + (-5 * ca) * s, y + (-5 * sa) * s
    d.ellipse([wx - 14 * s, wy - 8 * s, wx + 14 * s, wy + 8 * s], fill=(40, 40, 46), outline=INK, width=max(2, int(3 * s)))


def breakup(img, t, t_hit, x, y, s, night=False, ang0=0.0):
    """The whole plane until t_hit, then the forward fuselage tears off ahead of the wing and the pieces fall apart."""
    if t < t_hit:
        plane(img, x, y, s, ang0, night=night)
        return
    a = t - t_hit
    front, rear = _halves(s, night)
    # rear: the wing keeps it flying a moment, it pitches up and starts to fall
    put(img, rear, x - 60 * a * s, y + 80 * a * a * s, ang0 + 14 * ease(clamp(a / 1.2)))
    # front: snaps nose-down and drops away
    put(img, front, x + 90 * a * s, y + 40 * s + 260 * a * a * s, ang0 - 55 * ease(clamp(a / 0.9)), pivot=(SPLIT, 0))
    # the roof strip blown off upward and back
    roof_strip(img, x + (SPLIT + 40) * s - 260 * a * s, y - 50 * s - 300 * a * s + 260 * a * a * s, s * 1.3, a * 420)
    FX.debris(img, x + SPLIT * s, y, a, n=18, s=0.8 * s / 0.8, ground=H + 400, kind="steel", seed=8, power=1.1)
    FX.dust_burst(img, x + SPLIT * s, y - 10 * s, a, s=0.3 * s / 0.8, col="white", seed=4, life=1.4)


# ------------------------------------------------------------------ high-altitude sky set: clouds far below
def _deck(img, d, w, y0, col, seed, big):
    r = random.Random(seed)
    d.rectangle([0, y0 + 60, w, H], fill=col)
    x = -100
    while x < w + 100:
        rr = r.uniform(0.6, 1.0) * big
        d.ellipse([x - rr, y0 - rr * 0.55 + r.uniform(-20, 20), x + rr, y0 + rr * 0.9], fill=col, outline=mix(col, (90, 100, 120), 0.35), width=4)
        x += rr * 1.2
    for k in range(6):
        yy = y0 + 120 + k * 90
        d.line([(0, yy), (w, yy)], fill=mix(col, (120, 130, 150), 0.18), width=3)


def high_sky(mood="day", seed=1):
    deck_c = {"day": (236, 240, 246), "dusk": (232, 196, 180), "night": (52, 60, 88), "storm": (150, 156, 166)}[mood]
    far = ST.layer(("cdeck_far", mood, seed), lambda im, d, w: _deck(im, d, w, 1180, mix(deck_c, (150, 170, 200), 0.25), seed, 90), tex=0.06)
    near = ST.layer(("cdeck_near", mood, seed), lambda im, d, w: _deck(im, d, w, 1380, deck_c, seed + 1, 160), tex=0.08)

    def wisps(t):
        lay = Image.new("RGBA", (W + 2 * 220, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed + 9)
        for k in range(7):
            yy = r.uniform(250, 1050); ln = r.uniform(260, 520)
            x = (r.uniform(0, W + 900) - t * r.uniform(700, 1100)) % (W + 900) - 400
            d.rounded_rectangle([x, yy, x + ln, yy + r.uniform(10, 22)], radius=10, fill=(255, 255, 255, 70 if mood != "night" else 30))
        return lay
    layers = [(ST.sky(mood, seed, 0.62), 0.0), (lambda t: ST.clouds(t, mood, seed, y0=200, y1=900, n=6, speed=30), 0.1),
              (far, 0.35), (near, 0.8), (wisps, 0.0)]
    return ST.Set(layers, mood)


# ------------------------------------------------------------------ 0 hook: she tears apart at altitude
T_HOOK = 1.05
def s_hook(t, D):
    img = high_sky("day", 2).render(t, D, move="push")
    x = 560 + 40 * t
    y = 840 + 10 * math.sin(t * 1.4)
    breakup(img, t, T_HOOK, x, y, 0.88, ang0=4)
    ST.god_rays(img, (900, 200), (540, 900), (255, 250, 230), n=4, a=20, t=t)
    img = FX.impact_frame(img, t - T_HOOK, x + SPLIT * 0.88, y)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 1 fixes: engineers go over everything, the roof window unnoticed
def s_fixes(t, D):
    s = ST.interior_set("hangar", "day", seed=3, floor_y=1220, window=True)
    img = s.render(t, D, move="pan_left", amount=0.6)
    ST.contact_shadow(img, 540, 1225, 900, a=110)
    plane(img, 520, 900, 0.95, gear=True)
    # the window on the roof: a faint red pulse nobody looks at
    a = 0.35 + 0.25 * math.sin(t * 5)
    SV.glow(img, 520 + 275 * 0.95, 900 - 48 * 0.95, 70, (255, 60, 40), a)
    SV.emit_circle(520 + 275 * 0.95, 900 - 48 * 0.95, 30)
    # a work stand at the engine, one engineer on it pointing, another walking along the hull with a clipboard
    d = ImageDraw.Draw(img)
    d.rectangle([600, 1010, 760, 1030], fill=(220, 170, 40), outline=INK, width=5)
    for xx in (612, 748):
        d.rectangle([xx - 6, 1030, xx + 6, 1222], fill=(200, 150, 30), outline=INK, width=3)
    ST.person(img, 690, 1012, 300, ST.look("worker", seed=3), pose=ST.act(t, [(0, "point"), (1.4, "reach")]), facing=-1, t=t,
              light=(900, 300), expression="focused")
    x, travel = ST.walk_x(t, 0, 140, 0.9 * 420, 420)
    ST.person(img, x, 1240, 420, ST.look("official", seed=6), pose="walk", facing=1, t=t, travel=travel, light=(900, 300))
    ST.dust(img, t, n=40, col=(255, 240, 210), seed=4, region=(0, 300, W, 1200))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 2 stakes: thirty-five people board
def s_stakes(t, D):
    s = ST.outdoor_set("concrete", "day", seed=5, horizon=1000, mountains=False, trees=0)
    img = s.render(t, D, move="pan_right", amount=0.5)
    ST.contact_shadow(img, 560, 1125, 900, a=120)
    plane(img, 560, 870, 0.82, gear=True)
    # boarding stairs to the forward door
    d = ImageDraw.Draw(img)
    d.polygon([(800, 860), (840, 860), (930, 1120), (860, 1120)], fill=(230, 230, 226), outline=INK, width=5)
    for k in range(8):
        yy = 880 + k * 30
        d.line([(806 + k * 10, yy), (842 + k * 11, yy)], fill=INK, width=3)
    # a line of passengers walking to the stairs
    ST.crowd(img, 560, 860, 1125, 8, 150, seed=21, t=t, col=(30, 30, 40), rim=(255, 230, 190), rows=1)
    x, travel = ST.walk_x(t, 0, 260, 0.9 * 400, 400)
    ST.person(img, x, 1245, 400, ST.look("civilian", seed=11), pose="walk", facing=1, t=t, travel=travel, light=(800, 250))
    x2, tr2 = ST.walk_x(t, 0, 90, 0.9 * 380, 380)
    ST.person(img, x2, 1250, 380, ST.look("civilian", seed=14), pose="walk", facing=1, t=t, travel=tr2, light=(800, 250))
    SV.keep_box([310, 390, 770, 660], 20)
    SV.counter(img, 540, 520, SV.count_to(t, 0.15, 1.0, 35), label="PEOPLE ABOARD", size=130)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 3 climb: 27,000 feet
def s_climb(t, D):
    img = high_sky("day", 4).render(t, D, move="rise", amount=0.8)
    plane(img, 540 + 30 * t, 1000 - 40 * t, 0.8, ang=8)
    SV.flow(img, t, (980, 960), (120, 1060), kind="air", strength=0.5, spread=160, n=40, seed=3)
    SV.keep_box([300, 390, 780, 660], 20)
    SV.counter(img, 540, 520, SV.count_to(t, 0.0, 1.1, 27000), label="FEET", size=120)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 4 impact: it tore apart in mid-air
T_IMP = 0.45
def s_impact(t, D):
    img = high_sky("day", 6).render(t, D, move="pan_left", amount=0.5)
    x, y = 520, 860
    breakup(img, t, T_IMP, x, y, 1.0, ang0=2)
    img = FX.impact_frame(img, t - T_IMP, x + SPLIT, y)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 5 return: ten weeks later, the Comets fly again
def s_return(t, D):
    s = ST.outdoor_set("grass", "day", seed=7, horizon=1060, mountains=True, trees=0)
    img = s.render(t, D, move="pan_right", amount=0.8)
    d = ImageDraw.Draw(img)
    d.polygon([(-60, 1150), (W + 60, 1110), (W + 60, 1230), (-60, 1270)], fill=(90, 92, 96), outline=INK, width=4)
    for k in range(8):
        xx = ((k * 200 - t * 600) % 1400) - 160
        d.line([(xx, 1192 - xx * 0.036), (xx + 90, 1189 - (xx + 90) * 0.036)], fill=(240, 240, 240), width=6)
    lift = ease(clamp((t - 0.6) / 1.6))
    plane(img, 520, 1000 - 260 * lift, 0.8, ang=10 * lift, gear=True)
    SV.flow(img, t, (300, 1050 - 260 * lift), (-100, 1080 - 200 * lift), kind="air", strength=0.6, spread=60, n=30, seed=5)
    SV.keep_box([330, 390, 750, 660], 20)
    SV.counter(img, 540, 520, SV.count_to(t, 0.0, 0.6, 10), label="WEEKS LATER", size=130)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 6 second: sixteen days later, another breaks up at night
T_SEC = 2.0
def s_second(t, D):
    s = ST.sea_set("night", seed=9, horizon=1240)
    img = s.render(t, D, move="push")
    x, y = 560, 760
    breakup(img, t, T_SEC, x, y, 0.78, night=True, ang0=3)
    img = FX.impact_frame(img, t - T_SEC, x + SPLIT * 0.78, y)
    if t > 3.2:
        SV.keep_box([330, 390, 750, 660], 20)
        SV.counter(img, 540, 520, SV.count_to(t, 3.3, 0.8, 21), label="MORE LIVES LOST", size=130)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7 twist: the wreckage rebuilt; the tiny window in the roof
def _wreck(L):
    """Recovered roof pieces laid out on a frame on the hangar floor, the window cut-outs in them."""
    d = ImageDraw.Draw(L)
    for xx in (150, 930):
        d.rectangle([xx - 14, 1020, xx + 14, 1230], fill=(120, 84, 50), outline=INK, width=4)
    d.rectangle([110, 1000, 970, 1030], fill=(140, 100, 60), outline=INK, width=5)
    d.polygon([(120, 990), (420, 960), (470, 1000), (720, 950), (960, 985), (940, 1010), (140, 1015)], fill=(214, 210, 198), outline=INK, width=6)
    d.polygon([(150, 760), (500, 730), (560, 820), (900, 760), (940, 960), (720, 950), (470, 1000), (420, 960), (130, 985)],
              fill=(226, 222, 210), outline=INK, width=7)
    r = random.Random(4)
    for k in range(70):
        x = r.uniform(170, 900); y = r.uniform(780, 950)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(150, 146, 140))
    for wx, wy in ((360, 860), (700, 850)):
        d.rounded_rectangle([wx - 90, wy - 50, wx + 90, wy + 50], radius=24, fill=(40, 40, 46), outline=INK, width=6)
        d.rounded_rectangle([wx - 72, wy - 34, wx + 72, wy + 34], radius=18, fill=(70, 74, 82))
    d.line([(452, 810), (520, 760), (560, 820)], fill=(60, 56, 52), width=5)      # the tear


def s_twist(t, D):
    s = ST.interior_set("hangar", "night", seed=11, floor_y=1230, window=False)
    img = s.render(t, D, move="push")
    ST.stamp(img, "cm_wreck", _wreck)
    ST.god_rays(img, (540, 120), (540, 900), (255, 236, 200), n=5, a=26, t=t)
    SV.glow(img, 360, 860, 160, (255, 80, 60), 0.4 + 0.3 * clamp((t - 0.3) / 0.4))
    SV.emit_circle(360, 860, 70)
    ST.person(img, 900, 1250, 430, ST.look("official", seed=9), silhouette=True, pose=ST.act(t, [(0, "stand"), (0.4, "point")]),
              facing=-1, t=t, rim=(255, 230, 200))
    if t > 0.5:
        SV.callout(img, 360, 860, 330, 560, "ADF AERIAL WINDOW", clamp((t - 0.5) / 0.4), col=(255, 120, 100))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 8 pressure: every flight the cabin swells (X-ray)
PX, PY, PS = 640, 900, 3.0          # a close-up of the forward fuselage


def _cabin(L, cyc):
    """The cut-away cabin inside the close-up tube: seat rows, and the roof and belly bowing out under pressure."""
    d = ImageDraw.Draw(L)
    top, bot = PY - 42 * PS, PY + 42 * PS
    bow = 26 * cyc
    xs = list(range(-40, W + 60, 40))
    roof = [(x, top - bow * math.sin(math.pi * clamp((x + 40) / (W + 80)))) for x in xs]
    belly = [(x, bot + bow * math.sin(math.pi * clamp((x + 40) / (W + 80)))) for x in xs]
    d.polygon(roof + belly[::-1], fill=(30, 46, 76))
    col = mix((170, 210, 240), (255, 90, 70), cyc)
    d.line(roof, fill=col, width=10); d.line(belly, fill=col, width=10)
    d.line([(-40, PY + 22 * PS), (W + 60, PY + 22 * PS)], fill=(150, 190, 230), width=6)     # cabin floor
    for k in range(9):
        x = 40 + k * 120
        d.rounded_rectangle([x, PY + 22 * PS - 120, x + 60, PY + 22 * PS - 6], radius=14, outline=(150, 190, 230), width=5)
    for ax in (250, 300):                                                                      # the ADF windows
        x = PX + ax * PS
        d.rounded_rectangle([x - 16 * PS, top - bow - 14, x + 16 * PS, top - bow + 14], radius=8, fill=(255, 90, 70), outline=INK, width=4)


def s_pressure(t, D):
    cyc = 0.5 - 0.5 * math.cos(t * 2 * math.pi / 1.4)            # up and down, again and again
    outside = high_sky("day", 12).render(t, D, move="pan_right", amount=0.4)
    plane(outside, PX, PY, PS)
    inside = Image.new("RGBA", (W, H), (14, 26, 50, 255))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _cabin(lay, cyc); inside.alpha_composite(lay)
    inside = SV.blueprint(inside, keep=0.5)
    for k, x in enumerate((180, 420, 660, 900)):
        SV.flow(inside, t, (x, PY - 20), (x, PY - 42 * PS - 40), kind="air", strength=0.2 + 0.7 * cyc, spread=60, n=14, seed=k)
        SV.flow(inside, t, (x, PY + 20), (x, PY + 42 * PS + 40), kind="air", strength=0.2 + 0.7 * cyc, spread=60, n=10, seed=k + 9)
    img = SV.xray(outside, inside, clamp((t - 0.05) / 0.5))
    SV.keep_box([300, 390, 780, 660], 20)
    SV.gauge(img, 540, 530, 120, 0.15 + 0.7 * cyc, "CABIN PRESSURE", readout=None, t=t, ticks=("LOW", "", "", "", "", "HIGH"))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 9 crack: from the rivet holes at its corner (freeze)
def _skin(L):
    d = ImageDraw.Draw(L)
    d.polygon([(-40, 520), (W + 40, 440), (W + 40, 1260), (-40, 1300)], fill=(226, 224, 216), outline=INK, width=8)
    for k in range(5):
        y0 = 560 + k * 150
        d.line([(-40, y0 + 20 - k * 4), (W + 40, y0 - 60 - k * 4)], fill=(196, 194, 186), width=4)
    # the window frame and its pane
    d.rounded_rectangle([300, 680, 780, 1000], radius=50, fill=(150, 150, 154), outline=INK, width=8)
    d.rounded_rectangle([350, 720, 730, 960], radius=36, fill=(40, 56, 80), outline=INK, width=6)
    d.line([(380, 740), (520, 940)], fill=(90, 110, 140), width=8)
    # rows of rivets around the frame
    for x in range(310, 790, 34):
        for y in (650, 1030):
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(170, 168, 160), outline=INK, width=2)
    for y in range(690, 1010, 34):
        for x in (270, 810):
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(170, 168, 160), outline=INK, width=2)


def s_crack(t, D):
    s = high_sky("day", 14)
    img = s.render(t, D, move="push")
    ST.stamp(img, "cm_skin", _skin)
    # the crack grows from the corner rivet hole, outward, step by step
    d = ImageDraw.Draw(img)
    r = random.Random(7)
    pts = [(780, 1030)]
    for k in range(9):
        x, y = pts[-1]
        pts.append((x + r.uniform(26, 44), y + r.uniform(4, 30) * (1 if k % 2 else -0.4)))
    pts2 = [(780, 1030)]
    for k in range(6):
        x, y = pts2[-1]
        pts2.append((x + r.uniform(-10, 14), y + r.uniform(24, 36)))
    g = clamp((t - 0.1) / 0.8)
    for P_ in (pts, pts2):
        n = max(1, int(len(P_) * g))
        if n > 1:
            d.line(P_[:n + 1], fill=INK, width=10)
            d.line(P_[:n + 1], fill=(255, 90, 70), width=4)
    d.ellipse([768, 1018, 792, 1042], fill=(20, 18, 20), outline=(255, 90, 70), width=4)
    img = SV.freeze(img, clamp((t - 0.9) / 0.3) * 0.7)
    SV.callout(img, 790, 1030, 760, 1150, "PUNCHED RIVET HOLE", clamp((t - 1.0) / 0.4))
    SV.callout(img, 900, 1010, 820, 560, "FATIGUE CRACK", clamp((t - 1.4) / 0.4))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 10 tank: the test fuselage splits (Farnborough)
T_SPLIT = 2.9
def _tank(L):
    d = ImageDraw.Draw(L)
    d.rectangle([40, 640, 1040, 1230], fill=(60, 110, 150), outline=INK, width=8)
    for k in range(7):
        x = 40 + k * 167
        d.line([(x, 640), (x, 1230)], fill=(40, 70, 100), width=6)
    d.rectangle([20, 620, 1060, 650], fill=(110, 116, 124), outline=INK, width=5)


def s_tank(t, D):
    s = ST.interior_set("hangar", "day", seed=13, floor_y=1230, window=True)
    img = s.render(t, D, move="pan_right", amount=0.5)
    ST.stamp(img, "cm_tank", _tank)
    plane(img, 560, 900, 0.78, ang=0)
    # water over the plane inside the tank
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rectangle([48, 700 + 6 * math.sin(t * 3), 1032, 1222], fill=(60, 120, 170, 120))
    for k in range(4):
        yy = 720 + k * 120
        ld.line([(48 + x, yy + 6 * math.sin(x / 50 + t * 2 + k)) for x in range(0, 990, 30)], fill=(200, 230, 250, 90), width=4)
    img.alpha_composite(lay)
    ws = max(0.0, t - T_SPLIT)
    if ws > 0:
        FX.splash(img, 560 + 240 * 0.78, 700, ws, s=1.1, seed=3)
        FX.splash(img, 560 + 200 * 0.78, 720, ws - 0.1, s=0.7, seed=4)
        d = ImageDraw.Draw(img)
        d.line([(735, 862), (760, 840), (742, 820), (772, 800)], fill=INK, width=8)
    img = FX.impact_frame(img, t - T_SPLIT, 740, 860)
    SV.keep_box([300, 390, 780, 660], 20)
    SV.counter(img, 540, 520, SV.count_to(t, 0.2, 2.2, 3000), label="FLIGHTS (ABOUT)", size=120)
    return ST.grade(img, "cold")
