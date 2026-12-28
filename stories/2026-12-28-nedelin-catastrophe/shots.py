"""The Nedelin catastrophe (Baikonur, 24 Oct 1960): scene functions. An R-16 missile stands fuelled and leaking on
pad 41, about 30 minutes from launch; dozens work on it, their commander sits metres away; a switch left in the wrong
position is reset and fires the second-stage engine on top of the full first stage; 74 people die on the pad; Moscow
calls it a plane crash and it stays secret until 1989."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
from severity import W, H, INK, ease, clamp, lerp, mix

OLIVE, OLIVE_D, OLIVE_L = (118, 128, 96), (84, 92, 68), (156, 166, 128)
STEEL, RUST = (150, 150, 156), (176, 88, 50)
RED = (226, 60, 50)

# ------------------------------------------------------------------ the R-16 (rocket units: base at y 0, up = negative)
RW, RH = 220, 1180          # canvas in rocket units (half width 110, height 1180)
S1_TOP, S2_BASE, S2_TOP, NOSE = -620, -660, -1000, -1100


def _rocket_draw(L, s, burn=0.0):
    d = ImageDraw.Draw(L)
    ox, oy = RW * s / 2, RH * s - 20 * s
    P = lambda x, y: (ox + x * s, oy + y * s)
    lw = max(3, int(5 * s))
    # first stage: four engine skirts, fins, the long tank with a shaded side
    for fx_ in (-1, 1):
        d.polygon([P(fx_ * 40, -40), P(fx_ * 96, 0), P(fx_ * 96, 20), P(fx_ * 40, 10)], fill=OLIVE_D, outline=INK, width=lw)
    d.polygon([P(-52, 0), P(52, 0), P(48, -60), P(-48, -60)], fill=(70, 72, 70), outline=INK, width=lw)
    for nx in (-30, -10, 10, 30):
        d.polygon([P(nx - 9, 0), P(nx + 9, 0), P(nx + 6, 16), P(nx - 6, 16)], fill=(50, 50, 52), outline=INK, width=max(2, lw // 2))
    d.rectangle([*P(-48, S1_TOP), *P(48, -60)], fill=OLIVE, outline=INK, width=lw)
    d.rectangle([*P(18, S1_TOP), *P(48, -60)], fill=OLIVE_D)
    d.rectangle([*P(-40, S1_TOP), *P(-28, -60)], fill=OLIVE_L)
    d.rectangle([*P(-48, S1_TOP), *P(48, -60)], outline=INK, width=lw)
    for yy in (-200, -360, -500):            # tank seams
        d.line([P(-48, yy), P(48, yy)], fill=INK, width=max(2, lw // 2))
    d.rectangle([*P(-48, -470), *P(48, -440)], fill=(200, 196, 180), outline=INK, width=max(2, lw // 2))
    d.text(P(0, -420), "R-16", fill=(230, 226, 210), font=SV.F(SV.BLACK, max(8, 26 * s)), anchor="mm")
    # interstage truss: the open lattice between the stages (the second stage fires through it)
    d.rectangle([*P(-46, S2_BASE), *P(46, S1_TOP)], fill=(40, 40, 42))
    for k in range(5):
        x0 = -46 + k * 23
        d.line([P(x0, S1_TOP), P(x0 + 23, S2_BASE)], fill=STEEL, width=max(2, lw // 2))
        d.line([P(x0 + 23, S1_TOP), P(x0, S2_BASE)], fill=STEEL, width=max(2, lw // 2))
    d.rectangle([*P(-46, S2_BASE), *P(46, S1_TOP)], outline=INK, width=lw)
    # second stage engine bells visible inside the truss
    for nx in (-18, 18):
        d.polygon([P(nx - 8, S2_BASE), P(nx + 8, S2_BASE), P(nx + 13, S2_BASE + 26), P(nx - 13, S2_BASE + 26)],
                  fill=(255, 170, 60) if burn > 0 else (60, 60, 62), outline=INK, width=max(2, lw // 2))
    # second stage and nose
    d.rectangle([*P(-44, S2_TOP), *P(44, S2_BASE)], fill=OLIVE, outline=INK, width=lw)
    d.rectangle([*P(16, S2_TOP), *P(44, S2_BASE)], fill=OLIVE_D)
    d.rectangle([*P(-36, S2_TOP), *P(-25, S2_BASE)], fill=OLIVE_L)
    d.rectangle([*P(-44, S2_TOP), *P(44, S2_BASE)], outline=INK, width=lw)
    d.line([P(-44, -830), P(44, -830)], fill=INK, width=max(2, lw // 2))
    d.polygon([P(-44, S2_TOP), P(44, S2_TOP), P(10, NOSE), P(-10, NOSE)], fill=(196, 198, 190), outline=INK, width=lw)
    d.polygon([P(10, S2_TOP), P(44, S2_TOP), P(10, NOSE)], fill=(160, 162, 156))
    d.polygon([P(-44, S2_TOP), P(44, S2_TOP), P(10, NOSE), P(-10, NOSE)], outline=INK, width=lw)


def rocket_sprite(s, burn=0.0):
    def mk():
        L = Image.new("RGBA", (int(RW * s), int(RH * s)), (0, 0, 0, 0))
        _rocket_draw(L, s, burn)
        return ST.texture(L, 0.07, 5)
    return ST.cached(("r16", round(s, 3), burn > 0), mk)


def rocket(img, x, base_y, s, burn=0.0):
    spr = rocket_sprite(s, burn)
    img.alpha_composite(spr, (int(x - spr.size[0] / 2), int(base_y - spr.size[1] + 20 * s)))


def rocket_pt(x, base_y, s, ry):
    return x, base_y + ry * s


# ------------------------------------------------------------------ the pad: concrete apron, flame pit edge, service tower
def _tower(L, x, base_y, s, d=None):
    d = d or ImageDraw.Draw(L)
    lw = max(3, int(5 * s))
    top = base_y - 1050 * s
    for xx in (x - 70 * s, x + 70 * s):
        d.line([(xx, base_y), (xx, top)], fill=RUST, width=max(5, int(10 * s)))
    k = 0
    y = base_y
    while y > top + 10:
        y2 = y - 90 * s
        d.line([(x - 70 * s, y), (x + 70 * s, y2)], fill=mix(RUST, INK, 0.25), width=max(2, int(5 * s)))
        d.line([(x + 70 * s, y), (x - 70 * s, y2)], fill=mix(RUST, INK, 0.25), width=max(2, int(5 * s)))
        d.line([(x - 70 * s, y2), (x + 70 * s, y2)], fill=INK, width=lw)
        y = y2; k += 1
    d.rectangle([x - 74 * s, top - 10 * s, x + 74 * s, top + 10 * s], fill=RUST, outline=INK, width=lw)


def pad_set(mood="dusk", seed=3, horizon=1010):
    base = ST.outdoor_set("steppe", mood, seed=seed, horizon=horizon, mountains=False, trees=0, fg=False)

    def apron(im, d, w):
        d.polygon([(0, horizon + 60), (w, horizon + 40), (w, H), (0, H)], fill=(132, 128, 122))
        for k in range(9):
            yy = horizon + 80 + k * k * 9
            d.line([(0, yy), (w, yy - 10)], fill=(112, 108, 104), width=3)
        d.line([(0, horizon + 60), (w, horizon + 40)], fill=INK, width=5)
    lay = ST.layer(("nd_apron", mood, horizon), apron, tex=0.12)
    return ST.Set(base.layers + [(lay, 0.6)], mood)


def pad_scene(img, x, base_y, s, tower_dx=170, burn=0.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _tower(lay, x + tower_dx * s, base_y, s)
    # service arms from the tower to the rocket
    d = ImageDraw.Draw(lay)
    for ay in (-300, -640, -900):
        sg = 1 if tower_dx > 0 else -1
        xa, xb = sorted((x + sg * 40 * s, x + (tower_dx - sg * 70) * s))
        d.rectangle([xa, base_y + ay * s - 8 * s, xb, base_y + ay * s + 8 * s],
                    fill=RUST, outline=INK, width=max(2, int(4 * s)))
    img.alpha_composite(lay)
    ST.contact_shadow(img, x, base_y + 6, 300 * s, a=130)
    rocket(img, x, base_y, s, burn)


def second_stage_fire(img, x, base_y, s, a):
    """The second stage lights inside the truss: flame bursts out sideways through the lattice and down onto stage 1."""
    if a < 0: return
    cy = base_y + (S2_BASE + 30) * s
    k = clamp(a / 0.35)
    SV.glow(img, x, cy, 260 * s * (0.5 + k), (255, 170, 60), 0.9)
    SV.emit_circle(x, cy, 120 * s)
    d = ImageDraw.Draw(img)
    for side in (-1, 1):
        ln = 260 * s * k * (1 + 0.15 * math.sin(a * 40 + side))
        d.polygon([(x + side * 40 * s, cy - 24 * s), (x + side * (40 * s + ln), cy - 70 * s), (x + side * (40 * s + ln * 1.1), cy + 50 * s),
                   (x + side * 40 * s, cy + 26 * s)], fill=(255, 140, 40), outline=INK)
        d.polygon([(x + side * 44 * s, cy - 10 * s), (x + side * (44 * s + ln * 0.7), cy - 30 * s), (x + side * (44 * s + ln * 0.75), cy + 20 * s),
                   (x + side * 44 * s, cy + 14 * s)], fill=(255, 236, 140))
    FX.sparks(img, x, cy, a, n=30, s=s * 1.2, seed=4)


# ------------------------------------------------------------------ 0 hook: the second stage fires over the crew
T_HOOK = 1.2
def s_hook(t, D):
    img = pad_set("dusk", 3).render(t, D, move="push")
    x, by, s = 520, 1230, 0.95
    pad_scene(img, x, by, s, burn=1.0 if t > T_HOOK else 0.0)
    ST.crowd(img, 60, 1020, 1250, 11, 260, seed=7, t=t, col=(26, 24, 30), rim=(255, 170, 90), rows=2,
             react=T_HOOK + 0.1, hit=(T_HOOK + 0.5, x), lost=(0, W) if t > T_HOOK + 0.95 else None, ghost=None)
    a = t - T_HOOK
    second_stage_fire(img, x, by, s, a)
    if a > 0.45:
        FX.explosion(img, x, by + S1_TOP * s * 0.6, a - 0.45, s=1.5, ground=by, seed=3)
    if a > 0.75:
        FX.dust_burst(img, x, by, a - 0.75, s=1.4, col="dust", seed=6, width=1.6)
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 1 toll: seventy-four people died on the pad (counter)
def s_toll(t, D):
    img = pad_set("dusk", 5, horizon=980).render(t, D, move="pan_right", amount=0.6)
    x, by, s = 560, 1240, 0.78
    pad_scene(img, x, by, s)
    ST.crowd(img, 40, 1040, 1250, 13, 230, seed=11, t=t, col=(28, 26, 32), rim=(255, 180, 110), rows=2)
    ST.god_rays(img, (1000, 300), (500, 900), (255, 200, 150), n=4, a=20, t=t)
    SV.keep_box([290, 400, 790, 670], 20)
    SV.counter(img, 540, 530, SV.count_to(t, 0.85, 1.2, 74), label="DIED ON THE PAD", size=140, col=(255, 90, 70))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 2 leak: fuelled, leaking, thirty minutes from launch
def _base_close(L):
    """Close-up of the first stage's lower tank with a dripping fuel line and valve."""
    d = ImageDraw.Draw(L)
    d.rectangle([250, -40, 830, 1260], fill=OLIVE, outline=INK, width=8)
    d.rectangle([640, -40, 830, 1260], fill=OLIVE_D)
    d.rectangle([300, -40, 350, 1260], fill=OLIVE_L)
    d.rectangle([250, -40, 830, 1260], outline=INK, width=8)
    for yy in (260, 760):
        d.line([(250, yy), (830, yy)], fill=INK, width=5)
        for xx in range(270, 820, 36):
            d.ellipse([xx - 5, yy - 14, xx + 5, yy - 4], fill=(90, 96, 74))
    # the fuel line, a flange and a valve, outside the tank
    d.rectangle([830, 560, 1090, 600], fill=STEEL, outline=INK, width=5)
    d.rectangle([850, 530, 880, 630], fill=(110, 110, 116), outline=INK, width=5)
    d.ellipse([920, 520, 1010, 640], fill=(196, 60, 46), outline=INK, width=6)
    d.line([(965, 520), (965, 470)], fill=INK, width=10)
    d.rectangle([925, 455, 1005, 480], fill=(196, 60, 46), outline=INK, width=5)
    d.rectangle([180, 1240, 900, 1300], fill=(70, 72, 70), outline=INK, width=6)


