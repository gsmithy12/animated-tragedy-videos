"""The St. Francis Dam (1928), PART 1: scene functions. A steep California canyon with the stepped concrete dam seen from
downstream (west abutment on the left, east on the right), its cracked face, the muddy leak at the west abutment, a
cutaway of water pushing through the rock, the engineer's visit, the keeper's cottage and the power going out."""
import math, random, os
from PIL import Image, ImageDraw
import severity as SV
import studio as ST
import fx as FX
import footage as FT
from severity import W, H, INK, ease, clamp, lerp, mix

PAD = 240
CON, CON_D, CON_L = (196, 188, 172), (150, 142, 130), (224, 218, 204)
RED_R, RED_D, RED_L = (158, 100, 72), (112, 68, 52), (192, 134, 98)       # the red rock of the west side
GRY_R, GRY_D, GRY_L = (124, 116, 104), (86, 80, 74), (158, 150, 134)      # the grey schist of the east side
MUD = ((74, 50, 32), (128, 90, 58), (182, 142, 100))
CREST, FOOT = 560, 1190


def pop(t, t0, d=0.3): return SV.pop(t, t0, d)


def pan(t, D, move, amount, depth):
    p = ease(t / max(D, 0.01))
    dx = {"pan_right": -1, "pan_left": 1}.get(move, 0) * (p - 0.5) * 2 * PAD * 0.8 * amount
    dy = (-(p - 0.5) * 60 * depth) if move == "push" else 0
    return dx * depth, dy


def lab(img, x, y, text, size, bg, t, t0, half=None):
    if t <= t0: return
    d = ImageDraw.Draw(img); w = d.textlength(text, font=SV.F(SV.BLACK, size)) / 2 + 30
    w = min(half or w, 470)
    SV.keep_box([x - w, y - size * 0.75, x + w, y + size * 0.75], 14)
    SV._label(img, x, y, text, size=size, bg=bg, p=pop(t, t0))


def nt(c, k):                                                               # night tint
    return mix(c, (18, 24, 48), k)


# ------------------------------------------------------------------ the dam, drawn once per light level
LEFT, RIGHT, BL, BR = 120, 960, 410, 670                                    # crest ends and the narrow foot


def edge_x(y, side):
    u = clamp((y - CREST) / (FOOT - CREST)); u = u ** 0.85
    return lerp(LEFT, BL, u) if side < 0 else lerp(RIGHT, BR, u)


def _dam_sprite(k):
    def mk():
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        c, cd, cl, ik = nt(CON, k), nt(CON_D, k), nt(CON_L, k), nt(INK, k * 0.5)
        ys = [CREST + i * (FOOT - CREST) / 21 for i in range(22)]
        body = [(edge_x(y, -1), y) for y in ys] + [(edge_x(y, 1), y) for y in reversed(ys)]
        d.rectangle([BL - 24, FOOT - 6, BR + 24, 1232], fill=cd)                  # the footing, so no sky shows under the dam
        d.polygon(body, fill=c)
        def bow(x, y): return y + 26 * (1 - ((x - 540) / 420) ** 2) * clamp((y - CREST) / 200)      # the arch: courses curve
        n = 21
        for i in range(1, n):                                                # the stepped downstream face
            y = CREST + 26 + i * (FOOT - CREST - 26) / n
            xs = list(range(int(edge_x(y, -1)), int(edge_x(y, 1)), 16))
            if len(xs) < 2: continue
            pts = [(x, bow(x, y)) for x in xs]
            d.line([(x, yy + 5) for x, yy in pts], fill=cl, width=5)
            d.line(pts, fill=cd, width=6)
        shade = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(shade)
        for i in range(16):
            ds.rectangle([560 + i * 26, 0, 560 + (i + 1) * 26, H], fill=(20, 20, 40, 6 + i * 6))
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(body, fill=255)
        L.paste(Image.alpha_composite(L, shade), (0, 0), m)
        r = random.Random(4); d = ImageDraw.Draw(L)
        for _ in range(16):                                                  # damp streaks
            x = r.uniform(230, 860); y = r.uniform(CREST + 60, 820); q = r.uniform(50, 150)
            if edge_x(y + q, -1) + 10 < x < edge_x(y + q, 1) - 10:
                d.line([(x, y), (x + 3, y + q)], fill=mix(c, cd, 0.7), width=int(r.uniform(4, 10)))
        for i in range(5):                                                   # the five outlet gates up the middle
            y = 640 + i * 96
            d.rectangle([522, y, 558, y + 34], fill=(26, 24, 30), outline=ik, width=4)
            d.line([(518, y + 38), (562, y + 38)], fill=cl, width=5)
        d.line(body + [body[0]], fill=ik, width=6)
        d.rectangle([LEFT - 10, CREST - 14, RIGHT + 10, CREST + 20], fill=cl, outline=ik, width=5)    # the crest walkway
        for x in range(LEFT, RIGHT, 56):
            d.rectangle([x, CREST - 34, x + 7, CREST - 14], fill=cd, outline=ik, width=1)
        d.line([(LEFT - 6, CREST - 33), (RIGHT + 6, CREST - 33)], fill=ik, width=4)
        return L
    return ST.cached(("dam", k), mk)


def _hills(k):
    def draw(img, d, w):
        o = PAD; ik = nt(INK, k * 0.5); r = random.Random(7)
        def slope(side, c, cd, cl, top):
            ys = [CREST + i * (FOOT - CREST) / 12 for i in range(13)]
            wob = [r.uniform(-10, 14) for _ in ys]
            if side < 0:
                face = [(edge_x(y, -1) + 12 + b + o, y) for y, b in zip(ys, wob)]
                pts = top + face + [(BL + o - 30, 1260), (0, 1260)]
            else:
                face = [(edge_x(y, 1) - 12 - b + o, y) for y, b in zip(ys, wob)]
                pts = top + face + [(BR + o + 30, 1260), (w, 1260)]
            d.polygon(pts, fill=nt(c, k)); d.line(top + face, fill=ik, width=6)
            for _ in range(46):                                              # slanting rock strata and gullies
                y = r.uniform(CREST + 40, 1230)
                e = edge_x(y, side) + o
                x = r.uniform(0, e - 60) if side < 0 else r.uniform(e + 60, w)
                q = r.uniform(40, 130)
                x2 = min(x + q, e - 14) if side < 0 else x + q
                d.line([(x, y), (x2, y + q * (0.5 if side < 0 else -0.55))], fill=nt(cd if r.random() < .6 else cl, k), width=int(r.uniform(4, 10)))
            for _ in range(38):                                              # chaparral bushes
                y = r.uniform(CREST + 60, 1230); e = edge_x(y, side) + o
                x = r.uniform(0, e - 70) if side < 0 else r.uniform(e + 70, w)
                s = r.uniform(12, 28)
                d.ellipse([x - s, y - s * .7, x + s, y + s * .6], fill=nt((70, 82, 48), k), outline=ik, width=3)
                d.ellipse([x - s * .7, y - s * .6, x + s * .2, y], fill=nt((104, 116, 66), k))
        slope(-1, RED_R, RED_D, RED_L, [(0, 470), (90, 500), (200, 520), (LEFT + o - 6, CREST - 4)])
        slope(1, GRY_R, GRY_D, GRY_L, [(w, 250), (w - 110, 330), (w - 190, 400), (w - 270, 500), (RIGHT + o + 6, CREST - 6)])
        d.polygon([(0, 440), (LEFT + o + 4, CREST - 14), (LEFT + o + 4, CREST + 26), (0, 486)], fill=nt(CON_L, k), outline=ik, width=5)   # wing dike
    return draw


