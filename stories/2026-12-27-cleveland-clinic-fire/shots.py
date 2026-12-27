"""The Cleveland Clinic fire (15 May 1929): scene functions. Old nitrocellulose X-ray film stored in the basement by a
leaking steam pipe caught fire; it smouldered into poison gas (carbon monoxide, nitric oxide); explosions pushed the gas
up the pipe shafts into every floor; people fled into the stairwells, where it gathered. 123 died. The fumes, not the
flames, were the killer. Hospitals changed how they stored film. A clock upstairs stopped at 11:30."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
from severity import W, H, INK, ease, clamp, lerp, mix

GAS = ((96, 74, 30), (156, 128, 58), (208, 184, 112))          # yellow-brown nitrous fumes (shadow, base, highlight)
GAS_C = (168, 140, 70)
SV._KIND["fumes"] = dict(col=(186, 156, 80), size=(40, 90), streak=False, blur=12, speed=0.45, alpha=150)
BRICK = (196, 188, 170)

# building geometry (screen coords): 4 storeys + basement
BX0, BX1, BTOP, BGND = 230, 850, 500, 1240
FLOORS = [500, 685, 870, 1055, 1240]


def _facade(L):
    d = ImageDraw.Draw(L)
    # side shade and main block
    d.polygon([(BX1, BTOP), (BX1 + 70, BTOP + 30), (BX1 + 70, BGND), (BX1, BGND)], fill=mix(BRICK, (0, 0, 0), 0.35), outline=INK, width=6)
    d.rectangle([BX0, BTOP, BX1, BGND], fill=BRICK, outline=INK, width=7)
    for y in range(BTOP + 20, BGND, 26):                          # brick courses
        d.line([(BX0 + 4, y), (BX1 - 4, y)], fill=mix(BRICK, (0, 0, 0), 0.08), width=2)
    # cornice
    d.rectangle([BX0 - 24, BTOP - 30, BX1 + 24, BTOP + 6], fill=mix(BRICK, (255, 255, 255), 0.3), outline=INK, width=6)
    for x in range(BX0 - 14, BX1 + 20, 34):
        d.rectangle([x, BTOP + 6, x + 16, BTOP + 22], fill=mix(BRICK, (0, 0, 0), 0.2), outline=INK, width=2)
    # the atrium skylight on the roof
    d.polygon([(470, BTOP - 30), (540, BTOP - 100), (610, BTOP - 30)], fill=(150, 190, 210), outline=INK, width=6)
    d.line([(540, BTOP - 100), (540, BTOP - 30)], fill=INK, width=3)
    # floor bands and arched windows
    for k in range(4):
        y0, y1 = FLOORS[k], FLOORS[k + 1]
        d.line([(BX0, y1 - 6), (BX1, y1 - 6)], fill=mix(BRICK, (0, 0, 0), 0.3), width=6)
        for j in range(4):
            cx = BX0 + 80 + j * 153
            if k == 3 and j in (1, 2):
                continue
            top, bot = y0 + 40, y1 - 34
            d.rectangle([cx - 44, top + 30, cx + 44, bot], fill=(46, 58, 78), outline=INK, width=5)
            d.pieslice([cx - 44, top, cx + 44, top + 60], 180, 360, fill=(46, 58, 78), outline=INK, width=5)
            d.line([(cx, top + 10), (cx, bot)], fill=mix(BRICK, (255, 255, 255), 0.3), width=5)
            d.rectangle([cx - 54, bot, cx + 54, bot + 12], fill=mix(BRICK, (255, 255, 255), 0.35), outline=INK, width=3)
    # the entrance with columns
    d.rectangle([440, 1080, 640, BGND], fill=(70, 52, 40), outline=INK, width=6)
    d.pieslice([440, 1040, 640, 1120], 180, 360, fill=(70, 52, 40), outline=INK, width=6)
    for x in (418, 662):
        d.rectangle([x - 16, 1060, x + 16, BGND], fill=mix(BRICK, (255, 255, 255), 0.4), outline=INK, width=4)
    d.text((540, 1030), "THE CLINIC", font=SV.F(SV.BLACK, 30), fill=INK, anchor="mm")


def _street(img, d, w):
    d.rectangle([0, 1240, w, H], fill=(110, 108, 104))
    d.rectangle([0, 1240, w, 1262], fill=(150, 146, 140))
    for x in range(0, w, 160):
        d.line([(x, 1262), (x - 120, H)], fill=(96, 94, 90), width=3)
    d.rectangle([0, 1520, w, H], fill=(70, 70, 72))


def _neighbours(img, d, w):
    r = random.Random(3)
    x = 0
    while x < w:
        bw = r.randint(150, 260); top = r.randint(760, 1000)
        col = mix((150, 130, 120), (120, 130, 150), r.random())
        d.rectangle([x, top, x + bw, 1250], fill=col, outline=INK, width=4)
        for yy in range(top + 40, 1200, 90):
            for xx in range(x + 24, x + bw - 40, 60):
                d.rectangle([xx, yy, xx + 30, yy + 46], fill=(60, 70, 90))
        x += bw + r.randint(0, 20)


def outside_set(mood="day"):
    return ST.Set([(ST.sky(mood, 4, 0.6), 0.0), (lambda q: ST.clouds(q, mood, 4, y0=180, y1=600, n=5, speed=8), 0.1),
                   (ST.layer(("cc_nb", mood), _neighbours, tex=0.12), 0.3), (ST.layer("cc_street", _street, tex=0.14), 0.8)], mood)


def window_centres():
    out = []
    for k in range(4):
        for j in range(4):
            if k == 3 and j in (1, 2): continue
            out.append((BX0 + 80 + j * 153, FLOORS[k] + 90))
    return out


# ------------------------------------------------------------------ 0 hook: the explosion blows out the skylight, fumes pour out
T_HOOK = 0.85
def s_hook(t, D):
    img = outside_set("day").render(t, D, move="push", amount=0.6)
    ST.contact_shadow(img, 560, 1245, 760, a=120)
    ST.stamp(img, "cc_facade", _facade)
    a = t - T_HOOK
    if a > 0:
        FX.debris(img, 540, BTOP - 60, a, n=16, s=0.8, ground=1240, kind="glass", seed=5, power=1.0)
        FX.dust_burst(img, 540, BTOP - 70, a, s=0.55, col=GAS, seed=3, life=3.0)
        for i, (wx, wy) in enumerate(window_centres()[:8]):
            FX.smoke_plume(img, wx, wy, t, s=0.22, col=GAS, seed=20 + i, wind=0.4, height=500, age=max(0.0, a - 0.05 * i))
    ST.crowd(img, 40, 230, 1250, 4, 190, seed=7, t=t, rim=(255, 230, 190), rows=1, react=T_HOOK + 0.1, hit=(T_HOOK, 540))
    ST.crowd(img, 870, 1050, 1250, 4, 190, seed=8, t=t, rim=(255, 230, 190), rows=1, react=T_HOOK + 0.1, hit=(T_HOOK, 540))
    img = FX.impact_frame(img, a, 540, BTOP - 60)
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 1 toll: a busy clinic; 123 would die
def s_toll(t, D):
    s = ST.interior_set("hospital", "day", seed=5, floor_y=1230, window=True)
    img = s.render(t, D, move="pan_right", amount=0.6)
    d = ImageDraw.Draw(img)
    for bx in (120, 640):                                           # waiting benches
        d.rectangle([bx, 1120, bx + 330, 1150], fill=(130, 90, 60), outline=INK, width=5)
        for lx in (bx + 20, bx + 300):
            d.rectangle([lx, 1150, lx + 14, 1230], fill=(100, 70, 46), outline=INK, width=3)
    ST.crowd(img, 60, 1020, 1228, 6, 340, seed=11, t=t, col=(30, 32, 44), rim=(255, 236, 200), rows=1)
    x, travel = ST.walk_x(t, 0, 120, 0.9 * 440, 440)
    ST.person(img, x, 1250, 440, ST.look("doctor", seed=4), pose="walk", facing=1, t=t, travel=travel, light=(255, 240, 210))
    ST.dust(img, t, n=30, seed=6, region=(0, 300, W, 1200))
    SV.keep_box([300, 390, 780, 660], 20)
    SV.counter(img, 540, 520, SV.count_to(t, 0.2, 1.4, 123), label="WOULD DIE", size=140, col=SV.RED)
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ the basement store room
BULB = (470, 330)


def _base_wall(img, d, w):
    d.rectangle([0, 0, w, H], fill=(84, 72, 64))
    for y in range(0, 1240, 44):
        off = 0 if (y // 44) % 2 else 40
        for x in range(-80 + off, w, 80):
            d.rectangle([x + 2, y + 2, x + 78, y + 42], fill=(98, 82, 70), outline=(62, 52, 46), width=2)
    d.rectangle([0, 1230, w, H], fill=(70, 66, 62))
    for x in range(0, w, 140):
        d.line([(x, 1230), (x - 200, H)], fill=(58, 54, 50), width=3)


def _pipes(img, d, w):
    for y, col in ((200, (150, 150, 156)), (260, (126, 120, 112))):
        d.rectangle([0, y, w, y + 40], fill=col, outline=INK, width=5)
        for x in range(60, w, 300):
            d.rectangle([x, y - 8, x + 30, y + 48], fill=mix(col, (0, 0, 0), 0.25), outline=INK, width=4)
    # the stripped section of the steam pipe (insulation removed) and the vertical riser
    d.rectangle([PAD_X(700), 196, PAD_X(830), 244], fill=(186, 120, 70), outline=INK, width=5)
    d.rectangle([PAD_X(930), 0, PAD_X(970), 1230], fill=(150, 150, 156), outline=INK, width=5)


def PAD_X(x): return x + ST.PAD


def _cabinets(L):
    d = ImageDraw.Draw(L)
    for k, cx in enumerate((210, 470, 730)):
        x0, x1 = cx - 120, cx + 120
        d.rectangle([x0, 760, x1, 1232], fill=(128, 88, 54), outline=INK, width=6)
        for j in range(4):
            y = 780 + j * 112
            d.rectangle([x0 + 14, y, x1 - 14, y + 98], fill=(146, 102, 64), outline=INK, width=4)
            d.rounded_rectangle([cx - 30, y + 40, cx + 30, y + 54], radius=6, fill=(210, 190, 120), outline=INK, width=2)
        # film envelopes stacked on top of the cabinets
        r = random.Random(k + 3)
        y = 760
        for j in range(9):
            hgt = r.randint(12, 20); dx = r.randint(-14, 14)
            d.rectangle([x0 + 6 + dx, y - hgt, x1 - 6 + dx, y], fill=mix((214, 196, 150), (180, 160, 120), r.random()), outline=INK, width=3)
            y -= hgt
        # a loose film sheet sticking out, dark and glossy
        d.polygon([(x0 + 30, y + 30), (x0 + 120, y - 30), (x0 + 150, y + 10), (x0 + 60, y + 60)], fill=(40, 46, 58), outline=INK, width=3)


def basement_set():
    return ST.Set([(ST.layer("cc_bwall", _base_wall, tex=0.16), 0.3), (ST.layer("cc_pipes", _pipes, tex=0.1), 0.6)], "night")


def bulb(img, t, sway=1.0, on=True):
    ang = 0.12 * sway * math.sin(t * 2.2)
    bx, by = BULB[0] + 150 * math.sin(ang), BULB[1] + 150 * math.cos(ang) - 150
    d = ImageDraw.Draw(img)
    d.line([(BULB[0], 0), (bx, by)], fill=INK, width=4)
    d.ellipse([bx - 18, by, bx + 18, by + 40], fill=(255, 236, 160) if on else (80, 80, 80), outline=INK, width=3)
    if on:
        SV.glow(img, bx, by + 20, 220, (255, 220, 140), 0.55)
        SV.emit_circle(bx, by + 20, 22)
    return bx, by + 20


# ------------------------------------------------------------------ 2 basement: old film by a leaking steam pipe
def s_basement(t, D):
    img = basement_set().render(t, D, move="pan_left", amount=0.7)
    ST.stamp(img, "cc_cab", _cabinets)
    bx, by = bulb(img, t)
    ST.god_rays(img, (bx, by), (480, 1000), (255, 220, 150), n=5, a=22, t=t)
    # steam hissing from the stripped joint, drifting over the film
    SV.flow(img, t, (770, 230), (520, 600), kind="steam", strength=0.8, spread=120, n=26, seed=4)
    # the steamfitter at the pipe, reaching up
    ST.person(img, 900, 1250, 430, ST.look("worker", seed=5), pose=ST.act(t, [(0, "reach"), (1.6, "point")]), facing=-1, t=t,
              light=(255, 220, 150), expression="focused")
    if t > 0.5:
        SV.callout(img, 760, 240, 640, 470, "PIPE INSULATION STRIPPED", clamp((t - 0.5) / 0.4))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 3 film: nitrocellulose burns even without air (bell jar)
def _bench(L):
    d = ImageDraw.Draw(L)
    d.rectangle([90, 1100, 990, 1140], fill=(120, 84, 52), outline=INK, width=6)
    for x in (130, 930):
        d.rectangle([x - 16, 1140, x + 16, 1232], fill=(96, 66, 40), outline=INK, width=4)
    d.rectangle([330, 1080, 750, 1102], fill=(90, 90, 96), outline=INK, width=4)       # the jar's base plate


def _jar(img, t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([350, 600, 730, 1084], radius=150, fill=(200, 230, 240, 46), outline=(230, 246, 250, 230), width=8)
    d.ellipse([500, 560, 580, 620], fill=(200, 230, 240, 90), outline=(230, 246, 250, 230), width=6)
    d.line([(400, 700), (400, 1000)], fill=(255, 255, 255, 140), width=10)
    img.alpha_composite(lay)


def s_film(t, D):
    s = ST.interior_set("hospital", "night", seed=9, floor_y=1232, window=False)
    img = s.render(t, D, move="push")
    ST.stamp(img, "cc_bench", _bench)
    d = ImageDraw.Draw(img)
    # a strip of X-ray film standing in a clip inside the jar, burning from the top down
    burn = clamp((t - 0.3) / (D - 0.3))
    top = 720 + 260 * burn
    d.rectangle([520, top, 560, 1060], fill=(36, 42, 56), outline=INK, width=4)
    d.rectangle([510, 1050, 570, 1082], fill=(150, 150, 156), outline=INK, width=4)
    if t > 0.3:
        FX.fire(img, 540, top + 10, t, s=0.42, seed=4, n=4, w=70, embers=False)
        SV.emit_circle(540, top - 40, 40)
        FX.smoke_plume(img, 540, top - 60, t, s=0.16, col=GAS, seed=6, wind=0.0, height=320, age=t - 0.3)
    _jar(img, t)
    SV.keep_box([330, 300, 750, 560], 20)
    SV.gauge(img, 540, 430, 110, 0.03, "AIR GETTING IN", readout="NONE", t=t, ticks=("NONE", "", "", "", "", "FULL"))
    if t > 0.9:
        SV.callout(img, 540, top + 40, 860, 820, "STILL BURNING", clamp((t - 0.9) / 0.4), col=(255, 160, 80))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 4 ignite: it catches fire and turns to poison gas
T_IGN = 0.25
def s_ignite(t, D):
    img = basement_set().render(t, D, move="pan_right", amount=0.6)
    ST.stamp(img, "cc_cab", _cabinets)
    bx, by = bulb(img, t, sway=1.6)
    a = t - T_IGN
    if a > 0:
        for k, cx in enumerate((210, 470, 730)):
            g = clamp((a - 0.15 * k) / 0.5)
            if g > 0:
                FX.fire(img, cx, 640, t, s=0.5 * g, seed=k + 2, n=5, w=170)
                SV.emit_circle(cx, 560, 60 * g)
        FX.smoke_plume(img, 470, 600, t, s=0.7, col=GAS, seed=11, wind=0.1, height=700, age=a)
        g = clamp((a - 0.5) / 2.0)                         # the fumes bank down from the ceiling
        if g > 0:
            lay = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            depth = 40 + 130 * g
            for y in range(int(depth)):
                ld.line([(0, y), (W // 4, y + 3 * math.sin(t * 2 + y))], fill=GAS_C + (int(200 * g * (1 - y / depth) ** 0.6),))
            img.alpha_composite(lay.resize((W, H), Image.BILINEAR))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ cutaway of the building (blueprint inside)
def _inside(L, fill, t, fire_on=True):
    """The X-ray: floors, the pipe shafts, the basement fire and the fumes filling each floor (fill 0..1 per floor)."""
    d = ImageDraw.Draw(L)
    d.rectangle([BX0, BTOP, BX1, 1420], fill=(26, 34, 56), outline=(170, 220, 255), width=6)
    for y in FLOORS[1:]:
        d.line([(BX0, y), (BX1, y)], fill=(170, 220, 255), width=6)
    d.line([(BX0, 1420), (BX1, 1420)], fill=(170, 220, 255), width=6)
    # stairwell (zigzag) on the right, pipe shafts on the left
    for k in range(5):
        y0, y1 = (FLOORS + [1420])[k], (FLOORS + [1420])[k + 1]
        d.line([(BX1 - 150, y1), (BX1 - 30, y0)], fill=(170, 220, 255), width=4)
    for sx in (300, 360):
        d.rectangle([sx - 14, BTOP, sx + 14, 1420], outline=(255, 200, 120), width=4)
    for k in range(4):
        f = fill[k]
        if f <= 0: continue
        y0, y1 = FLOORS[k], FLOORS[k + 1]
        x1 = lerp(374, BX1 - 6, f)
        d.rectangle([374, y0 + 8, x1, y1 - 6], fill=GAS_C + (int(200 * min(1, f * 1.5)),))
    if fire_on:
        d.rectangle([380, 1260, 760, 1414], fill=(60, 30, 20))
        for k in range(5):
            fx_ = 420 + k * 70; hh = 70 + 30 * math.sin(t * 9 + k)
            d.polygon([(fx_ - 26, 1410), (fx_, 1410 - hh), (fx_ + 26, 1410)], fill=(255, 140, 50))


LIFT = 230


def lift(img, dy=LIFT):
    """Shift the cutaway up so the basement sits above the caption zone; the street fills the gap below."""
    out = Image.new("RGBA", (W, H), (70, 70, 72, 255))
    out.alpha_composite(img.crop((0, dy, W, H)), (0, 0))
    return out


def cutaway(t, D, fill, scan, mood="night", fire_on=True):
    outside = outside_set(mood).render(t, D, move="push", amount=0.5)
    ST.stamp(outside, "cc_facade", _facade)
    inside = outside.copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); _inside(lay, fill, t, fire_on)
    inside.alpha_composite(lay)
    inside = SV.blueprint(inside, keep=0.55)
    return SV.xray(outside, inside, scan)


# ------------------------------------------------------------------ 5 blast: explosions push the gas up the shafts into every floor
T_BL = 0.45
def s_blast(t, D):
    a = t - T_BL
    fill = [clamp((a - 0.6 - 0.25 * (3 - k)) / 1.6) for k in range(4)]
    img = cutaway(t, D, fill, clamp(t / 0.35))
    if a > 0:
        FX.explosion(img, 560, 1330, a, s=0.55, ground=1420, seed=4, smoke="dark")
        for k, sx in enumerate((300, 360)):
            SV.flow(img, t, (sx, 1380), (sx, BTOP + 20), kind="fumes", strength=clamp(a / 0.4), spread=20, n=22, seed=k + 3)
        for k in range(4):
            y = (FLOORS[k] + FLOORS[k + 1]) / 2
            SV.flow(img, t, (380, y), (BX1 - 20, y), kind="fumes", strength=0.6 * clamp((a - 0.5) / 0.4), spread=50, n=12, seed=k + 9)
    img = lift(img)
    img = FX.impact_frame(img, a, 560, 1330 - LIFT)
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 6 stairs: people run for the stairwells; the gas waits there
def _stairwell(img, d, w):
    d.rectangle([0, 0, w, H], fill=(178, 182, 172))
    for y in range(40, 1240, 90):
        d.line([(0, y), (w, y)], fill=(160, 164, 154), width=2)
    # the flight of stairs rising to the right, with its railing
    x0 = ST.PAD + 560
    for k in range(12):
        sx, sy = x0 + k * 50, 1230 - k * 46
        d.rectangle([sx, sy - 46, sx + 50, sy], fill=(150, 146, 136), outline=INK, width=3)
    d.polygon([(x0, 1230), (x0 + 600, 678), (x0 + 600, 1230)], fill=(130, 126, 118))
    for k in range(12):
        sx, sy = x0 + k * 50, 1230 - k * 46
        d.rectangle([sx, sy - 46, sx + 50, sy - 30], fill=(170, 164, 152), outline=INK, width=3)
    d.line([(x0 - 20, 1060), (x0 + 600, 490)], fill=(90, 60, 40), width=14)
    for k in range(0, 12, 2):
        sx, sy = x0 + k * 50 + 20, 1230 - k * 46 - 46
        d.line([(sx, sy), (sx, sy - 170)], fill=INK, width=6)
    # the landing floor and the stair door on the left
    d.rectangle([0, 1230, w, H], fill=(120, 118, 110))
    d.rectangle([ST.PAD + 40, 760, ST.PAD + 230, 1230], fill=(110, 80, 56), outline=INK, width=6)
    d.rectangle([ST.PAD + 70, 800, ST.PAD + 200, 900], fill=(60, 70, 80), outline=INK, width=4)
    d.text((ST.PAD + 135, 730), "STAIRS", font=SV.F(SV.BLACK, 34), fill=INK, anchor="mm")


T_GAS = 1.75
def s_stairs(t, D):
    s = ST.Set([(ST.layer("cc_stair", _stairwell, tex=0.14), 0.5)], "night")
    img = s.render(t, D, move="pan_left", amount=0.5)
    tg = T_GAS                                      # "The gas was waiting there."
    # gas already hanging in the stairwell, then sinking down the flight onto the landing
    FX.smoke_plume(img, 980, 560, t, s=0.6, col=GAS, seed=14, wind=-0.6, height=360, age=None)
    if t < tg + 1.3:
      ST.crowd(img, 300, 760, 1240, 4, 380, seed=31, t=t, col=(26, 26, 34), rim=(255, 220, 160), rows=1,
             react=0.3, fall=(300, 760), fall_t=clamp((t - tg - 0.2) / 1.0), fall_from="right")
    # two more run in from the corridor
    for k, (x0, h, sd) in enumerate(((-260, 420, 3), (-520, 400, 6))):
        x, travel = ST.walk_x(t, 0, x0, 2.2 * h, h, run=True)
        if x < W + 200:
            ST.person(img, x, 1250 + 6 * k, h, ST.look("civilian", seed=sd), silhouette=True, pose="run", facing=1, t=t,
                      travel=travel, rim=(255, 220, 160))
    SV.fog_creep(img, t, clamp((t - tg) / 1.0), 1240, col=GAS_C, alpha=255, height=560, from_left=False, seed=8)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7 twist: the flames weren't the killer, the fumes were (freeze)
def s_twist(t, D):
    img = lift(cutaway(t + 3, D + 3, [1, 1, 1, 1], 1.0))
    img = SV.freeze(img, clamp((t - 0.2) / 0.3) * 0.7)
    SV.callout(img, 560, 1340 - LIFT, 860, 1180, "FIRE: BASEMENT", clamp((t - 0.4) / 0.4), col=(255, 150, 70))
    SV.callout(img, 600, 780 - LIFT, 800, 470, "CARBON MONOXIDE", clamp((t - 0.9) / 0.4))
    SV.callout(img, 500, 960 - LIFT, 280, 600, "NITRIC OXIDE", clamp((t - 1.3) / 0.4))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 8 after: new rules for storing film
def _vault(L):
    d = ImageDraw.Draw(L)
    for k, cx in enumerate((200, 420, 640)):
        d.rectangle([cx - 100, 640, cx + 100, 1232], fill=(120, 130, 138), outline=INK, width=6)
        for j in range(5):
            y = 660 + j * 112
            d.rectangle([cx - 86, y, cx + 86, y + 100], fill=(140, 150, 158), outline=INK, width=4)
            d.rectangle([cx - 24, y + 42, cx + 24, y + 56], fill=(80, 86, 92), outline=INK, width=2)
        for j in range(4):
            d.line([(cx - 60, 650 + j * 6), (cx + 60, 650 + j * 6)], fill=(60, 64, 70), width=2)
    d.rectangle([800, 500, 1020, 1232], fill=(96, 100, 104), outline=INK, width=8)      # a steel vault door
    d.ellipse([870, 820, 950, 900], fill=(160, 164, 170), outline=INK, width=6)
    for a in range(0, 360, 60):
        r = math.radians(a); d.line([(910, 860), (910 + 60 * math.cos(r), 860 + 60 * math.sin(r))], fill=INK, width=6)


def s_after(t, D):
    s = ST.interior_set("warehouse", "day", seed=17, floor_y=1232, window=True)
    img = s.render(t, D, move="pan_right", amount=0.6)
    ST.stamp(img, "cc_vault", _vault)
    ST.god_rays(img, (900, 250), (500, 1100), (255, 240, 210), n=5, a=24, t=t)
    x, travel = ST.walk_x(t, 0, 80, 0.9 * 430, 430)
    ST.person(img, x, 1250, 430, ST.look("doctor", seed=8), pose="walk", facing=1, t=t, travel=travel, light=(255, 240, 210))
    if t > 0.6:
        SV.callout(img, 910, 860, 760, 420, "FIREPROOF FILM VAULT", clamp((t - 0.6) / 0.4))
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 9 end: a clock upstairs stopped at 11:30; memorial
def s_end(t, D):
    s = ST.interior_set("hospital", "night", seed=21, floor_y=1232, window=True)
    img = s.render(t + 2.0, D + 2.0, move="push", amount=0.6)
    SV.fog_creep(img, t + 5, 1.0, 1240, col=GAS_C, alpha=90, height=300, seed=12)
    SV.stopped_clock(img, 540, 1010, 170, 11, 30, cracked=False)
    ST.god_rays(img, (860, 300), (540, 1000), (255, 230, 190), n=5, a=24, t=t)
    g = ease(clamp((t - 0.6) / 0.5))
    if g > 0:
        img = Image.blend(img, Image.new("RGBA", (W, H), (10, 10, 16, 255)), 0.3 * g)
        SV.keep_box([140, 330, 940, 770], 24); d = ImageDraw.Draw(img)
        d.rounded_rectangle([140, 330, 940, 770], radius=24, fill=(20, 18, 24), outline=(230, 220, 200), width=4)
        for k, (txt, sz, col) in enumerate((("In memory of", 46, (230, 220, 200)), ("the 123 people", 72, (255, 255, 255)),
                                            ("who lost their lives", 46, (230, 220, 200)),
                                            ("Cleveland Clinic, Ohio · 15 May 1929", 32, (200, 190, 170)))):
            d.text((540, 410 + k * 95 + (10 if k == 3 else 0)), txt, font=SV.F(SV.BLACK, sz), fill=col + (int(255 * g),), anchor="mm")
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 1 xfilm: "The X-ray film was." films on a lightbox, fumes curling off
def _lightbox(L):
    d = ImageDraw.Draw(L)
    d.rectangle([110, 520, 970, 1060], fill=(70, 74, 80), outline=INK, width=8)
    d.rectangle([140, 550, 940, 1030], fill=(236, 244, 250))
    r = random.Random(4)
    for k, x0 in enumerate((160, 425, 690)):
        d.rectangle([x0, 570, x0 + 230, 1010], fill=(34, 44, 62), outline=INK, width=4)
        d.rectangle([x0 + 12, 580, x0 + 60, 600], fill=(200, 210, 220))                 # the film's corner tag
        for j in range(5):                                                               # faint grey density bands
            y = 640 + j * 70 + r.randint(-10, 10)
            d.rounded_rectangle([x0 + 40, y, x0 + 190, y + 30], radius=14, fill=(70, 84, 104))
    d.rectangle([90, 1060, 990, 1090], fill=(90, 92, 98), outline=INK, width=5)
    for x in (200, 880):
        d.rectangle([x - 14, 1090, x + 14, 1232], fill=(80, 82, 88), outline=INK, width=4)


def s_xfilm(t, D):
    s = ST.interior_set("hospital", "night", seed=7, floor_y=1232, window=False)
    img = s.render(t, D, move="push")
    ST.stamp(img, "cc_lightbox", _lightbox)
    SV.glow(img, 540, 790, 520, (230, 245, 255), 0.35)
    SV.emit_circle(540, 790, 120)
    for k, x0 in enumerate((160, 425, 690)):
        FX.smoke_plume(img, x0 + 115, 560, t, s=0.24, col=GAS, seed=40 + k, wind=0.2, height=420, age=t + 0.6 * k)
    SV.callout(img, 540, 780, 760, 420, "NITRATE X-RAY FILM", clamp((t - 0.3) / 0.4))
    return ST.grade(img, "tense")


# ------------------------------------------------------------------ 3 down: the X-ray scans down the building to the basement store room
def s_down(t, D):
    img = cutaway(t, D, [0, 0, 0, 0], clamp(t / 0.6), mood="day", fire_on=False)
    p = clamp((t - 0.5) / 0.3)
    if p > 0:
        d = ImageDraw.Draw(img)
        a = int(255 * p * (0.6 + 0.4 * math.sin(t * 12)))
        d.rectangle([380, 1260, 760, 1414], outline=(255, 210, 60, a), width=8)
    img = lift(img)
    if p > 0:
        SV.callout(img, 570, 1330 - LIFT, 800, 400, "FILM STORE ROOM", p)
    return ST.grade(img, "night")