def s_leak(t, D):
    img = pad_set("dusk", 7, horizon=1100).render(t, D, move="pan_left", amount=0.5)
    ST.stamp(img, "nd_base", _base_close)
    d = ImageDraw.Draw(img)
    for k in range(5):                        # drips falling from the flange
        ph = (t * 1.6 + k * 0.2) % 1.0
        y = 630 + ph * 600
        d.ellipse([862 - 7, y - 11, 862 + 7, y + 11], fill=(226, 196, 120), outline=INK, width=2)
    pr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(pr)
    pd.ellipse([780, 1240, 960, 1290], fill=(220, 190, 120, 150))
    img.alpha_composite(pr)
    SV.flow(img, t, (870, 620), (900, 1000), kind="steam", strength=0.4, spread=40, n=12, seed=3)
    SV.keep_box([140, 380, 940, 690], 20)
    sec = max(0, int(t))
    ST.digital_panel(img, 540, 535, "COUNTDOWN", "30:00" if sec == 0 else f"29:{60 - sec:02d}", "", state="warn", w=640, t=t)
    SV.callout(img, 870, 610, 620, 1120, "FUEL LEAK", clamp((t - 0.6) / 0.4), col=(255, 200, 90))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 3 crew: dozens stay on the pad to fix it
def s_crew(t, D):
    img = pad_set("dusk", 9, horizon=1000).render(t, D, move="pan_right", amount=0.7)
    x, by, s = 420, 1180, 0.85
    pad_scene(img, x, by, s, tower_dx=200)
    # technicians on the service arms
    for ay, px, pose in ((-300, x + 70, "reach"), (-640, x + 64, "point")):
        ST.person(img, px, by + ay * s - 8, 130, ST.look("worker", seed=int(-ay)), pose=pose, facing=-1, t=t, light=(1000, 300))
    ST.crowd(img, 120, 760, 1190, 9, 200, seed=21, t=t, col=(30, 28, 34), rim=(255, 190, 120), rows=2)
    x1, tr1 = ST.walk_x(t, 0, 1150, -0.9 * 380, 380)
    ST.person(img, x1, 1300, 380, ST.look("worker", seed=31), pose="walk", facing=-1, t=t, travel=tr1, light=(1000, 300),
              expression="focused")
    ST.dust(img, t, n=40, col=(255, 220, 180), seed=4, region=(0, 400, W, 1250))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 4 commander: he sat metres away, watching