def _far(k):
    def draw(img, d, w):
        for base, amp, c, sd in ((420, 80, (150, 140, 140), 1), (500, 60, (134, 118, 102), 2)):
            pts = [(x, base + amp * math.sin(x / 210 + sd * 2) + 24 * math.sin(x / 61 + sd)) for x in range(0, w + 30, 30)]
            d.polygon([(0, 1200)] + pts + [(w, 1200)], fill=nt(c, k)); d.line(pts, fill=nt((90, 80, 76), k), width=4)
    return draw


def _floor(k):
    def draw(img, d, w):
        r = random.Random(5)
        d.polygon([(0, 1236), (w * .3, 1206), (w * .7, 1206), (w, 1236), (w, H), (0, H)], fill=nt((164, 134, 98), k), outline=nt(INK, k * .5), width=5)
        d.polygon([(w * .47, 1208), (w * .53, 1208), (w * .60, H), (w * .30, H)], fill=nt((96, 128, 140), k), outline=nt((90, 72, 54), k), width=6)
        for i in range(12):
            y = 1240 + i * i * 4.6; d.line([(w * .47 - i * 14, y), (w * .50 - i * 6, y + 5)], fill=nt((170, 196, 200), k), width=4)
        for _ in range(60):
            x = r.uniform(0, w); y = r.uniform(1260, H); s = 6 + (y - 1240) / 24
            if w * .30 < x < w * .60: continue
            d.ellipse([x - s, y - s * .5, x + s, y + s * .5], fill=nt(r.choice([(134, 108, 80), (188, 160, 122)]), k), outline=nt((90, 72, 54), k), width=2)
    return draw


def canyon(mood, k=0.0, seed=1, dam=True, floor=True):
    lays = [(ST.sky(mood, seed, 0.4), 0.0), (lambda t: ST.clouds(t, mood, seed, y0=120, y1=420, n=6, speed=6), 0.1),
            (ST.layer(("far", k), _far(k), tex=0.1), 0.25)]
    if dam:
        def mk():
            L = Image.new("RGBA", (W + 2 * PAD, H), (0, 0, 0, 0)); L.alpha_composite(_dam_sprite(k), (PAD, 0)); return L
        lays.append((ST.cached(("damL", k), mk), 0.5))
    lays.append((ST.layer(("hills", k), _hills(k), tex=0.13), 0.5))
    if floor: lays.append((ST.layer(("floor", k), _floor(k), tex=0.12), 0.9))
    return ST.Set(lays, mood)


# ------------------------------------------------------------------ 0 hook: the dam lets go at night
CUT = [(700, 540), (724, 640), (690, 730), (716, 830), (676, 930), (700, 1040), (640, 1200)]    # jagged break line


