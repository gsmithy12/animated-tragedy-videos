"""Dyatlov Pass incident (1959): scene functions. Night snow slope, the cut tent, the flight downhill, the search,
the theories, the slab avalanche cutaway and impact, the cold."""
import math, random
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
from severity import W, H, INK, F, ease, clamp, lerp, mix

HIKER = dict(rim=(170, 200, 255))
SNOW_RIM = (190, 215, 255)


# ------------------------------------------------------------------ shared props
def _tent_draw(L, x0=200, y0=1210, w=680, h=250, slit=True, buried=0.0, collapsed=False):
    """Side view of the long ridge tent: canvas body, ridge line, poles, guy lines, the cut."""
    d = ImageDraw.Draw(L)
    can, can_d, can_l = (150, 142, 112), (104, 98, 76), (186, 178, 146)
    ridge_y = y0 - (h * 0.45 if collapsed else h)
    # guy lines and pegs
    for gx, side in ((x0 - 120, -1), (x0 + w + 120, 1)):
        d.line([(gx, y0 + 4), (x0 + (0 if side < 0 else w), ridge_y)], fill=(60, 56, 50), width=4)
        d.rectangle([gx - 6, y0 - 16, gx + 6, y0 + 8], fill=(90, 70, 50), outline=INK, width=3)
    if collapsed:
        pts = [(x0, y0), (x0 + 40, ridge_y + 30), (x0 + w * 0.3, ridge_y + 10), (x0 + w * 0.55, ridge_y + 60),
               (x0 + w * 0.8, ridge_y + 20), (x0 + w - 30, ridge_y + 40), (x0 + w, y0)]
    else:
        pts = [(x0, y0), (x0 + 30, ridge_y), (x0 + w - 30, ridge_y), (x0 + w, y0)]
    d.polygon(pts, fill=can, outline=INK, width=6)
    # cel shade: lower band darker, a light strip under the ridge
    d.polygon([(x0 + 10, y0 - 4), (x0 + 20, y0 - h * 0.28), (x0 + w - 20, y0 - h * 0.28), (x0 + w - 10, y0 - 4)], fill=can_d)
    if not collapsed:
        d.line([(x0 + 34, ridge_y + 10), (x0 + w - 34, ridge_y + 10)], fill=can_l, width=10)
        for k in range(1, 7):                                    # canvas seams
            xx = x0 + w * k / 7
            d.line([(xx, ridge_y + 4), (xx + (k - 3.5) * 4, y0 - 4)], fill=can_d, width=3)
        for px in (x0 + 30, x0 + w - 30):                        # ski poles holding the ends
            d.line([(px, ridge_y - 34), (px, y0)], fill=(60, 46, 34), width=8)
    d.line(pts, fill=INK, width=6)
    if slit:                                                     # the cut, made from the inside
        sx = x0 + w * 0.58
        sp = [(sx, ridge_y + 30), (sx + 14, ridge_y + 80), (sx - 8, ridge_y + 130), (sx + 18, ridge_y + 190), (sx + 2, y0 - 12)]
        if collapsed: sp = [(sx, ridge_y + 70), (sx + 12, ridge_y + 110), (sx - 4, y0 - 10)]
        d.line(sp, fill=(18, 16, 14), width=22, joint="curve")
        d.line([(p[0] + 7, p[1]) for p in sp], fill=can_l, width=4)
    if buried > 0:                                               # snow drifted over the canvas
        top = y0 - h * buried
        d.polygon([(x0 - 140, y0 + 6), (x0 + 40, top + 20), (x0 + w * 0.5, top - 10), (x0 + w - 40, top + 30),
                   (x0 + w + 160, y0 + 6)], fill=(236, 240, 248), outline=INK, width=5)
        d.line([(x0 + 60, top + 30), (x0 + w * 0.5, top + 4), (x0 + w - 60, top + 38)], fill=(255, 255, 255), width=8)