def _chair(L):
    d = ImageDraw.Draw(L)
    d.rectangle([660, 1080, 820, 1100], fill=(120, 84, 50), outline=INK, width=5)
    d.rectangle([800, 900, 820, 1100], fill=(120, 84, 50), outline=INK, width=5)
    for xx in (668, 800):
        d.rectangle([xx, 1100, xx + 14, 1250], fill=(100, 70, 42), outline=INK, width=4)


def s_commander(t, D):
    img = pad_set("dusk", 11, horizon=1020).render(t, D, move="push")
    x, by, s = 300, 1200, 0.9
    pad_scene(img, x, by, s, tower_dx=-180)
    ST.stamp(img, "nd_chair", _chair)
    ST.person(img, 740, 1255, 470, ST.look("official", seed=4), silhouette=True, pose=ST.act(t, [(0, "arms_crossed"), (1.4, "point")]),
              facing=-1, t=t, rim=(255, 180, 110))
    ST.god_rays(img, (1050, 250), (600, 1000), (255, 200, 150), n=4, a=22, t=t)
    if t > 0.5:
        SV.callout(img, 690, 860, 640, 560, "MARSHAL NEDELIN", clamp((t - 0.5) / 0.4))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 5 impact: the second stage roars to life on top of the first
T_IMP = 2.3
def s_impact(t, D):
    img = pad_set("dusk", 13, horizon=1250).render(t, D, move="rise", amount=0.6)
    x, by, s = 540, 2050, 1.95                   # close on the interstage
    rocket(img, x, by, s, burn=1.0 if t > T_IMP else 0.0)
    a = t - T_IMP
    second_stage_fire(img, x, by, s * 0.8, a)
    if a > 0.3:
        FX.explosion(img, x, by + S1_TOP * s + 180, a - 0.3, s=1.8, ground=None, seed=5)
        FX.debris(img, x, by + S1_TOP * s + 100, a - 0.3, n=22, s=1.2, ground=H + 300, kind="steel", seed=9, power=1.2)
    img = FX.impact_frame(img, a - 0.2, x, by + (S2_BASE + 30) * s * 0.98)
    return ST.grade(img, "fire")