def _chunks():
    """The east (right) half cut into falling blocks."""
    def mk():
        dam = _dam_sprite(0.45); out = []
        ys = [500, 660, 800, 950, 1200]; r = random.Random(3)
        def cx(y):
            for (x0, y0), (x1, y1) in zip(CUT, CUT[1:]):
                if y0 <= y <= y1: return lerp(x0, x1, (y - y0) / (y1 - y0))
            return CUT[0][0] if y < CUT[0][1] else CUT[-1][0]
        for i in range(4):
            y0, y1 = ys[i], ys[i + 1]; xm = (cx((y0 + y1) / 2) + edge_x((y0 + y1) / 2, 1)) / 2 + r.uniform(-20, 20)
            for a, b in ((0, 1), (1, 2)):
                xl0, xl1 = (cx(y0), cx(y1)) if a == 0 else (xm + 14, xm - 14)
                xr0, xr1 = (xm + 14, xm - 14) if a == 0 else (1010, 1010)
                m = Image.new("L", (W, H), 0)
                poly = [(xl0, y0), (xr0, y0 + 14), (xr1, y1 + 10), (xl1, y1)]
                ImageDraw.Draw(m).polygon(poly, fill=255)
                ch = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ch.paste(dam, (0, 0), m); ImageDraw.Draw(ch).line(poly + [poly[0]], fill=(0, 0, 0, 0), width=1)
                bb = ch.getbbox()
                if bb: out.append((ch.crop(bb), (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2, i, a))
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon([(0, 0), (CUT[0][0], 0)] + CUT + [(0, 1200)], fill=255)
        rest = Image.new("RGBA", (W, H), (0, 0, 0, 0)); rest.paste(dam, (0, 0), m)
        ImageDraw.Draw(rest).line(CUT, fill=(30, 28, 34, 255), width=9)
        return rest, out
    return ST.cached("chunks", mk)


NW = ((24, 54, 88), (54, 104, 146), (150, 196, 222))                            # flood water by night
NF = ((140, 164, 184), (206, 222, 234), (250, 252, 255))


def torrent(img, t, a, dy=0):
    """The lake pouring head-on through the gap: a falling sheet with streaks, foam boiling at its foot, and the wave
    front rolling down the canyon floor towards the viewer."""
    if a <= 0: return
    d = ImageDraw.Draw(img); g = ease(clamp(a / 0.8))
    top = CREST + 40; yb = lerp(top + 60, 1225, clamp(a / 0.35) ** 1.5); n = 14; L, R = [], []
    for i in range(n + 1):
        u = i / n; y = lerp(top, yb, u)
        L.append((lerp(722, 640 - 40 * g, u) + 9 * math.sin(t * 9 + i * 1.3), y + dy)); R.append((lerp(944, 790 + 80 * g, u) + 9 * math.sin(t * 8 + i * 1.7), y + dy))
    d.polygon(L + R[::-1], fill=NW[1], outline=INK, width=6)
    for k in range(15):
        u0 = (k + .5) / 15; ph = (t * 2.6 + k * .37) % 1
        for q in (ph, ph - .5):
            i0, i1 = int(clamp(q) * n), int(clamp(q + .3) * n)
            p = [(lerp(L[j][0], R[j][0], u0), L[j][1]) for j in range(i0, i1 + 1)]
            if len(p) > 1: d.line(p, fill=NW[2] if k % 3 else NW[0], width=9)
    if a > 0.28:
        f = clamp((a - 0.28) / 1.0); f = f ** 1.4; r = random.Random(11)
        yf = lerp(1240, 1780, f); half = lerp(130, 900, f); cx = lerp(730, 560, f); wall = lerp(40, 330, f)
        N = 22
        front = [(cx - half + 2 * half * i / N, yf - (yf - 1230) * .22 * (2 * i / N - 1) ** 2 + 10 * math.sin(t * 8 + i)) for i in range(N + 1)]
        crest = [(x, y - wall * (1 - .35 * (2 * i / N - 1) ** 2)) for i, (x, y) in enumerate(front)]
        d.polygon([(620, 1215), (870, 1215)] + crest[::-1], fill=mix(NW[1], NW[2], .25), outline=INK, width=5)     # the flood's surface
        for k in range(16):
            u = r.random(); ph = (t * 1.3 + r.random()) % 1; i = int(u * N); x = lerp(620 + 250 * u, crest[i][0], ph); y = lerp(1215, crest[i][1], ph)
            d.line([(x, y), (lerp(620 + 250 * u, crest[i][0], min(1, ph + .12)), lerp(1215, crest[i][1], min(1, ph + .12)))], fill=NW[2] if k % 2 else NW[1], width=int(4 + 8 * ph))
        d.polygon(crest + front[::-1], fill=NW[0], outline=INK, width=6)                                         # the wall of water
        for i in range(1, N):
            x, y = crest[i]; x2, y2 = front[i]; q = (t * 2 + i * .37) % 1
            d.line([(lerp(x, x2, q * .6), lerp(y, y2, q * .6)), (lerp(x, x2, q * .6 + .35), lerp(y, y2, q * .6 + .35))], fill=NW[1] if i % 2 else NW[2], width=int(5 + 9 * f))
        FX.toon_cloud(img, [(x, y, lerp(16, 62, f) * (.8 + .4 * r.random()) * (1 + .1 * math.sin(t * 11 + i * 2))) for i, (x, y) in enumerate(crest)], NF, outline=5)
        FX.toon_cloud(img, [(x, y, lerp(10, 34, f) * (.8 + .4 * r.random()) * (1 + .1 * math.sin(t * 13 + i * 3))) for i, (x, y) in enumerate(front)], NF, outline=5)
        d = ImageDraw.Draw(img)
        for k in range(26):
            ph = (t * 1.7 + r.random()) % 1; i = r.randrange(N); x, y = crest[i]; y -= (40 + 190 * f) * math.sin(ph * math.pi) * r.uniform(.5, 1); z = r.uniform(4, 9) * (1 + f)
            d.ellipse([x - z, y - z, x + z, y + z], fill=NF[1], outline=NW[0], width=2)
    FX.toon_cloud(img, [(600 + 44 * k, 1214 + dy + 9 * math.sin(t * 9 + k), 34 + 26 * g + 8 * math.sin(t * 12 + k * 2)) for k in range(7)], NF, alpha=clamp((a - .2) / .1), outline=5)


T_GO = 0.75
def s_hook(t, D):
    k = 0.45; s = canyon("night", k, 2, dam=False)
    a = t - T_GO; o = pan(t, D, "push", 1, .5)[1]
    img = s.render(t, D, move="push")
    rest, ch = _chunks()
    trem = 3 * math.sin(t * 55) * clamp(t / 0.5) if a < 0 else 0
    if a < 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ST._paste(lay, _dam_sprite(k), int(trem), int(o))
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(LEFT - 10, 500)] + [(edge_x(y, -1), y + o) for y in range(CREST, FOOT + 1, 30)] + [(edge_x(y, 1), y + o) for y in range(FOOT, CREST - 1, -30)] + [(RIGHT + 10, 500)], fill=255)
        img.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", (W, H), 0), m))
        dr = ImageDraw.Draw(img); g = .35 + .65 * clamp(t / .6); m = max(2, int(len(CUT) * g))          # the break line opens, water jets out
        dr.line([(x + trem, y + o) for x, y in CUT[:m]], fill=(16, 14, 20), width=int(6 + 8 * g))
        for x, y in CUT[1:m]:
            for q in range(8):
                ph = (t * 2.6 + q / 8) % 1; X = x + 10 + ph * 90; Y = y + o + ph * ph * 230; z = 7 + 11 * ph
                dr.ellipse([X - z, Y - z, X + z, Y + z], fill=NF[1], outline=NW[1], width=3)
    else:
        torrent(img, t, a, o)
        ST._paste(img, rest, 0, int(o))
        for im, cx, cy, i, side in ch:
            u = max(0, a - 0.05 * i - 0.07 * side); vx = (30 if side else -20) * (1 + .3 * i)
            y = cy + o + 900 * u * u + 60 * u; x = cx + vx * u
            if y > 1240: continue
            ST._paste(img, im.rotate((-40 if side else 34) * u, resample=Image.BICUBIC, expand=True), int(x - im.width / 2), int(y - im.height / 2))
        FX.debris(img, 830, 760 + o, a, n=26, s=1.1, ground=1260, kind="concrete", seed=5)
    img = FX.impact_frame(img, a, 800, 800)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 0b the wave takes a power station
T_STA = 1.35
def _station(L):
    d = ImageDraw.Draw(L); c = nt((190, 180, 160), .35); cd = nt((140, 132, 120), .35)
    d.rectangle([520, 840, 960, 1240], fill=c, outline=INK, width=7); d.rectangle([820, 840, 960, 1240], fill=cd, outline=INK, width=5)
    d.rectangle([500, 810, 980, 850], fill=nt(CON_L, .35), outline=INK, width=6)
    for x in (560, 660, 760, 870):
        d.rounded_rectangle([x, 920, x + 60, 1110], radius=28, fill=(255, 214, 130), outline=INK, width=6); d.line([(x + 30, 924), (x + 30, 1108)], fill=(120, 84, 50), width=5); d.line([(x + 2, 1010), (x + 58, 1010)], fill=(120, 84, 50), width=5)
    for x in (600, 740, 880): d.rectangle([x - 8, 740, x + 8, 812], fill=(90, 96, 110), outline=INK, width=4); d.ellipse([x - 20, 716, x + 20, 748], fill=(150, 96, 76), outline=INK, width=4)
    d.line([(600, 730), (740, 744), (880, 730), (1090, 690)], fill=INK, width=6)


