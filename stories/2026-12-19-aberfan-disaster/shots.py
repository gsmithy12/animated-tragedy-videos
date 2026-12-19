"""The Aberfan disaster (1966): scene functions. A Welsh mining valley, the village school below colliery Tip 7,
the tip sinking overnight, the flowslide of black spoil, the empty classroom, and an X-ray of the springs under the tip.
Children are never shown: the school is seen from outside and the classroom is empty."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
from severity import W, H, INK, ease, clamp, lerp, mix

PAD = 240
SLURRY = ((16, 14, 14), (38, 34, 32), (84, 78, 72))          # black colliery spoil: deep, body, light
SFOAM = ((70, 66, 62), (104, 98, 92), (140, 134, 126))
SPOIL, SPOIL_D, SPOIL_L = (40, 38, 40), (22, 21, 24), (70, 68, 70)
STONE, STONE_D, STONE_L = (150, 138, 120), (110, 100, 88), (184, 172, 152)
SLATE, SLATE_D = (70, 76, 90), (48, 52, 64)
WARM = (255, 214, 140)
STREET = 1240


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


def pan(t, D, move, amount, depth):
    """Where a prop fixed to a set layer of this depth has moved on screen (dx, dy), matching Set.render."""
    p = ease(t / max(D, 0.01))
    dx = {"pan_right": -1, "pan_left": 1}.get(move, 0) * (p - 0.5) * 2 * PAD * 0.8 * amount
    dy = (-(p - 0.5) * 60 * depth) if move == "push" else 0
    return dx * depth, dy


def rain(img, t, n=110, a=120, seed=3, slant=0.25):
    d = ImageDraw.Draw(img, "RGBA"); r = random.Random(seed)
    for i in range(n):
        sp = r.uniform(1400, 2000); x0 = r.uniform(-200, W + 200); ph = r.uniform(0, H)
        y = (ph + t * sp) % (H + 200) - 100; x = x0 + y * slant
        ln = r.uniform(30, 60)
        d.line([(x, y), (x + ln * slant, y + ln)], fill=(200, 210, 225, a), width=2)


# ------------------------------------------------------------------ the valley set
def _far_side(img, d, w):
    r = random.Random(2)
    pts = [(x, 520 + 60 * math.sin(x / 330 + 1) + 22 * math.sin(x / 90) + r.uniform(-4, 4)) for x in range(0, w + 40, 40)]
    d.polygon([(0, 1100)] + pts + [(w, 1100)], fill=(92, 104, 96))
    for k in range(40):                                            # field walls on the far valley side
        x = r.uniform(0, w); y = r.uniform(640, 980)
        d.line([(x, y), (x + r.uniform(60, 160), y + r.uniform(-20, 20))], fill=(74, 84, 78), width=3)


def _hillside(img, d, w):
    """The near valley side rising to the left, with old grassed-over tips; Tip 7 is drawn per frame on top."""
    r = random.Random(5)
    pts = [(x, 600 + x * 0.42 + 16 * math.sin(x / 70)) for x in range(0, w + 40, 40)]
    d.polygon([(0, 1250)] + pts + [(w, 1250)], fill=(84, 96, 72), outline=INK)
    for cx, wd, hh in ((120, 300, 120), (1300, 360, 90)):           # older tips, partly grassed
        by = 600 + cx * 0.42
        d.polygon([(cx - wd / 2, by + 30), (cx - 30, by - hh), (cx + 40, by - hh + 6), (cx + wd / 2, by + 40)], fill=(56, 60, 52), outline=INK, width=4)
    for k in range(30):
        x = r.uniform(0, w); y = 640 + x * 0.42 + r.uniform(40, 300)
        d.line([(x, y), (x + 70, y + 30)], fill=(70, 82, 60), width=3)


def _terraces(img, d, w):
    """Rows of terraced miners' houses down the valley, slate roofs and chimneys."""
    r = random.Random(8)
    for row, (base, hh, sc) in enumerate(((1090, 120, 0.7), (1185, 170, 1.0))):
        x = -20 + row * 40
        while x < w:
            bw = 110 * sc
            wall = mix(STONE, (120, 110, 100), r.random() * 0.5) if row else mix(STONE_D, (90, 96, 104), 0.4)
            d.rectangle([x, base - hh, x + bw, base], fill=wall, outline=INK, width=3)
            d.polygon([(x - 4, base - hh), (x + bw / 2, base - hh - 46 * sc), (x + bw + 4, base - hh)], fill=SLATE, outline=INK)
            d.rectangle([x + bw * 0.7, base - hh - 60 * sc, x + bw * 0.8, base - hh - 20 * sc], fill=STONE_D, outline=INK, width=2)
            for k in (0.18, 0.58):
                d.rectangle([x + bw * k, base - hh * 0.7, x + bw * (k + 0.22), base - hh * 0.4], fill=WARM if r.random() < 0.4 else (60, 70, 86), outline=INK, width=2)
            d.rectangle([x + bw * 0.42, base - hh * 0.35, x + bw * 0.56, base], fill=(60, 40, 34), outline=INK, width=2)
            x += bw + 2