# ------------------------------------------------------------------ 6 fireball: it swallows the pad
def s_fireball(t, D):
    img = pad_set("dusk", 15, horizon=1000).render(t, D, move="pan_left", amount=0.5)
    x, by = 540, 1220
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _tower(lay, x + 150, by, 0.8); img.alpha_composite(lay)
    ST.crowd(img, 40, 1040, 1240, 14, 220, seed=31, t=t, col=(26, 24, 28), rim=(255, 150, 70), rows=2,
             hit=(0.15, x), lost=(0, W) if t > 0.45 else None, ghost=None)
    FX.explosion(img, x, 760, t + 0.6, s=2.4, ground=by, seed=8)
    FX.dust_burst(img, x, by, t + 0.2, s=1.9, col="dark", seed=4, width=2.0)
    for k, fx_ in enumerate((140, 360, 720, 940)):
        FX.fire(img, fx_, by + 10, t, s=0.9, seed=k + 3)
    FX.smoke_plume(img, x, 900, t, s=1.6, col="dark", seed=5, age=1.5 + t)
    return ST.grade(img, "fire")


# ------------------------------------------------------------------ 7 twist: one switch, left in the wrong position (freeze)
SW_X, SW_Y = 540, 860


def _switch_box(L):
    d = ImageDraw.Draw(L)
    d.rounded_rectangle([170, 560, 910, 1190], radius=30, fill=(76, 84, 70), outline=INK, width=10)
    d.rounded_rectangle([200, 590, 880, 1160], radius=22, fill=(96, 104, 88), outline=INK, width=4)
    d.ellipse([SW_X - 210, SW_Y - 210, SW_X + 210, SW_Y + 210], fill=(36, 36, 38), outline=INK, width=8)
    d.ellipse([SW_X - 180, SW_Y - 180, SW_X + 180, SW_Y + 180], fill=(230, 226, 210), outline=INK, width=5)
    for k in range(12):
        a = math.radians(-120 + k * 20)
        r0, r1 = 150, 178
        d.line([(SW_X + r0 * math.sin(a), SW_Y - r0 * math.cos(a)), (SW_X + r1 * math.sin(a), SW_Y - r1 * math.cos(a))], fill=INK, width=6)
    d.text((SW_X, SW_Y - 120), "0", fill=INK, font=SV.F(SV.BLACK, 44), anchor="mm")
    for cx_ in (240, 840):
        for cy_ in (630, 1120):
            d.ellipse([cx_ - 12, cy_ - 12, cx_ + 12, cy_ + 12], fill=(150, 150, 150), outline=INK, width=3)
    for k in range(6):                                  # cable bundle out the bottom
        d.line([(400 + k * 50, 1190), (380 + k * 60, 1300)], fill=[(200, 60, 50), (40, 40, 40), (220, 200, 60)][k % 3], width=14)