def s_wave(t, D):
    s = canyon("night", .45, 4, dam=False); img = s.render(t, D, move="pan_right", amount=.5)
    if t < T_STA + .1:                                                             # after that the flood has taken it
        ST.stamp(img, "station", _station)
        for x in (590, 690, 790, 900): SV.glow(img, x, 1010, 120, (255, 200, 110), .5); SV.emit_circle(x, 1010, 30)
    fx = lerp(-60, 1500, clamp(t / (D + .2)) ** .9); hh = lerp(560, 720, clamp(t / 1.2))
    d = ImageDraw.Draw(img)
    FX.flood_wave(img, fx, 1262, hh, t, s=1.2, col=NW, foam=NF, seed=5, length=2100)
    for k, (bx, by, q) in enumerate(((330, 760, 74), (610, 930, 56), (820, 800, 50))):                        # blocks of the dam in the flood
        x = fx - bx; y = by + 24 * math.sin(t * 5 + k * 2); c = [(math.cos(j * 1.05 + t * 2 + k) * q * (1 + .2 * (j % 2)), math.sin(j * 1.05 + t * 2 + k) * q * .85) for j in range(6)]
        d.polygon([(x + p, y + r_) for p, r_ in c], fill=nt(CON, .3), outline=INK, width=6)
    a = t - T_STA
    if a > 0:
        r = random.Random(4); g = 1 - math.exp(-a * 5)                                  # foam thrown up over the building
        bl = []
        for i in range(24):
            an = r.uniform(-2.9, -.25); sp = r.uniform(120, 520); bl.append((720 + math.cos(an) * sp * g, 930 + math.sin(an) * sp * g + 420 * a * a, r.uniform(34, 80) * (.5 + .5 * g) * clamp(1.5 - a)))
        FX.toon_cloud(img, bl, NF, outline=6); d = ImageDraw.Draw(img)
        for i in range(40):
            an = r.uniform(-2.8, -.3); sp = r.uniform(400, 1000); X = 720 + math.cos(an) * sp * a * 1.2; Y = 900 + math.sin(an) * sp * a * 1.3 + 700 * a * a; z = r.uniform(5, 14)
            d.ellipse([X - z, Y - z, X + z, Y + z], fill=NF[1], outline=NW[1], width=2)
        FX.debris(img, 700, 860, a, n=24, s=1.1, ground=1260, kind="concrete", seed=9)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 1 stakes: 12 billion gallons
def s_stakes(t, D):
    s = canyon("day", 0.0, 3); mv = "pan_right"
    img = s.render(t, D, move=mv, amount=.5)
    dx, _ = pan(t, D, mv, .5, .5)
    ST.god_rays(img, (120, 160), (760, 1200), (255, 236, 190), n=5, a=26, t=t)
    ST.crowd(img, 380 + dx, 640 + dx, CREST - 12, 5, 66, seed=5, t=t, col=(40, 36, 40), rim=(255, 230, 180), rows=1)     # people on the crest: the scale
    d = ImageDraw.Draw(img)
    for i in range(16):                                                              # water from an outlet gate
        ph = (t * 1.6 + i / 16) % 1; X = 540 + dx + 60 * ph; Y = 1050 + 190 * ph * ph; z = 7 + 12 * ph
        d.ellipse([X - z, Y - z, X + z, Y + z], fill=(226, 238, 246), outline=(110, 150, 176), width=3)
    SV.keep_box([150, 690, 930, 960], 20)
    v = SV.count_to(t, .35, 1.1, 12e9)
    SV.counter(img, 540, 800, v, label="GALLONS OF WATER", size=104)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 2 cracks: workers plug the gaps, the lake rises
def _face(img, d, w):
    d.rectangle([0, 470, w, H], fill=CON)
    for i in range(16):
        y = 540 + i * 92
        d.rectangle([0, y, w, y + 16], fill=CON_D); d.rectangle([0, y + 16, w, y + 26], fill=CON_L)
        for x in range(60 + (i % 2) * 130, w, 260): d.line([(x, y + 26), (x, y + 92)], fill=mix(CON, CON_D, .6), width=4)
    r = random.Random(6)
    for _ in range(40):
        x = r.uniform(0, w); y = r.uniform(560, 1700); d.line([(x, y), (x + 2, y + r.uniform(40, 150))], fill=mix(CON, CON_D, .5), width=int(r.uniform(5, 14)))
    d.rectangle([0, 440, w, 486], fill=CON_L, outline=INK, width=6)
    for x in range(0, w, 90): d.rectangle([x, 380, x + 12, 442], fill=CON_D, outline=INK, width=3)
    d.rectangle([0, 370, w, 384], fill=CON_L, outline=INK, width=4)


def crack(d, pts, g, wd):
    n = clamp(g) * (len(pts) - 1); k = int(n)
    p = list(pts[:k + 1])
    if k < len(pts) - 1: p.append((lerp(pts[k][0], pts[k + 1][0], n - k), lerp(pts[k][1], pts[k + 1][1], n - k)))
    if len(p) < 2: return
    d.line([(x + 5, y + 3) for x, y in p], fill=CON_L, width=wd, joint="curve")
    d.line(p, fill=(26, 22, 24), width=wd, joint="curve")


CR1 = [(400, 486), (420, 580), (388, 660), (416, 760), (396, 860), (424, 960), (402, 1080), (420, 1190)]
CR2 = [(700, 486), (680, 570), (712, 660), (690, 770), (716, 850), (694, 940)]