def _street(img, d, w):
    d.rectangle([0, STREET, w, H], fill=(70, 72, 78))
    d.rectangle([0, STREET - 8, w, STREET + 18], fill=(120, 118, 114), outline=INK, width=4)        # kerb
    for k in range(9):
        y = STREET + 40 + k * k * 9 + k * 24
        d.line([(0, y), (w, y)], fill=(80, 82, 88), width=2 + k // 3)
    r = random.Random(4)
    for _ in range(40):                                            # puddles
        x = r.uniform(0, w); y = r.uniform(STREET + 60, H)
        d.ellipse([x - 50, y - 6, x + 50, y + 6], fill=(110, 118, 132))


def valley_set(mood="overcast", seed=1, village=True):
    layers = [(ST.sky(mood, seed, 0.4), 0.0), (lambda t: ST.clouds(t, mood, seed, y0=120, y1=520, n=9, speed=6), 0.1),
              (ST.layer(("far", mood), _far_side, tex=0.1), 0.2), (ST.haze(980, (190, 196, 200), 80), 0.25),
              (ST.layer(("hill", mood), _hillside, tex=0.14), 0.35)]
    if village: layers.append((ST.layer(("terr", mood), _terraces, tex=0.12), 0.6))
    layers.append((ST.layer(("street", mood), _street, tex=0.1), 0.9))
    return ST.Set(layers, mood)


# ------------------------------------------------------------------ props
def _school_draw(L, x0, base, w=600, h=430):
    d = ImageDraw.Draw(L); x1 = x0 + w
    d.rectangle([x0, base - h, x1, base], fill=STONE, outline=INK, width=6)
    d.rectangle([x0 + w * 0.62, base - h, x1, base], fill=STONE_D)                       # cel shade
    for k in range(10):                                                                     # stone courses
        y = base - h + 30 + k * 40
        d.line([(x0 + 6, y), (x1 - 6, y)], fill=STONE_L if k % 2 else STONE_D, width=2)
    for gx in (x0 + w * 0.25, x0 + w * 0.75):                                              # two gables
        d.polygon([(gx - w * 0.27, base - h), (gx, base - h - 170), (gx + w * 0.27, base - h)], fill=STONE, outline=INK, width=6)
    d.polygon([(x0 - 14, base - h + 4), (x0 + w * 0.25, base - h - 176), (x0 + w * 0.5, base - h - 40),
               (x0 + w * 0.75, base - h - 176), (x1 + 14, base - h + 4)], outline=SLATE_D, width=14)
    d.rectangle([x0 + w * 0.47, base - h - 120, x0 + w * 0.53, base - h - 40], fill=STONE_D, outline=INK, width=3)
    d.polygon([(x0 + w * 0.45, base - h - 120), (x0 + w * 0.5, base - h - 160), (x0 + w * 0.55, base - h - 120)], fill=SLATE, outline=INK)
    for k in range(5):                                                                      # tall arched windows, lit
        wx = x0 + 40 + k * (w - 80) / 4.6
        d.rounded_rectangle([wx, base - h + 90, wx + 70, base - 110], radius=30, fill=WARM, outline=INK, width=5)
        d.line([(wx + 35, base - h + 94), (wx + 35, base - 112)], fill=(150, 120, 80), width=4)
        d.line([(wx + 4, base - h * 0.5), (wx + 66, base - h * 0.5)], fill=(150, 120, 80), width=4)
    d.rectangle([x0 + w * 0.44, base - 120, x0 + w * 0.56, base], fill=(70, 46, 36), outline=INK, width=5)   # door
    d.rectangle([x0 - 30, base - 60, x1 + 30, base], fill=(124, 116, 104), outline=INK, width=4)             # yard wall


def school(img, x0, base, dx=0, dy=0, w=600, h=430):
    ST.stamp(img, ("school", x0, base, w, h), lambda L: _school_draw(L, x0, base, w, h), dx, dy)
    for k in range(5):
        wx = x0 + 40 + k * (w - 80) / 4.6 + 35 + dx
        SV.emit_circle(wx, base - h * 0.55 + dy, 40)


def tip(img, cx, by, wd, ht, slump=0.0, flank=0.0, wet=0.0):
    """Tip 7: a huge cone of black colliery waste. slump: the crown sinks (px); flank: the lower right flank gone (0..1)."""
    d = ImageDraw.Draw(img)
    l, r_ = cx - wd / 2, cx + wd / 2
    pk = by - ht
    crown = [(cx - wd * 0.12, pk + slump * 0.6), (cx, pk + slump), (cx + wd * 0.1, pk + slump * 0.7)]
    fl = flank * wd * 0.22
    body = [(l, by), (cx - wd * 0.3, by - ht * 0.55)] + crown + [(cx + wd * 0.28, by - ht * 0.5 + fl * 0.6), (r_ - fl, by)]
    d.polygon(body, fill=SPOIL, outline=INK, width=7)
    d.polygon([(cx + 6, pk + slump), (cx + wd * 0.1, pk + slump * 0.7), (cx + wd * 0.28, by - ht * 0.5 + fl * 0.6),
               (r_ - fl, by), (cx + wd * 0.1, by)], fill=SPOIL_D)                            # shade on the right
    r = random.Random(7)
    for k in range(9):                                                                      # tipping streaks
        fx_ = r.uniform(-0.38, 0.3)
        x0 = cx + fx_ * wd * 0.3; y0 = pk + slump + 30 + k * 6
        d.line([(x0, y0), (cx + fx_ * wd * 0.95, by - 10)], fill=SPOIL_L, width=3)
    if wet > 0:                                                                             # wet sheen
        for k in range(6):
            yy = by - ht * (0.12 + k * 0.1)
            d.line([(cx - wd * (0.4 - k * 0.05), yy), (cx - wd * (0.25 - k * 0.04), yy - 8)], fill=(150, 160, 176), width=4)
    return body


def desk(L, x, fy, s=1.0):
    d = ImageDraw.Draw(L)
    tw, th = 150 * s, 60 * s
    d.polygon([(x - tw / 2, fy - 90 * s), (x + tw / 2, fy - 90 * s), (x + tw / 2 + 14 * s, fy - 90 * s + th * 0.4), (x - tw / 2 + 14 * s, fy - 90 * s + th * 0.4)],
              fill=(150, 104, 62), outline=INK, width=max(2, int(4 * s)))
    d.rectangle([x - tw / 2 + 14 * s, fy - 90 * s + th * 0.4, x + tw / 2 + 14 * s, fy - 90 * s + th * 0.4 + 12 * s], fill=(110, 74, 44), outline=INK, width=2)
    for lx in (x - tw / 2 + 22 * s, x + tw / 2 + 6 * s):
        d.rectangle([lx - 4 * s, fy - 90 * s + th * 0.4 + 12 * s, lx + 4 * s, fy], fill=(60, 60, 64), outline=INK, width=2)
    d.ellipse([x + tw * 0.25, fy - 90 * s + 4 * s, x + tw * 0.25 + 16 * s, fy - 90 * s + 12 * s], fill=(30, 30, 60))   # inkwell
    # the bench behind it
    d.rectangle([x - tw / 2 - 6 * s, fy - 52 * s - 40 * s, x + tw / 2 - 6 * s, fy - 52 * s - 30 * s], fill=(130, 90, 54), outline=INK, width=2)


# ------------------------------------------------------------------ 0 hook: the black wave reaches the school
T_HOOK_HIT = 1.35
def s_hook(t, D):
    mv = "push"; s = valley_set("storm", 2)
    img = s.render(t, D, move=mv)
    dx, dy = pan(t, D, mv, 1, 0.9)
    tip(img, 160, 640, 420, 260, slump=40, flank=1.0, wet=1)
    school(img, 300, STREET, dx, dy)
    fx = lerp(-260, 1240, ease(clamp(t / 2.6)) * 0.6 + clamp(t / 2.6) * 0.4)
    hh = lerp(260, 360, clamp(t / 1.5))
    FX.flood_wave(img, fx, STREET + 10, hh, t, s=1.0, col=SLURRY, foam=SFOAM, seed=3, length=1700)
    if t > T_HOOK_HIT:
        FX.dust_burst(img, 620, STREET, t - T_HOOK_HIT, s=0.7, col=((30, 28, 28), (64, 60, 58), (104, 98, 92)), life=3.0, seed=2)
        FX.debris(img, 640, STREET - 300, t - T_HOOK_HIT, n=20, s=1.0, ground=STREET + 20, kind="rock", seed=5)
    rain(img, t, 90, 110)
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 1 stakes: the village, the school, the tip above
def s_stakes(t, D):
    mv = "pan_right"; s = valley_set("overcast", 3)
    img = s.render(t, D, move=mv, amount=0.7)
    hx, hy = pan(t, D, mv, 0.7, 0.35)
    tip(img, 300 + hx, 760, 520, 300, wet=0.4)
    dx, dy = pan(t, D, mv, 0.7, 0.9)
    school(img, 380, STREET, dx, dy)
    h = 400
    x, tr = ST.walk_x(t, 0.0, -60 + dx, 0.9 * h, h)
    ST.person(img, x, STREET + 140, h, ST.look("civilian", seed=12), pose="walk", facing=1, t=t, travel=tr,
              light=(220, 220, 230), expression="neutral")
    SV.glow(img, 680 + dx, STREET - 220, 260, WARM, 0.25)
    if t > 2.6:
        SV.keep_box([140, 330, 940, 420], 14)
        SV._label(img, 540, 375, "LAST DAY BEFORE HALF-TERM", size=50, bg=INK, p=pop(t, 2.6))
    rain(img, t, 40, 70)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 2 tip: Tip 7, 111 feet of waste
def _skip_rails(L):
    d = ImageDraw.Draw(L)
    d.line([(1100, 980), (560, 560)], fill=(60, 54, 50), width=14)
    d.line([(1100, 1000), (560, 580)], fill=(90, 84, 78), width=6)
    for k in range(14):
        x = 1100 - k * 40; y = 990 - k * 31
        d.line([(x - 10, y - 16), (x + 10, y + 16)], fill=(80, 64, 50), width=6)


def s_tip(t, D):
    mv = "push"; s = valley_set("overcast", 4, village=False)
    img = s.render(t, D, move=mv)
    tip(img, 520, 1235, 900, 560, wet=0.7)
    ST.stamp(img, "rails", _skip_rails)
    k = (t * 0.45) % 1.0                                         # a tram of waste climbs and tips at the crest
    sx, sy = lerp(1000, 600, ease(clamp(k / 0.7))), lerp(903, 590, ease(clamp(k / 0.7)))
    d = ImageDraw.Draw(img)
    ang = 0 if k < 0.7 else min(1, (k - 0.7) / 0.1)
    d.polygon([(sx - 50, sy - 40 - 20 * ang), (sx + 50, sy - 40 + 10 * ang), (sx + 44, sy + 10), (sx - 44, sy + 10)], fill=(96, 70, 50), outline=INK, width=5)
    d.ellipse([sx - 36, sy + 2, sx - 12, sy + 26], fill=(40, 40, 44), outline=INK); d.ellipse([sx + 12, sy + 2, sx + 36, sy + 26], fill=(40, 40, 44), outline=INK)
    if k > 0.72:
        r = random.Random(int(t * 10))
        for i in range(14):
            a = (k - 0.72) * 3 + i * 0.03
            px = sx - 60 - a * 160 - r.uniform(0, 40); py = sy - 20 + a * a * 500 + r.uniform(0, 20)
            d.ellipse([px - 9, py - 7, px + 9, py + 7], fill=SPOIL_L, outline=INK, width=2)
    # height ruler and counter
    d.line([(150, 540), (150, 1190)], fill=(255, 220, 80), width=6)
    for j in range(7):
        y = 1190 - j * 650 / 6; d.line([(130, y), (170, y)], fill=(255, 220, 80), width=5)
    SV.keep_box([290, 330, 790, 620], 20)
    SV.counter(img, 540, 470, SV.count_to(t, 2.5, 1.6, 111), label="FEET HIGH", size=130)
    if t < 2.3:
        SV.keep_box([360, 860, 720, 950], 14)
        SV._label(img, 540, 905, "TIP 7", size=64, bg=SV.RED, p=pop(t, 0.3))
    rain(img, t, 70, 90)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 3 sink: at dawn the crown has sunk nine feet
T_SLUMP = 0.5
def _crest_ground(L):
    d = ImageDraw.Draw(L)
    d.polygon([(0, 1110), (W, 1050), (W, H), (0, H)], fill=SPOIL, outline=INK, width=6)
    r = random.Random(3)
    for _ in range(70):
        x = r.uniform(0, W); y = r.uniform(1120, H)
        d.ellipse([x - 16, y - 6, x + 16, y + 6], fill=SPOIL_L if r.random() < 0.4 else SPOIL_D)


def s_sink(t, D):
    s = valley_set("dawn", 5, village=False)
    img = s.render(t, D, move="pan_left", amount=0.4)
    ST.stamp(img, "crest", _crest_ground)
    sink = 120 * ease(clamp((t - T_SLUMP) / 1.1))
    d = ImageDraw.Draw(img)
    hole = [(420, 1090), (560, 1080 + sink * 0.3), (700, 1084 + sink * 0.9), (900, 1072 + sink * 0.5), (1040, 1060), (1040, 1200), (400, 1210)]
    d.polygon([(380, 1100), (1060, 1060), (1060, 1100 + sink * 0.6), (380, 1110 + sink * 0.2)], fill=(14, 12, 14))
    d.polygon(hole, fill=SPOIL_D, outline=INK, width=5)
    if sink > 5:                                                       # cracks opening
        for k, (x0, y0) in enumerate(((470, 1130), (640, 1150), (820, 1120), (960, 1110))):
            ln = sink * (0.6 + 0.2 * k)
            d.line([(x0, y0), (x0 + 20, y0 + ln * 0.5), (x0 - 10, y0 + ln)], fill=(6, 6, 8), width=6)
    d.line([(1080, 1000), (560, 1060 + sink * 0.7)], fill=(60, 54, 50), width=14)   # the tramway rails sag into it
    d.line([(1080, 1020), (560, 1080 + sink * 0.7)], fill=(90, 84, 78), width=6)
    h = 430
    pose = ST.act(t, [(0, "stand"), (T_SLUMP + 0.6, "hands_head")])
    ST.person(img, 250, 1250, h, ST.look("miner", seed=4), pose=pose, facing=1, t=t,
              expression="shocked" if t > T_SLUMP + 0.5 else "worried", light=(255, 210, 150))
    SV.glow(img, 262, 1250 - h * 0.93, 90, (255, 240, 180), 0.8); SV.emit_circle(262, 1250 - h * 0.93, 22)
    SV.keep_box([290, 330, 790, 620], 20)
    SV.counter(img, 540, 470, SV.count_to(t, T_SLUMP, 1.1, 9), label="FEET SUNK", size=130, col=(255, 90, 70))
    if t > 1.7:
        SV.keep_box([250, 660, 830, 740], 14)
        SV._label(img, 540, 700, "7:30 AM · WORK STOPPED", size=46, bg=INK, p=pop(t, 1.7))
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 4 impact: Tip 7 breaks loose and pours downhill
T_BREAK = 1.35
SLOPE = 19.0
def s_impact(t, D):
    mv = "pan_right"; s = valley_set("storm", 6)
    img = s.render(t, D, move=mv, amount=0.6)
    hx, hy = pan(t, D, mv, 0.6, 0.35)
    a = t - T_BREAK
    fl = clamp(a / 1.6) if a > 0 else 0.0
    wob = 4 * math.sin(t * 40) * clamp(1 - abs(a) / 0.4) if abs(a) < 0.4 else 0
    tip(img, 400 + hx + wob, 1040, 860, 470, slump=40, flank=fl, wet=1)
    if a > 0:                                                         # the flowslide, drawn level then tilted downhill
        lay = Image.new("RGBA", (W + 600, 900), (0, 0, 0, 0))
        front = lerp(260, 1400, ease(clamp(a / 3.4)))
        hh = lerp(220, 470, clamp(a / 1.2))
        FX.flood_wave(lay, front, 600, hh, t, s=1.0, col=SLURRY, foam=SFOAM, seed=6, length=1100)
        lay = lay.rotate(-SLOPE, resample=Image.BICUBIC, center=(300, 600))
        img.alpha_composite(lay, (int(170 + hx), 1000 - 600))
        FX.debris(img, 620 + hx, 980, a, n=22, s=0.9, ground=1000, kind="rock", seed=8)
    if t < 2.8:
        SV.keep_box([270, 330, 810, 410], 14)
        SV._label(img, 540, 370, "9:15 AM", size=60, bg=SV.RED, p=pop(t, 0.1))
    if t > 2.8:
        SV.keep_box([180, 420, 900, 700], 20)
        SV.counter(img, 540, 540, SV.count_to(t, 2.85, 1.8, 140000), label="CUBIC YARDS OF WASTE", size=120)
    rain(img, t, 80, 100)
    img = FX.impact_frame(img, a, 620 + hx, 980)
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 5 school: it buried the school
T_SCH = 0.45
DARK = ((30, 28, 28), (64, 60, 58), (104, 98, 92))
def s_school(t, D):
    mv = "push"; s = valley_set("storm", 7)
    img = s.render(t, D, move=mv)
    dx, dy = pan(t, D, mv, 1, 0.9)
    school(img, 200, STREET, dx, dy, w=640, h=450)
    fx = lerp(-400, 900, 1 - (1 - clamp(t / 1.5)) ** 2)
    FX.flood_wave(img, fx, STREET + 10, lerp(300, 380, clamp(t / 0.8)), t, s=1.0, col=SLURRY, foam=SFOAM, seed=9, length=1700)
    if t > T_SCH:
        FX.dust_burst(img, 500, STREET, t - T_SCH, s=1.1, col=DARK, life=2.6, seed=4)
        FX.debris(img, 420, STREET - 320, t - T_SCH, n=26, s=1.0, ground=STREET + 20, kind="rock", seed=11)
    ST.crowd(img, 900, 1080, STREET + 60, 3, 380, seed=21, t=t, col=(24, 22, 28), rim=(200, 200, 220), rows=1, react=T_SCH + 0.1)
    rain(img, t, 60, 90)
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 6 toll: the empty classroom
def _class_props(L):
    rows = [(1080, 0.62, 300, 880), (1160, 0.78, 240, 960), (1238, 0.95, 200, 1000)]
    for fy, s, x0, x1 in rows:
        n = 4
        for k in range(n):
            desk(L, lerp(x0, x1, k / (n - 1)), fy, s)
    d = ImageDraw.Draw(L)                                             # the black spoil that came through the wall
    pts = [(0, 620), (120, 640), (230, 760), (320, 900), (420, 1060), (470, 1200), (500, 1250), (0, 1250)]
    d.polygon(pts, fill=SPOIL, outline=INK, width=7)
    d.polygon([(0, 700), (140, 720), (260, 880), (360, 1060), (400, 1250), (0, 1250)], fill=SPOIL_D)
    r = random.Random(6)
    for _ in range(30):
        x = r.uniform(10, 430); y = r.uniform(700, 1230)
        if x < (y - 620) * 0.75 + 60:
            d.ellipse([x - 14, y - 6, x + 14, y + 6], fill=SPOIL_L)
    d.rectangle([380, 380, 760, 470], fill=(40, 60, 46), outline=INK, width=8)   # the blackboard, high on the wall
    d.rectangle([880, 330, 980, 430], fill=(236, 230, 214), outline=INK, width=5)


def s_toll(t, D):
    s = ST.interior_set("school", "night", seed=3, floor_y=1060, window=True)
    img = s.render(t, D, move="pan_left", amount=0.35)
    ST.stamp(img, "classprops", _class_props)
    ST.god_rays(img, (1060, 200), (600, 1200), (200, 210, 230), n=5, a=26, t=t)
    ST.dust(img, t, n=40, col=(200, 200, 210))
    SV.keep_box([250, 500, 830, 780], 20)
    if t < 2.35:
        SV.counter(img, 540, 600, SV.count_to(t, 0.2, 1.2, 144), label="PEOPLE DIED", size=130, col=(255, 90, 70))
    else:
        SV.counter(img, 540, 600, SV.count_to(t, 2.45, 1.0, 116), label="WERE CHILDREN", size=130, col=(255, 90, 70))
    return ST.grade(img, "cold")


# ------------------------------------------------------------------ 7 twist: rain alone didn't do it
T_TW = 0.35
def s_twist(t, D):
    s = valley_set("storm", 8, village=False)
    img = s.render(t, D, move="push")
    tip(img, 540, 1180, 880, 560, wet=1)
    rain(img, t, 160, 140)
    SV.keep_box([360, 320, 720, 620], 20)
    SV.gauge(img, 540, 470, 130, SV.needle(t, 0.0, 0.2, 0.92), "RAIN", t=t, ticks=("", "", "", "", "", "HEAVY"))
    if t > T_TW + 0.4:
        SV.keep_box([150, 670, 930, 760], 14)
        SV._label(img, 540, 715, "NOT JUST THE RAIN", size=60, bg=SV.RED, p=pop(t, T_TW + 0.4))
    return ST.grade(img, "storm")


# ------------------------------------------------------------------ 8 x-ray: the tip sat on springs
def _section(L):
    d = ImageDraw.Draw(L)
    d.polygon([(0, 1060), (W, 1180), (W, H), (0, H)], fill=(30, 44, 64), outline=(235, 245, 255), width=6)   # hillside rock
    r = random.Random(12)
    for _ in range(40):
        x = r.uniform(0, W); y = r.uniform(1200, H - 320) + x * 0.11
        d.ellipse([x - 22, y - 10, x + 22, y + 10], outline=(80, 110, 150), width=3)
    for sx in (360, 560, 760):                                       # the springs: water rising through the rock
        d.line([(sx - 60, H - 300), (sx - 20, 1300), (sx, 1130 + (sx - 360) * 0.11)], fill=(110, 200, 255), width=12)
        d.ellipse([sx - 26, 1110 + (sx - 360) * 0.11, sx + 26, 1150 + (sx - 360) * 0.11], fill=(140, 220, 255), outline=INK, width=3)


def s_xray(t, D):
    s = valley_set("storm", 9, village=False)
    outside = s.render(t, D, move="push")
    tip(outside, 560, 1130, 900, 560, wet=1)
    inside = s.render(t, D, move="push")
    inside.alpha_composite(Image.new("RGBA", (W, H), (10, 20, 40, 170)))
    ST.stamp(inside, "section", _section)
    body = tip(inside, 560, 1130, 900, 560)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)   # the base of the tip soaked from below
    dl.polygon(body, fill=(60, 140, 220, 140))
    soak = lerp(1130, 860, ease(clamp((t - 0.8) / 2.0)))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).rectangle([0, soak, W, H], fill=255)
    inside.paste(Image.alpha_composite(inside, lay), (0, 0), mask)
    inside = SV.blueprint(inside, keep=0.35)
    img = SV.xray(outside, inside, clamp(t / 0.7))
    if t > 0.6:
        for sx in (360, 560, 760):
            SV.flow(img, t - 0.6, (sx - 40, 1500), (sx, 1000), kind="water", strength=0.8, spread=30, seed=sx)
    img = SV.freeze(img, clamp((t - 3.4) / 0.3) * 0.7)
    SV.callout(img, 560, 1150, 760, 1060, "HIDDEN SPRINGS", clamp((t - 0.9) / 0.4))
    SV.callout(img, 450, 1000, 480, 760, "WASTE SOAKED FROM BELOW", clamp((t - 2.0) / 0.4))
    if t > 2.7:
        SV.keep_box([140, 330, 940, 420], 14)
        SV._label(img, 540, 375, "ON MAPS SINCE 1874", size=60, bg=SV.RED, p=pop(t, 2.7))
    return ST.grade(img, "storm")