def _knob(img, ang):
    d = ImageDraw.Draw(img)
    a = math.radians(ang)
    tip = (SW_X + 140 * math.sin(a), SW_Y - 140 * math.cos(a))
    d.line([(SW_X, SW_Y), tip], fill=INK, width=34)
    d.line([(SW_X, SW_Y), tip], fill=(210, 60, 46), width=22)
    d.ellipse([SW_X - 60, SW_Y - 60, SW_X + 60, SW_Y + 60], fill=(60, 60, 64), outline=INK, width=6)


def s_twist(t, D):
    img = ST.interior_set("control", "night", seed=17, floor_y=1260, window=False).render(t, D, move="push")
    ST.stamp(img, "nd_switch", _switch_box)
    _knob(img, 100)                                     # left far round, not at zero
    SV.glow(img, SW_X, SW_Y, 260, (255, 80, 60), 0.25 + 0.2 * clamp((t - 0.2) / 0.4))
    img = SV.freeze(img, clamp((t - 0.8) / 0.3) * 0.7)
    SV.callout(img, SW_X + 100, SW_Y + 40, 330, 470, "SET FOR AFTER LAUNCH", clamp((t - 1.0) / 0.4), col=(255, 120, 100))
    SV.callout(img, SW_X, SW_Y - 150, 800, 420, "SHOULD BE AT 0", clamp((t - 1.5) / 0.4))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 8 reset: turning it back fired the engine (X-ray flow)