def s_cracks(t, D):
    s = ST.Set([(ST.sky("day", 4, .4), 0), (lambda q: ST.clouds(q, "day", 4, y0=120, y1=380, n=5), .1), (ST.layer("face", _face, tex=.13), .6)], "day")
    img = s.render(t, D, move="push"); _, dy = pan(t, D, "push", 1, .6)
    d = ImageDraw.Draw(img); T_PLUG = 2.25
    crack(d, [(x, y + dy) for x, y in CR1], (t + .25) / 1.3, 15); crack(d, [(x, y + dy) for x, y in CR2], (t - .1) / 1.3, 13)
    crack(d, [(x, y + dy) for x, y in [(388, 660), (330, 720), (300, 800), (250, 850)]], (t - .6) / .7, 8)
    g = clamp((t - T_PLUG) / 2.2)                                                     # tarred rope packed in from the bottom up
    for P in (CR1, CR2):
        q = [(x, y + dy) for x, y in P if y > lerp(P[-1][1], P[0][1], g)]
        if len(q) > 1:
            d.line(q, fill=INK, width=24, joint="curve"); d.line(q, fill=(150, 112, 66), width=15, joint="curve")
            for (x0, y0), (x1, y1) in zip(q, q[1:]):
                for j in range(5):
                    X = lerp(x0, x1, j / 5); Y = lerp(y0, y1, j / 5); d.line([(X - 6, Y), (X + 6, Y - 8)], fill=(92, 64, 36), width=3)
    sw = 3 * math.sin(t * 1.3)
    for x in (150, 610, 940): d.line([(x, 400), (x + sw, 1160)], fill=INK, width=9); d.line([(x, 400), (x + sw, 1160)], fill=(196, 160, 104), width=4)
    d.rectangle([110 + sw, 1150, 980 + sw, 1184], fill=(150, 108, 64), outline=INK, width=6)
    d.line([(116 + sw, 1160), (974 + sw, 1160)], fill=(190, 146, 94), width=4)
    d.rounded_rectangle([462 + sw, 1086, 530 + sw, 1150], radius=8, fill=(90, 92, 98), outline=INK, width=5)     # bucket of oakum
    d.arc([462 + sw, 1050, 530 + sw, 1120], 180, 360, fill=INK, width=4); d.ellipse([466 + sw, 1070, 526 + sw, 1100], fill=(150, 112, 66), outline=INK, width=4)
    p1 = ST.act(t, [(0, "stand"), (.8, "point"), (T_PLUG, "reach")]); p2 = ST.act(t, [(0, "hands_head"), (1.3, "stand"), (T_PLUG + .2, "reach")])
    ex = lambda q: "worried" if t < T_PLUG else "neutral"
    ST.person(img, 262 + sw, 1152, 400, ST.look("worker", seed=3, vest=False, head="cap", head_col=(110, 90, 66), shirt=(170, 150, 120)), pose=p1, facing=1, t=t, light=(255, 240, 200), expression=ex(0))
    ST.person(img, 838 + sw, 1152, 400, ST.look("worker", seed=8, vest=False, head="cap", head_col=(70, 74, 86), shirt=(96, 116, 140)), pose=p2, facing=-1, t=t, light=(255, 240, 200), expression=ex(1))
    if t < 2.2: lab(img, 540, 366, "CRACKS IN THE CONCRETE", 50, SV.RED, t, .2)
    else: lab(img, 540, 366, "PLUGGED WITH OAKUM ROPE", 50, INK, t, T_PLUG)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 3 leak: the west abutment, muddy water
def _abut(img, d, w):
    o = PAD
    d.polygon([(0, 330), (260, 400), (640, 470), (800, 500), (890, 600), (1010, 860), (1105, 1130), (1170, 1300), (0, 1300)], fill=RED_R, outline=INK, width=7)
    r = random.Random(9)
    for _ in range(60):
        x = r.uniform(0, 780); y = r.uniform(480, 1220)
        if y < 380 + x * .62: continue
        q = r.uniform(40, 140); d.line([(x, y), (x + q * .8, y + q * .42)], fill=r.choice([RED_D, RED_D, RED_L]), width=int(r.uniform(5, 12)))
    for _ in range(16):
        x = r.uniform(0, 640); y = 480 + x * .75 + r.uniform(20, 260); s = r.uniform(18, 36)
        if y > 1200: continue
        d.ellipse([x - s, y - s * .7, x + s, y + s * .6], fill=(70, 82, 48), outline=INK, width=4); d.ellipse([x - s * .7, y - s * .6, x + s * .2, y], fill=(104, 116, 66))


def _damside(img, d, w):
    pts = [(850, 440), (w, 440), (w, 1300), (1190, 1300), (1130, 1130), (1040, 860), (930, 600)]
    d.polygon(pts, fill=CON)
    for i in range(12):
        y = 500 + i * 66; x0 = 880 + (y - 440) * .38
        d.rectangle([x0, y, w, y + 12], fill=CON_D); d.rectangle([x0, y + 12, w, y + 20], fill=CON_L)
    d.line([pts[0], pts[-1 - 0]], fill=INK, width=7); d.line([(930, 600), (1040, 860), (1130, 1130), (1190, 1300)], fill=INK, width=8)
    d.rectangle([830, 408, w, 452], fill=CON_L, outline=INK, width=6)


def _dirt(img, d, w):
    r = random.Random(2)
    d.polygon([(0, 1226), (w * .5, 1204), (w, 1226), (w, H), (0, H)], fill=(170, 128, 92), outline=INK, width=6)
    for _ in range(70):
        x = r.uniform(0, w); y = r.uniform(1250, H); s = 6 + (y - 1240) / 26
        d.ellipse([x - s, y - s * .5, x + s, y + s * .5], fill=r.choice([(140, 100, 72), (196, 156, 116)]), outline=(100, 72, 52), width=2)


def abutment(mood):
    return ST.Set([(ST.sky(mood, 5, .4), 0), (lambda q: ST.clouds(q, mood, 5, y0=120, y1=360, n=5), .1), (ST.layer(("far", 0.0), _far(0.0), tex=.1), .2),
                   (ST.layer("damside", _damside, tex=.12), .5), (ST.layer("abut", _abut, tex=.14), .5), (ST.layer("dirt", _dirt, tex=.12), .9)], mood)


def leak(img, t, x0, y0, g, mud, dx=0):
    """Water bursting from the joint and streaming down the slope to the ground."""
    if g <= 0: return
    c = [mix(a, b, mud) for a, b in zip(((60, 110, 140), (120, 176, 200), (214, 236, 244)), MUD)]
    d = ImageDraw.Draw(img); n = 18; L, R = [], []; reach = clamp(g)
    for i in range(n + 1):
        u = i / n * reach; x = x0 + dx - 40 * math.sin(u * 2.6) - 90 * u * u; y = y0 + (1290 - y0) * u ** 1.15; wd = 20 + 80 * u + 5 * math.sin(t * 9 - i * 1.4)
        L.append((x - wd, y)); R.append((x + wd * .8, y))
    d.polygon(L + R[::-1], fill=c[1], outline=INK, width=6)
    for k in range(7):
        ph = (t * 1.5 + k * .31) % 1; i0 = int(ph * n * .75); i1 = min(n, i0 + 4); u = (k + .5) / 7
        d.line([(lerp(L[j][0], R[j][0], u), L[j][1]) for j in range(i0, i1 + 1)], fill=c[2] if k % 2 else c[0], width=8)
    r = random.Random(4)
    for k in range(16):                                                                # the spurting jet at the source
        ph = (t * 2.1 + k / 16) % 1; sp = r.uniform(.6, 1.2)
        X = x0 + dx - 130 * ph * sp; Y = y0 - 50 * ph * sp + 190 * ph * ph; z = 7 + 13 * ph
        d.ellipse([X - z, Y - z, X + z, Y + z], fill=c[2], outline=c[0], width=3)
    if reach >= 1:
        FX.toon_cloud(img, [(x0 + dx - 110 + (k - 3) * 38, 1286 + 8 * math.sin(t * 8 + k), 26 + 7 * math.sin(t * 10 + k * 2)) for k in range(7)], (c[0], mix(c[1], c[2], .5), c[2]), outline=5)