def tent(img, key, dx=0, dy=0, **kw):
    ST.stamp(img, ("tent", key), lambda L: _tent_draw(L, **kw), dx, dy)


def snowfall(img, t, n=140, wind=260, seed=3, big=False):
    r = random.Random(seed); d = ImageDraw.Draw(img)
    for i in range(n):
        x0, y0, sp = r.uniform(-300, W + 300), r.uniform(0, H), r.uniform(0.6, 1.4)
        s = r.uniform(2, 7 if big else 5)
        x = (x0 + t * wind * sp) % (W + 400) - 200
        y = (y0 + t * 340 * sp) % H
        d.ellipse([x - s, y - s, x + s, y + s], fill=(235, 242, 255, 210))


def conifers(d, w, base, n, seed, col, hmin, hmax):
    r = random.Random(seed)
    for _ in range(n):
        x = r.uniform(0, w); hh = r.uniform(hmin, hmax); y = base + r.uniform(-10, 20)
        for k in range(4):
            ww = hh * (0.34 - k * 0.06); yy = y - hh * k * 0.22
            d.polygon([(x - ww, yy), (x + ww, yy), (x, yy - hh * 0.42)], fill=col, outline=INK)
        d.rectangle([x - hh * 0.03, y, x + hh * 0.03, y + hh * 0.08], fill=mix(col, (0, 0, 0), 0.4))


def slope_set(mood="night", seed=11, forest=False):
    s = ST.outdoor_set("snow", mood=mood, seed=seed, horizon=1010, mountains=True, trees=30, fg=True)
    if forest:
        fl = ST.layer(("forest", mood, seed), lambda img, d, w: conifers(d, w, 1080, 26, seed, (24, 34, 40) if mood == "night" else (40, 62, 56), 160, 300), tex=0.1)
        s.layers.insert(-2, (fl, 0.6))
    return s


def runner(img, t, t0, x0, h, speed_k=2.0, seed=0, facing=1, light=SNOW_RIM):
    if t < t0: return None
    x, tr = ST.walk_x(t, t0, x0, speed_k * h * facing, h)
    if facing < 0: tr = abs(tr)
    ST.person(img, x, 1232, h, ST.look("civilian", seed=seed), pose="run", facing=facing, t=t, silhouette=True,
              rim=light, travel=tr)
    return x


# ------------------------------------------------------------------ 0 hook: the cut tent, they run
def s_hook(t, D):
    s = slope_set("night", 11)
    img = s.render(t, D, move="push")
    tent(img, "hook", x0=110, y0=1210, w=640, h=250, slit=True)
    # torchlight leaking through the cut
    SV.glow(img, 490, 1080, 170, (255, 200, 120), 0.55 + 0.1 * math.sin(t * 9))
    SV.emit_circle(490, 1080, 60)
    for i, (t0, h) in enumerate(((0.15, 420), (0.75, 400), (1.35, 430), (2.0, 390))):
        runner(img, t, t0, 500, h, 1.6, seed=20 + i)
    ST.god_rays(img, (820, 320), (500, 1200), (170, 190, 255), n=5, a=18, t=t)
    snowfall(img, t, 150, 300, big=True)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 1 map
def s_map(t, D):
    return SV.map_drop(t, D, 61.7546, 59.4553, "DYATLOV PASS, URALS")