T_TURN = 0.3
def s_reset(t, D):
    x, by, s = 540, 1840, 1.55
    out = pad_set("dusk", 19, horizon=1300).render(t, D, move="pan_right", amount=0.4)
    rocket(out, x, by, s)
    inside = Image.new("RGBA", (W, H), (14, 26, 50, 255))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rocket(lay, x, by, s); inside.alpha_composite(lay)
    inside = SV.blueprint(inside, keep=0.45)
    d = ImageDraw.Draw(inside)
    # the switch at the bottom right and the wire up to the second-stage valve
    bx, byy = 860, 1300
    d.rounded_rectangle([bx - 110, byy - 90, bx + 110, byy + 90], radius=20, fill=(40, 60, 90), outline=(150, 220, 255), width=6)
    turn = ease(clamp((t - T_TURN) / 0.5))
    a = math.radians(lerp(100, 0, turn))
    d.line([(bx, byy), (bx + 70 * math.sin(a), byy - 70 * math.cos(a))], fill=(255, 90, 70), width=14)
    vy = by + (S2_BASE + 20) * s
    wire = [(bx, byy - 90), (bx, vy), (x + 30, vy)]
    d.line(wire, fill=(150, 220, 255), width=6)
    hot = t > T_TURN + 0.5
    d.ellipse([x + 10, vy - 22, x + 54, vy + 22], fill=(255, 220, 90) if hot else (80, 110, 150), outline=(150, 220, 255), width=4)
    if hot:
        SV.flow(inside, t, (bx, byy - 90), (bx, vy), kind="fire", strength=0.8, spread=10, n=20, seed=3)
        SV.flow(inside, t, (bx, vy), (x + 40, vy), kind="fire", strength=0.8, spread=10, n=16, seed=4)
        second_stage_fire(inside, x, by, s * 0.8, t - T_TURN - 0.7)
    img = SV.xray(out, inside, clamp((t - 0.0) / 0.35))
    SV.keep_box([170, 380, 910, 690], 20)
    ST.digital_panel(img, 540, 535, "STAGE 2 ENGINE", "ON" if hot else "OFF", "", state="danger" if hot else "ok", w=700, t=t)
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 9 cover: Moscow called it a plane crash
def _desk(L):
    d = ImageDraw.Draw(L)
    d.polygon([(-40, 1060), (W + 40, 1000), (W + 40, H), (-40, H)], fill=(92, 62, 40), outline=INK)
    d.line([(-40, 1060), (W + 40, 1000)], fill=INK, width=6)
    # the paper with its headline bars
    d.polygon([(180, 640), (880, 610), (910, 1210), (200, 1240)], fill=(238, 232, 214), outline=INK, width=6)
    d.rectangle([250, 690, 830, 740], fill=(60, 56, 52))
    for k in range(10):
        y = 800 + k * 36
        d.line([(250, y), (820 - (k % 3) * 60, y - 2)], fill=(150, 146, 138), width=10)
    # a small plane drawn in the column
    d.polygon([(520, 820), (700, 800), (720, 812), (540, 834)], fill=(90, 90, 96), outline=INK, width=3)
    d.polygon([(600, 812), (640, 760), (660, 762), (640, 812)], fill=(90, 90, 96), outline=INK, width=3)
    # a desk lamp base
    d.ellipse([820, 1080, 1000, 1130], fill=(40, 60, 50), outline=INK, width=5)