def s_leak(t, D):
    s = abutment("dawn"); mv = "pan_left"; img = s.render(t, D, move=mv, amount=.45); dx, _ = pan(t, D, mv, .45, .5)
    leak(img, t, 752, 780, .25 + t / 1.0, .15, dx)
    ST.god_rays(img, (1000, 200), (300, 1200), (255, 220, 170), n=5, a=30, t=t)
    x, tr = ST.walk_x(min(t, 1.7), 0, 60, 145, 400)
    pose = "walk" if t < 1.45 else ST.act(t, [(0, "stand"), (1.7, "point")])
    x, tr = ST.walk_x(min(t, 1.45), 0, -60, 350, 400)
    ST.person(img, x, 1240, 410, ST.look("civilian", seed=6, head="hat", shirt=(120, 110, 90), hair_style="short"), pose=pose, facing=1, t=t, travel=tr if t < 1.45 else None, silhouette=True, rim=(255, 200, 140))
    lab(img, 540, 366, "MARCH 12 · MORNING", 54, INK, t, .3)
    if t > 1.9: SV.callout(img, 740 + dx, 790, 480, 560, "NEW LEAK", clamp((t - 1.9) / .3))
    return ST.grade(img, "dawn")


# ------------------------------------------------------------------ 4 mud: cutaway: water pushing through the rock
def _cut_out(L):
    pass


DAMP = [(470, 520), (540, 520), (560, 640), (610, 760), (680, 880), (760, 1000), (820, 1100), (470, 1100)]


def _rock(L, soft):
    d = ImageDraw.Draw(L); r = random.Random(3)
    d.polygon([(0, 1090), (470, 1100), (820, 1100), (1080, 1090), (1080, H), (0, H)], fill=RED_R, outline=INK, width=7)
    for _ in range(70):
        x = r.uniform(0, W); y = r.uniform(1120, 1800); s = r.uniform(10, 26)
        d.ellipse([x - s, y - s * .7, x + s, y + s * .7], fill=r.choice([RED_D, RED_L, (176, 120, 88)]), outline=(90, 54, 42), width=3)


def s_mud(t, D):
    s = ST.Set([(ST.sky("day", 6, .4), 0), (lambda q: ST.clouds(q, "day", 6, y0=120, y1=420, n=5), .1), (ST.layer(("far", 0.0), _far(0.0), tex=.1), .3)], "day")
    img = s.render(t, D, move="pan_right", amount=.4); d = ImageDraw.Draw(img)
    wy = 570                                                                           # the lake (left), full to the brim
    pts = [(x, wy + 6 * math.sin(x / 40 + t * 3)) for x in range(0, 500, 20)]
    d.polygon([(0, 1100)] + pts + [(480, 1100)], fill=(52, 116, 160))
    d.polygon([(0, 1100), (0, 820), (480, 820), (480, 1100)], fill=(36, 88, 132)); d.line(pts, fill=(200, 232, 244), width=8)
    ST.stamp(img, "rock4", lambda L: _rock(L, 0))
    def dm(L):
        q = ImageDraw.Draw(L); q.polygon(DAMP, fill=CON, outline=INK, width=8)
        m = Image.new("L", L.size, 0); ImageDraw.Draw(m).polygon(DAMP, fill=255); h = Image.new("RGBA", L.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(h)
        for k in range(-20, 60): hd.line([(k * 34, 500), (k * 34 + 620, 1120)], fill=CON_D + (255,), width=5)
        L.paste(h, (0, 0), Image.composite(h.getchannel("A"), Image.new("L", L.size, 0), m)); q.line(DAMP + [DAMP[0]], fill=INK, width=8)
        q.rectangle([456, 500, 556, 526], fill=CON_L, outline=INK, width=5)
    ST.stamp(img, "dam4", dm)
    # pressure arrows and the seep channel under the dam, widening as grains wash out
    g = ease(clamp((t - .2) / 2.6)); wd = 14 + 46 * g
    P = [(330, 1096), (400, 1160), (520, 1196), (660, 1200), (790, 1168), (880, 1088)]
    d = ImageDraw.Draw(img); d.line(P, fill=INK, width=int(wd + 12), joint="curve"); d.line(P, fill=mix((70, 130, 160), MUD[1], g), width=int(wd), joint="curve")
    def at(u):
        n = u * (len(P) - 1); k = min(len(P) - 2, int(n)); return lerp(P[k][0], P[k + 1][0], n - k), lerp(P[k][1], P[k + 1][1], n - k)
    r = random.Random(8)
    for k in range(46):                                                                 # grains of rock carried along
        u = (t * .55 + r.random()) % 1; x, y = at(u); y += (r.random() - .5) * wd * .8; z = r.uniform(4, 9)
        d.ellipse([x - z, y - z, x + z, y + z], fill=mix((190, 220, 232), MUD[2], clamp(u * 1.4)), outline=MUD[0], width=2)
    for k in range(3):
        y = 760 + k * 100; q = 30 * ((t * 1.4 + k * .3) % 1); x = 250 + q
        d.polygon([(x, y - 14), (x + 90, y - 14), (x + 90, y - 34), (x + 150, y), (x + 90, y + 34), (x + 90, y + 14), (x, y + 14)], fill=(210, 238, 250), outline=INK, width=5)
    for k in range(20):                                                                 # muddy fountain on the dry side
        ph = (t * 1.7 + k / 20) % 1; a = (k % 5 - 1) * 26; X = 880 + a * ph + 60 * ph; Y = 1088 - 210 * ph + 330 * ph * ph; z = 8 + 12 * ph
        d.ellipse([X - z, Y - z, X + z, Y + z], fill=MUD[2] if k % 2 else MUD[1], outline=MUD[0], width=3)
    if t < 1.75: lab(img, 540, 366, "MUDDY WATER", 60, SV.RED, t, .15)
    else:
        img = SV.freeze(img, clamp((t - 1.75) / .25) * .45)
        SV.callout(img, 640, 1200, 300, 940, "ROCK WASHING OUT", clamp((t - 1.85) / .35))
        lab(img, 540, 366, "WHAT MUDDY WATER CAN MEAN", 48, SV.RED, t, 1.8)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 5 engineer: a car, a look, "no danger"
def _car_body(L):
    d = ImageDraw.Draw(L); x, y = 540, 1220                                             # a 1920s open-sided saloon, 520 px long
    d.polygon([(x - 250, y - 70), (x - 250, y - 150), (x + 110, y - 150), (x + 250, y - 136), (x + 262, y - 70)], fill=(44, 58, 74), outline=INK, width=6)
    d.rounded_rectangle([x - 240, y - 280, x + 80, y - 146], radius=22, fill=(34, 44, 58), outline=INK, width=6)
    for a in (-216, -112, -8): d.rounded_rectangle([x + a, y - 258, x + a + 82, y - 162], radius=8, fill=(176, 204, 214), outline=INK, width=5)
    d.rectangle([x - 252, y - 296, x + 104, y - 274], fill=(28, 30, 36), outline=INK, width=5)
    d.line([(x + 122, y - 140), (x + 240, y - 128)], fill=(98, 118, 140), width=6)
    for k in range(5): d.line([(x + 140 + k * 18, y - 122), (x + 140 + k * 18, y - 86)], fill=(24, 32, 42), width=5)
    d.rectangle([x - 262, y - 76, x + 280, y - 58], fill=(24, 26, 32), outline=INK, width=4)
    d.arc([x - 240, y - 120, x - 90, y + 30], 180, 360, fill=INK, width=20); d.arc([x + 90, y - 120, x + 240, y + 30], 180, 360, fill=INK, width=20)
    d.ellipse([x + 244, y - 132, x + 280, y - 92], fill=(244, 232, 180), outline=INK, width=5)


def car(img, x, t, roll, facing=1):
    spr, sx, sy = ST.sprite("car", _car_body)
    b = 2 * math.sin(t * 22) if roll else 0; ST.contact_shadow(img, x, 1224, 280, 150)
    if facing < 0: spr = spr.transpose(Image.FLIP_LEFT_RIGHT); sx = 1080 - sx - spr.width
    ST._paste(img, spr, int(x - 540 + sx), int(sy + b)); d = ImageDraw.Draw(img)
    for a in (-165, 165):
        cx, cy = x + a, 1176; d.ellipse([cx - 50, cy - 50, cx + 50, cy + 50], fill=(30, 28, 30), outline=INK, width=4); d.ellipse([cx - 34, cy - 34, cx + 34, cy + 34], fill=(196, 170, 120), outline=INK, width=4)
        for k in range(6):
            q = x / 50 + k * math.pi / 6; d.line([(cx - 32 * math.cos(q), cy - 32 * math.sin(q)), (cx + 32 * math.cos(q), cy + 32 * math.sin(q))], fill=(70, 54, 40), width=5)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=INK)
    return b