# ------------------------------------------------------------------ 2 stakes: nine hikers, minus thirty
def s_stakes(t, D):
    s = slope_set("night", 12)
    img = s.render(t, D, move="pan_left")
    tent(img, "stakes", x0=60, y0=1120, w=420, h=160, slit=True)
    ST.crowd(img, 70, 700, 1235, 9, 330, seed=41, t=t, col=(20, 22, 32), rim=SNOW_RIM, rows=2)
    T = SV.count_to(t, 2.2, 1.2, 30)
    ST.thermometer(img, 880, 520, 460, 0.55 - 0.5 * clamp((t - 2.2) / 1.2), "Temperature", f"-{int(T)}°C", t=t)
    v = SV.count_to(t, 0.1, 0.8, 9)
    SV.keep_box([250, 350, 410, 530], 16)
    SV.counter(img, 330, 440, v, label="HIKERS", size=130)
    p = clamp((t - (D - 1.5)) / 0.4)
    SV.callout(img, 250, 1225, 160, 1120, "SOCKS", p)
    SV.callout(img, 520, 1228, 640, 1110, "BAREFOOT", clamp((t - (D - 1.0)) / 0.4))
    snowfall(img, t, 170, 420, seed=5)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 3 flee: more than a kilometre downhill
def s_flee(t, D):
    s = slope_set("night", 13, forest=True)
    img = s.render(t, D, move="pan_right", amount=1.2)
    d = ImageDraw.Draw(img)
    for k in range(14):                                        # footprints trail in the snow
        x = 80 + k * 70; d.ellipse([x, 1300 + (k % 2) * 16, x + 26, 1312 + (k % 2) * 16], fill=(170, 182, 205))
    for i, (t0, x0, h) in enumerate(((0.0, -60, 430), (0.35, -260, 400), (0.7, -420, 380))):
        runner(img, t, t0, x0, h, 0.9, seed=30 + i)
    p = pop(t, 0.6)
    if t > 0.6: SV.keep_box([170, 350, 910, 450], 20)
    SV._label(img, 540, 400, "MORE THAN 1 KM DOWNHILL", size=54, bg=SV.RED, p=p)
    snowfall(img, t, 140, 380, seed=7)
    return ST.grade(img, "night")


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


# ------------------------------------------------------------------ 4 found: the empty tent, weeks later
def s_found(t, D):
    s = slope_set("overcast", 14)
    img = s.render(t, D, move="pan_left")
    tent(img, "found", x0=300, y0=1215, w=520, h=330, slit=True, buried=0.25, collapsed=True)
    SV.boots(img, 450, 1290, 0.8)
    SV.boots(img, 680, 1296, 0.7, col=(58, 44, 36))
    h = 400
    for i, (x0, stop, sd, fc, last) in enumerate(((-100, 1.0, 1, 1, "hands_head"), (1250, 1.0, 2, -1, "point"))):
        x, tr = ST.walk_x(min(t, stop), 0.0, x0, 0.9 * h * fc, h)
        pose = ST.act(t, [(0, "walk"), (stop, "stand"), (stop + 0.5 + 0.3 * i, last)])
        ST.person(img, x, 1240, h, ST.look("rescuer", seed=sd), pose=pose, facing=fc,
                  expression="shocked" if t > stop else "worried", t=t, travel=abs(tr), light=(230, 236, 250))
    # calendar card
    SV.keep_box([640, 330, 1000, 560], 20)
    late = t > D * 0.55
    SV._label(img, 820, 400, "MAY 1959" if late else "26 FEB 1959", size=60, bg=SV.RED if late else INK, p=1.0)
    SV._label(img, 820, 500, "THE LAST FOUR FOUND" if late else "TENT FOUND, EMPTY", size=34, bg=INK, p=1.0)
    snowfall(img, t, 60, 120, seed=9)
    return ST.grade(img, "overcast")