def s_cover(t, D):
    img = ST.interior_set("office", "night", seed=21, floor_y=1240, window=True).render(t, D, move="push")
    ST.stamp(img, "nd_desk", _desk)
    SV.glow(img, 900, 760, 420, (255, 210, 140), 0.45)
    SV.emit_circle(900, 760, 80)
    # the stamp comes down on the paper
    p = SV.pop(t, 1.2, 0.25)
    if t > 1.2:
        lay = Image.new("RGBA", (520, 150), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([6, 6, 514, 144], radius=14, outline=(200, 40, 36), width=12)
        ld.text((60, 30), "SECRET", fill=(200, 40, 36), font=SV.F(SV.BLACK, 96))
        sc = 0.7 + 0.3 * p
        lay = lay.resize((int(520 * sc) or 1, int(150 * sc) or 1)).rotate(-8, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(lay, (540 - lay.size[0] // 2, 980 - lay.size[1] // 2))
    ST.person(img, 160, 1280, 460, ST.look("official", seed=12), silhouette=True, pose=ST.act(t, [(0, "stand"), (1.0, "reach")]),
              facing=1, t=t, rim=(255, 210, 150))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 10 secret: 29 years; the scorched pad, a melted helmet
def _scorch(L):
    d = ImageDraw.Draw(L)
    d.ellipse([60, 1080, 1020, 1300], fill=(46, 42, 40))
    d.ellipse([200, 1120, 880, 1260], fill=(30, 28, 28))
    # the twisted stump of the service tower
    d.line([(820, 1160), (840, 860), (900, 760), (870, 640)], fill=RUST, width=26)
    d.line([(820, 1160), (840, 860), (900, 760), (870, 640)], fill=INK, width=4)
    d.line([(720, 1170), (760, 980), (700, 880)], fill=RUST, width=20)
    # the helmet on the ground, front and centre
    d.chord([380, 1010, 640, 1230], 180, 360, fill=(70, 78, 60), outline=INK, width=8)
    d.rectangle([360, 1110, 660, 1140], fill=(60, 66, 52), outline=INK, width=6)
    d.arc([420, 1040, 600, 1180], 200, 260, fill=(120, 130, 100), width=8)


def s_secret(t, D):
    img = pad_set("night", 23, horizon=1000).render(t, D, move="pan_left", amount=0.5)
    ST.stamp(img, "nd_scorch", _scorch)
    FX.smoke_plume(img, 790, 1100, t, s=0.7, col="grey", seed=7, age=4 + t)
    SV.keep_box([290, 400, 790, 670], 20)
    SV.counter(img, 540, 530, SV.count_to(t, 0.1, 1.6, 29), label="YEARS OF SILENCE", size=140)
    return ST.grade(img, "night")