def s_engineer(t, D):
    s = canyon("day", 0.0, 7); img = s.render(t, D, move="pan_left", amount=.3)
    cx = lerp(-360, 310, 1 - (1 - clamp(t / 1.0)) ** 2)
    if t < 1.3: FX.toon_cloud(img, [(cx - 300 - k * 46, 1206 - 8 * k, 20 + 11 * k * clamp(1.3 - t)) for k in range(5)], FX.TONES["dust"], alpha=clamp((1.3 - t) / .6) * .8, outline=4)
    E = ST.look("official", seed=2, shirt=(84, 74, 64), trousers=(70, 62, 54), head_col=(92, 78, 60), moustache=True, coat=False)
    x, tr = ST.walk_x(clamp(t, 0, 1.75), 1.0, 500, 330, 430)                      # steps out from behind the car and walks to the dam
    walking = 1.0 < t < 1.75
    if t > 1.0:
        ST.person(img, x, 1232, 430, E, pose="walk" if walking else ST.act(t, [(0, "stand"), (1.75, "point"), (2.5, "arms_crossed")]), facing=1, t=t, travel=tr if walking else None,
                  light=(255, 240, 200), expression="worried" if t < 2.2 else "neutral")
    car(img, cx, t, t < 1.0)
    lab(img, 540, 400, 'NO DANGER FOUND', 72, (40, 120, 70), t, 2.15)
    return ST.grade(img, "day")


def s_home(t, D):
    s = canyon("day", 0.0, 9, dam=False); img = s.render(t, D, move="pan_right", amount=.6)
    cx = 120 + 620 * t; car(img, cx, t, True)
    FX.toon_cloud(img, [(cx - 290 - k * 34 + 14 * math.sin(k * 4.1), 1206 - (9 * k + 16 * abs(math.sin(k * 2.3 + t * 3))), 18 + 15 * abs(math.sin(k * 1.7 + 1)) + 1.6 * k) for k in range(13)], FX.TONES["dust"], alpha=.9, outline=4)
    lab(img, 540, 400, "BACK TO LOS ANGELES", 60, INK, t, .05)
    return ST.grade(img, "day")


# ------------------------------------------------------------------ 6 keeper: the cottage under the dam at dusk
def _cottage(L):
    d = ImageDraw.Draw(L); c = nt((178, 160, 130), .4); k = .4
    d.rectangle([80, 970, 560, 1226], fill=c, outline=INK, width=7); d.rectangle([420, 970, 560, 1226], fill=nt((140, 124, 100), k), outline=INK, width=5)
    for i in range(8): d.line([(84, 996 + i * 28), (556, 996 + i * 28)], fill=nt((140, 124, 100), k), width=3)
    d.polygon([(40, 980), (150, 830), (500, 830), (600, 980)], fill=nt((116, 66, 52), .35), outline=INK, width=7)
    for i in range(5): d.line([(60 + i * 20, 956 - i * 27), (584 - i * 18, 956 - i * 27)], fill=nt((84, 46, 40), .35), width=4)
    d.rectangle([420, 780, 470, 880], fill=nt((150, 110, 90), k), outline=INK, width=5)
    for x in (130, 440): d.rectangle([x, 1040, x + 84, 1140], fill=(255, 214, 130), outline=INK, width=6); d.line([(x + 42, 1040), (x + 42, 1140)], fill=(120, 84, 50), width=5); d.line([(x, 1090), (x + 84, 1090)], fill=(120, 84, 50), width=5)
    d.rectangle([280, 1050, 366, 1226], fill=(88, 56, 40), outline=INK, width=6); d.ellipse([346, 1136, 358, 1148], fill=(220, 190, 110))
    d.rectangle([60, 1214, 600, 1236], fill=nt((120, 90, 62), k), outline=INK, width=5)


def s_keeper(t, D):
    s = canyon("night", .45, 4); mv = "push"; img = s.render(t, D, move=mv)
    _, dy = pan(t, D, mv, 1, .9)
    ST.stamp(img, "cottage", _cottage, 0, dy)
    for x in (172, 482): SV.glow(img, x, 1090 + dy, 150, (255, 200, 110), .55); SV.emit_circle(x, 1090 + dy, 40)
    ST.person(img, 760, 1256, 400, ST.look("civilian", seed=6, head="hat", shirt=(120, 110, 90), hair_style="short"), pose=ST.act(t, [(0, "stand"), (1.7, "point"), (3.0, "stand")]), facing=-1, t=t, silhouette=True, rim=(255, 206, 130))
    d = ImageDraw.Draw(img); lx, ly = 890, 1150; d.rectangle([lx - 11, ly + 28, lx + 11, 1258], fill=(84, 62, 46), outline=INK, width=5); d.rounded_rectangle([lx - 22, ly - 44, lx + 22, ly + 30], radius=8, fill=(255, 222, 140), outline=INK, width=5); d.arc([lx - 20, ly - 76, lx + 20, ly - 30], 180, 360, fill=INK, width=5)
    SV.glow(img, lx, ly, 190, (255, 200, 110), .6 + .05 * math.sin(t * 9)); SV.emit_circle(lx, ly, 26)
    lab(img, 540, 366, "1/4 MILE BELOW THE DAM", 56, SV.RED, t, 1.35)
    return ST.grade(img, "night")