# ------------------------------------------------------------------ 5 theories: aliens, yetis, secret weapons
def s_theories(t, D):
    s = slope_set("night", 15)
    img = s.render(t, D, move="rise")
    tent(img, "theo", x0=280, y0=1200, w=520, h=200, slit=True)
    # the orange lights in the sky that fed the legends
    for k, (x, y) in enumerate(((240, 760), (780, 690))):
        a = 0.6 + 0.3 * math.sin(t * 3 + k)
        SV.glow(img, x + 20 * math.sin(t + k), y, 130, (255, 150, 60), a)
        SV.emit_circle(x, y, 40)
    labels = [("ALIENS?", 230, 1.9), ("YETIS?", 540, 2.5), ("SECRET WEAPONS?", 850, 3.0)]
    ys = [380, 520, 660]
    for (txt, x, t0), y in zip(labels, ys):
        cx = 540
        if t < t0: continue
        hw0 = len(txt) * 21 + 40
        SV.keep_box([cx - hw0, y - 45, cx + hw0, y + 45], 14)
        SV._label(img, cx, y, txt, size=66, bg=(40, 30, 60), p=pop(t, t0))
        if t > D - 0.6:
            q = clamp((t - (D - 0.6) - (y - 380) / 1400) / 0.25)
            dd = ImageDraw.Draw(img)
            hw = len(txt) * 21 + 30
            dd.line([(cx - hw, y), (lerp(cx - hw, cx + hw, q), y)], fill=SV.RED, width=14)
    snowfall(img, t, 100, 200, seed=11)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 6 twist: X-ray cutaway of the slope
def _surf(x): return 560 + 600 * x / W


def _section(img, slab_off=0.0):
    d = ImageDraw.Draw(img)
    d.polygon([(0, _surf(0) + 130), (W, _surf(W) + 130), (W, H), (0, H)], fill=(104, 96, 90), outline=INK)
    for k in range(1, 6):
        d.line([(0, _surf(0) + 130 + k * 80), (W, _surf(W) + 130 + k * 80)], fill=(84, 78, 72), width=4)
    d.polygon([(0, _surf(0)), (W, _surf(W)), (W, _surf(W) + 130), (0, _surf(0) + 130)], fill=(222, 232, 246), outline=INK, width=5)
    for k in (40, 85):
        d.line([(0, _surf(0) + k), (W, _surf(W) + k)], fill=(190, 204, 226), width=3)
    yf = _surf(820)                                            # the cut for the tent
    d.polygon([(560, _surf(560)), (560, yf), (820, yf)], fill=(26, 34, 60), outline=INK, width=5)
    d.polygon([(585, yf), (800, yf), (692, yf - 150)], fill=(150, 142, 112), outline=INK, width=5)
    d.line([(692, yf - 150), (692, yf)], fill=(104, 98, 76), width=4)
    ox, oy = slab_off * 340, slab_off * 340 * 600 / W            # the wind-piled slab
    poly = [(180 + ox, _surf(180) + oy), (540 + ox, _surf(540) + oy), (540 + ox, _surf(540) - 85 + oy), (180 + ox, _surf(180) - 55 + oy)]
    d.polygon(poly, fill=(250, 252, 255), outline=SV.RED, width=7)
    return poly


def s_twist(t, D):
    s = slope_set("night", 18)
    outside = s.render(t, D, move="push")
    tent(outside, "tw", x0=260, y0=1210, w=560, h=220, slit=True)
    inside = s.render(t, D, move="push")
    sky = Image.new("RGBA", (W, H), (14, 20, 42, 150)); inside.alpha_composite(sky)
    _section(inside, slab_off=0.0)
    img = SV.xray(outside, inside, clamp(t / 0.8))
    if t > 0.6:
        SV.flow(img, t, (40, 260), (360, 600), kind="air", strength=0.8, spread=90, seed=3)
    img = SV.freeze(img, clamp((t - 1.4) / 0.3) * 0.7)
    SV.callout(img, 360, _surf(360) - 40, 360, 420, "WIND-PILED SNOW SLAB", clamp((t - 1.5) / 0.4))
    SV.callout(img, 692, _surf(820) - 70, 760, 1180, "TENT CUT INTO SLOPE", clamp((t - 1.9) / 0.4))
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7 slab: the slab slides onto the tent (main impact)
T_HIT = 1.9
def _bank_y(x): return 620 + 590 * x / 470