# ------------------------------------------------------------------ 7 real photo insert, 8 twist: the other side
CLIP = None
def s_real(t, D):
    global CLIP
    if CLIP is None: CLIP = FT.load_photo("photos/insert.jpg" if os.path.exists("photos/insert.jpg") and os.path.getsize("photos/insert.jpg") else "photos/ph.png")
    return FT.real_insert(t, D, CLIP, INSERT_CREDIT, "THE REAL DAM")
INSERT_CREDIT = "Photo: Wikimedia Commons / public domain"


def s_twist(t, D):
    k = .3; s = canyon("dusk", k, 8); img = s.render(t, D, move="push"); _, o = pan(t, D, "push", 1, .5)
    leak(img, t, 262, 830 + o, 1.2, .5)
    g = ease(clamp((t - 1.25) / .5)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    zone = [(966, 520), (1080, 420), (1080, 1210), (700, 1210), (690, 1120), (780, 940), (880, 740)]
    pul = .5 + .5 * math.sin(t * 7)
    d.polygon([(x, y + o) for x, y in zone], fill=(220, 40, 30, int((90 + 60 * pul) * g)), outline=(255, 90, 60, int(255 * g)), width=9)
    for i in range(6):
        y = 640 + i * 95; d.line([(900 - i * 34, y + o), (1080, y - 90 + o)], fill=(255, 130, 90, int(200 * g)), width=6)
    img.alpha_composite(lay)
    # slipping: small stones roll off the east slope
    d = ImageDraw.Draw(img); r = random.Random(3)
    for i in range(12):
        ph = (t * .7 + r.random()) % 1; x0 = 1040 - 40 * r.random(); x = x0 - 300 * ph; y = 700 + 480 * ph + 60 * r.random() - 26 * abs(math.sin(ph * 14)); z = r.uniform(7, 15)
        if g > .3: d.polygon([(x - z, y), (x, y - z), (x + z, y - 2), (x + z * .5, y + z)], fill=GRY_L, outline=INK, width=3)
    SV.callout(img, 250, 850 + o, 260, 640, "THE LEAK", clamp((t + .05) / .2))
    SV.callout(img, 860, 860 + o, 760, 470, "THE REAL DANGER", clamp((t - 1.5) / .3), col=(255, 110, 80))
    return ST.grade(img, "dusk")


# ------------------------------------------------------------------ 9 end: 11:57 pm, the power line dies
T_OUT = 2.25
def _pylon(L):
    d = ImageDraw.Draw(L)
    for x, y0, h, s in ((880, 1250, 900, 1.0), (300, 1230, 560, .62)):
        w = 90 * s; top = y0 - h
        for a in (-1, 1): d.line([(x + a * w, y0), (x + a * 14 * s, top)], fill=INK, width=int(18 * s)); d.line([(x + a * w, y0), (x + a * 14 * s, top)], fill=(110, 116, 132), width=int(8 * s))
        for i in range(8):
            u, v = i / 8, (i + 1) / 8; f = lambda q: lerp(w, 14 * s, q)
            d.line([(x - f(u), y0 - h * u), (x + f(v), y0 - h * v)], fill=(80, 86, 104), width=int(7 * s)); d.line([(x + f(u), y0 - h * u), (x - f(v), y0 - h * v)], fill=(80, 86, 104), width=int(7 * s))
        for q in (.98, .84):
            y = y0 - h * q; d.line([(x - 170 * s, y), (x + 170 * s, y)], fill=INK, width=int(20 * s)); d.line([(x - 170 * s, y), (x + 170 * s, y)], fill=(120, 126, 142), width=int(9 * s))
            for a in (-160, 160): d.rectangle([x + a * s - 7 * s, y, x + a * s + 7 * s, y + 40 * s], fill=(170, 120, 90), outline=INK, width=3)


def s_end(t, D):
    k = .5; s = canyon("night", k, 9); img = s.render(t, D, move="push"); _, o = pan(t, D, "push", 1, .9)
    a = t - T_OUT; on = a < 0 and not (a > -.45 and int(t * 18) % 3 == 0)
    d = ImageDraw.Draw(img)
    def wire(x0, y0, x1, y1, sag, w):
        return [(lerp(x0, x1, i / 20), lerp(y0, y1, i / 20) + sag * 4 * (i / 20) * (1 - i / 20)) for i in range(21)]
    ws = [wire(720, 408, 194, 721, 70, 6), wire(1040, 408, 406, 721, 60, 6), wire(720, 534, 194, 800, 70, 6), wire(1040, 534, 1200, 500, 10, 6), wire(194, 721, -60, 800, 20, 5)]
    for w_ in ws:
        d.line([(x, y + o) for x, y in w_], fill=INK, width=9); d.line([(x, y + o) for x, y in w_], fill=(255, 214, 120) if on else (54, 58, 78), width=4)
    ST.stamp(img, "pylons", _pylon, 0, o)
    lamps = [(880, 1010), (300, 1080), (560, 1196), (470, 1204), (640, 1200)]
    for i, (x, y) in enumerate(lamps):
        d = ImageDraw.Draw(img); d.ellipse([x - 13, y - 13 + o, x + 13, y + 13 + o], fill=(255, 232, 160) if on else (50, 52, 66), outline=INK, width=4)
        if on: SV.glow(img, x, y + o, 130, (255, 206, 120), .8); SV.emit_circle(x, y + o, 16)
    if 0 <= a < .7: FX.sparks(img, 720, 420 + o, a, n=30, s=1.1)
    if a >= 0:
        img = Image.blend(img, Image.new("RGBA", (W, H), (4, 6, 16, 255)), .42 * clamp(a / .08))
    SV.stopped_clock(img, 540, 900, 190, 11, 57, cracked=False)
    SV.keep_box([350, 710, 730, 1090], 180)
    lab(img, 540, 1150, "11:57 PM", 60, SV.RED, t, .15)
    lab(img, 540, 380, "PART 2 TOMORROW", 84, SV.RED, t, T_OUT + .35)
    return ST.grade(img, "night")