def _bank(L):
    d = ImageDraw.Draw(L)
    d.polygon([(-10, _bank_y(-10)), (480, 1222), (-10, 1222)], fill=(110, 124, 152), outline=INK, width=6)
    d.polygon([(-10, _bank_y(-10) + 120), (380, 1222), (-10, 1222)], fill=(80, 92, 118))
    d.line([(-10, _bank_y(-10) + 8), (470, 1214)], fill=(255, 255, 255), width=8)


def s_slab(t, D):
    s = slope_set("night", 16)
    img = s.render(t, D, move="static")
    hit = t >= T_HIT
    tent(img, "slab_after" if hit else "slab_before", x0=420, y0=1215, w=560, h=230, slit=True, collapsed=hit)
    ST.stamp(img, "bank", _bank)
    if not hit:                                                  # the slab sliding down the bank
        u = ease(clamp(t / T_HIT)) ** 1.5
        x = lerp(-420, 330, u)
        def blk(xx):
            yy = _bank_y(xx); x2 = xx + 300; y2 = _bank_y(x2)
            dd = ImageDraw.Draw(img)
            dd.polygon([(xx, yy), (x2, y2), (x2 + 95, y2 - 115), (xx + 95, yy - 115)], fill=(255, 255, 255), outline=INK, width=10)
            dd.polygon([(xx, yy), (x2, y2), (x2 + 30, y2 - 36), (xx + 30, yy - 36)], fill=(30, 36, 52))
            for k in range(1, 4):
                dd.line([(xx - 50 * k, yy - 40 - 10 * k), (xx - 50 * k - 140, _bank_y(xx - 50 * k - 140) - 40 - 10 * k)], fill=(225, 234, 250), width=5)
        blk(x)
    else:
        a = t - T_HIT
        ImageDraw.Draw(img).polygon([(380, 1222), (470, 1060), (700, 1010), (950, 1080), (1020, 1222)], fill=(236, 240, 250), outline=INK, width=6)
        FX.dust_burst(img, 680, 1215, a, s=1.0, col="white", life=2.2)
        FX.debris(img, 680, 1080, a, n=18, s=0.9, ground=1240, kind="glass", seed=5)
    img = FX.impact_frame(img, t - T_HIT, 680, 1100)
    snowfall(img, t, 120, 300, seed=13)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 8 cold: the fire under the cedar, the cold
def _cedar(L):
    d = ImageDraw.Draw(L)
    d.polygon([(500, 1240), (520, 560), (560, 560), (590, 1240)], fill=(60, 44, 34), outline=INK, width=6)
    r = random.Random(4)
    for k in range(9):
        y = 520 + k * 70; ww = 180 + k * 26
        d.polygon([(540 - ww, y + 90), (540 + ww, y + 70), (540 + 20, y - 40)], fill=(26, 46, 40), outline=INK, width=4)
        d.line([(540 - ww * 0.8, y + 80), (540 + ww * 0.6, y + 70)], fill=(236, 240, 250), width=6)


def s_cold(t, D):
    s = slope_set("night", 17, forest=True)
    img = s.render(t, D, move="push")
    ST.stamp(img, "cedar", _cedar)
    fs = max(0.15, 0.8 - 0.65 * t / D)
    FX.fire(img, 330, 1240, t, s=fs, n=4, w=110)
    SV.glow(img, 330, 1190, 260 * fs + 40, (255, 150, 60), 0.6 * fs)
    SV.emit_circle(330, 1200, 40)
    ft = clamp((t - 0.35) / 0.8)
    ST.crowd(img, 120, 960, 1240, 5, 360, seed=55, t=t, col=(18, 20, 30), rim=(255, 170, 110), rows=1,
             fall=(100, 980), fall_t=ft, fall_from="right")
    SV.fog_creep(img, t, clamp((t - 0.2) / 0.75), 1240, col=(226, 234, 250), alpha=235, height=520, from_left=False)
    snowfall(img, t, 160, 380, seed=15, big=True)
    return ST.grade(img, "night")
