import random
"""studio.py: richer sets, lighting, characters, camera moves and gauges for Animated Facts (built 4 Dec 2026).

Goal: every shot should look as rich as the Piper Alpha benchmark: layered backgrounds with depth, lighting, texture,
big expressive characters, a subject that fills the frame, and real camera movement. Self-contained (PIL + numpy),
imports severity.py for glow/fonts. Frames are 1080x1920 RGBA, like every shot function s_xxx(t, D).

QUICK START (inside a shot function):
    import studio as ST
    s = ST.outdoor_set("steppe", mood="dawn", seed=3)            # or city_set, sea_set, space_set, interior_set
    img = s.render(t, D, move="pan_right")                        # parallax: far layers move less than near ones
    ST.contact_shadow(img, 540, 1250, 420)                        # ground shadow under the subject
    ... draw the subject BIG: centred, filling ~50-70% of the frame width, bottom edge around y 1150-1250 ...
    ST.person(img, 250, 1250, 330, ST.look("rescuer", seed=1), pose="run", t=t)
    ST.god_rays(img, (900, 300), (540, 1300), (255, 220, 170))
    img = ST.grade(img, "dawn")                                   # colour grade for the mood, last thing in the shot

COMPOSITION RULES (see the visual standard):
    - The subject of the shot fills 50-70% of the frame width and sits in y 500-1240.
    - CAPTION_ZONE (y 1250-1480) is kept clear of key action: put ground/grass/floor there, never the subject's face.
    - TITLE_ZONE (y 160-300) is for the banner. Keep the top 160 px and bottom 300 px free of anything important (TikTok UI).

PEOPLE: ST.person(img, x, feet_y, height, look, pose, expression, facing, t, walk) draws a big-head chibi with shading.
    look = ST.look(role, seed) -> dict (roles: worker, rescuer, doctor, soldier, scientist, cosmonaut, sailor, civilian,
    official, diver, miner, firefighter) or build your own dict. Poses: stand, point, wave, hands_head, run, walk,
    carry, kneel, salute, arms_crossed. Expressions: neutral, worried, shocked, sad, determined, relieved, focused.
    REAL named victims/perpetrators: ST.person(..., silhouette=True) only. Children: never shown.
    ST.crowd(img, x0, x1, feet_y, n, h, seed, t): a varied silhouette crowd.

CUSTOM SETS (any setting not covered above: seabed, mine tunnel, theatre, ship deck, bridge, dam, cave, train...):
    Build it to the same standard from cached layers, far to near, each wider than the frame for parallax:
        back = ST.layer("mine_back", lambda img, d, w: ...)      # far wall / sky / water colour (ST.vgrad helps)
        mid  = ST.layer("mine_mid", lambda img, d, w: ...)       # beams, rock faces, seats, girders
        near = ST.layer("mine_near", lambda img, d, w: ...)      # big dark framing shapes at the edges
        s = ST.Set([(back, 0.0), (mid, 0.4), (lambda t: animated_bit(t), 0.5), (near, 1.2)], "night")
    Animated parts (water, dust, flames) are a callable(t) layer or drawn on top per frame on small canvases.
    Same rules as ready-made sets: texture, shading, outlines, light sources with ST.god_rays / SV.glow, grade.

LIGHT ON PEOPLE: pass light=(r, g, b) (the scene's key-light colour) and light_side=-1/1 to ST.person for a rim light.

STATIC PROPS (render speed): ST.stamp(img, key, draw_fn, dx, dy) draws a prop that doesn't change shape ONCE and pastes it
    every frame (~2 ms instead of 50-150 ms). draw_fn(layer) draws in normal frame coordinates. Animated bits (flames,
    chutes, needles) are drawn on top each frame. Never blur, rotate or composite a full 1080x1920 layer per frame.

CAMERA / TRANSITIONS (frame level):
    ST.whip(img_prev, img_next, p, direction): motion-blurred whip-pan between two shots (use ~0.25 s around a cut).
    Set.render(..., move="push"|"pan_left"|"pan_right"|"rise"|"static") gives parallax depth inside a shot.

GAUGES (alternatives to SV.gauge, so videos don't all look the same):
    ST.digital_panel, ST.warning_panel, ST.level_tank, ST.thermometer, ST.geiger, ST.altimeter.
"""
import math, random
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops, ImageOps
import severity as SV
from severity import W, H, INK, F, BLACK, MED, glow, clamp, lerp, ease, mix

CAPTION_ZONE = (1250, 1480)
TITLE_ZONE = (160, 300)
_c = {}


def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]


# ---------------- textures & gradients ----------------
def vgrad(stops, w=W, h=H):
    """stops: [(pos 0..1, (r,g,b)), ...] top to bottom."""
    ys = np.linspace(0, 1, h)
    arr = np.zeros((h, w, 3), np.float32)
    ps = [s[0] for s in stops]
    for ch in range(3):
        col = np.interp(ys, ps, [s[1][ch] for s in stops])
        arr[:, :, ch] = col[:, None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")


def noise(w, h, scale=4, seed=0, octaves=3):
    """Smooth value noise 0..1 as float array."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(2, int(scale * (2 ** o)))
        g = rng.random((s + 1, int(s * w / h) + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255; tot += amp; amp *= 0.5
    return out / tot


def texture(layer, strength=0.12, seed=1, fine=True):
    """Multiply a layer by subtle noise (paint/paper texture) keeping alpha."""
    w, h = layer.size
    n = noise(w, h, 6, seed, 3)
    if fine: n = n * 0.6 + 0.4 * np.random.default_rng(seed + 7).random((h, w)).astype(np.float32)
    m = (1 - strength / 2 + strength * n)
    arr = np.asarray(layer, np.float32).copy()
    arr[:, :, :3] *= m[:, :, None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")


# ---------------- skies ----------------
SKIES = {
    "day": [(0, (70, 140, 220)), (0.55, (150, 200, 240)), (0.75, (215, 232, 245)), (1, (215, 232, 245))],
    "dawn": [(0, (40, 50, 100)), (0.35, (150, 110, 150)), (0.6, (250, 170, 120)), (0.72, (255, 215, 160)), (1, (255, 215, 160))],
    "dusk": [(0, (25, 30, 70)), (0.4, (120, 70, 110)), (0.62, (240, 120, 80)), (0.72, (255, 180, 110)), (1, (255, 180, 110))],
    "night": [(0, (6, 8, 22)), (0.6, (22, 30, 62)), (0.75, (40, 50, 86)), (1, (40, 50, 86))],
    "storm": [(0, (30, 34, 44)), (0.6, (80, 86, 98)), (0.75, (110, 114, 120)), (1, (110, 114, 120))],
    "overcast": [(0, (120, 130, 145)), (0.7, (190, 195, 200)), (1, (200, 204, 208))],
    "fire": [(0, (20, 8, 8)), (0.5, (90, 30, 16)), (0.72, (220, 100, 40)), (1, (255, 150, 60))],
}


def sky(mood="day", seed=1, horizon=0.72):
    def mk():
        st = [(p * horizon / 0.72 if p < 1 else 1, c) for p, c in SKIES[mood]]
        img = vgrad(st, W + 2 * PAD)
        if mood in ("night",):
            d = ImageDraw.Draw(img); r = random.Random(seed)
            for _ in range(320):
                x, y = r.randint(0, W), r.randint(0, int(H * horizon))
                b = r.randint(120, 255); s = r.choice((1, 1, 1, 2))
                d.ellipse([x, y, x + s, y + s], fill=(b, b, min(255, b + 20)))
            glow(img, 820, 330, 160, (200, 210, 255), 0.5)
            ImageDraw.Draw(img).ellipse([780, 290, 860, 370], fill=(236, 236, 225))
        if mood in ("dawn", "dusk"):
            sx = 300 if mood == "dawn" else 780
            glow(img, sx, int(H * horizon) - 40, 520, (255, 200, 140), 0.85)
            ImageDraw.Draw(img).ellipse([sx - 70, int(H * horizon) - 110, sx + 70, int(H * horizon) + 30], fill=(255, 236, 190))
        if mood == "day":
            glow(img, 860, 300, 300, (255, 250, 220), 0.6)
        return texture(img, 0.05, seed)
    return cached(("sky", mood, seed, horizon), mk)


CLOUD_COL = {"day": (255, 255, 255), "dawn": (255, 214, 196), "dusk": (255, 176, 150), "night": (58, 66, 96),
             "storm": (78, 82, 92), "overcast": (214, 217, 222), "fire": (70, 34, 28)}


def _cloud_sprite(col, w, seed):
    """A flat-shaded cartoon cloud: lit top, shaded underside, soft edge."""
    r = random.Random(seed); hgt = int(w * 0.5)
    lay = Image.new("RGBA", (w + 40, hgt + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    base = hgt * 0.78 + 20
    puffs = []
    for k in range(r.randint(4, 6)):
        cx = 20 + w * (0.2 + 0.6 * k / 5) + r.uniform(-10, 10); rr = w * r.uniform(0.14, 0.22) * (1.3 if 1 <= k <= 3 else 0.9)
        puffs.append((cx, base - rr * 0.75, rr))
    shade = mix(col, (40, 40, 70), 0.28)
    for cx, cy, rr in puffs: d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=shade + (235,))
    x_lo = min(p[0] for p in puffs); x_hi = max(p[0] for p in puffs); rmin = min(p[2] for p in puffs)
    d.rounded_rectangle([x_lo, base - rmin * 0.9, x_hi, base + rmin * 0.15], radius=int(rmin * 0.5), fill=shade + (235,))
    for cx, cy, rr in puffs: d.ellipse([cx - rr * 0.92, cy - rr * 1.02, cx + rr * 0.86, cy + rr * 0.6], fill=col + (245,))
    for cx, cy, rr in puffs[1:-1]: d.ellipse([cx - rr * 0.5, cy - rr * 0.85, cx + rr * 0.1, cy - rr * 0.35], fill=mix(col, (255, 255, 255), 0.5) + (200,))
    return lay.filter(ImageFilter.GaussianBlur(2))


def clouds(t, mood="day", seed=2, y0=250, y1=1050, n=8, speed=8):
    """Drifting cartoon clouds. Sprites are cached; each frame only pastes them (~5 ms)."""
    col = CLOUD_COL[mood]; WW = W + 2 * PAD
    key = ("clouds", mood, seed, y0, y1, n)
    if key not in _c:
        r = random.Random(seed); items = []
        for i in range(n):
            y = r.uniform(y0, y1); w = int(r.uniform(220, 460) * (0.6 + 0.6 * (y - y0) / max(1, y1 - y0)))
            items.append((r.uniform(-200, WW), y, _cloud_sprite(col, w, seed * 31 + i), r.uniform(0.6, 1.3)))
        _c[key] = items
    lay = Image.new("RGBA", (WW, H), (0, 0, 0, 0))
    for x0, y, sp, k in _c[key]:
        x = (x0 + t * speed * k) % (WW + 600) - 300
        _paste(lay, sp, int(x - sp.width / 2), int(y - sp.height / 2))
    return lay


# ---------------- terrain layers (wider than the frame for parallax) ----------------
PAD = 240  # extra pixels each side for panning


def ridge(base_y, amp, col, seed, rough=1.0, w=W + 2 * PAD, edge=(255, 255, 255), edge_a=60, tex=0.14, trees=0, tree_col=None):
    def mk():
        r = random.Random(seed)
        ph = [r.uniform(0, 6.3) for _ in range(5)]
        xs = np.arange(w)
        ys = base_y - amp * (0.55 * np.sin(xs / 260 + ph[0]) + 0.3 * np.sin(xs / 113 + ph[1]) * rough
                             + 0.15 * np.sin(xs / 47 + ph[2]) * rough + 0.08 * np.sin(xs / 19 + ph[3]) * rough)
        lay = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        pts = [(int(x), float(y)) for x, y in zip(xs[::4], ys[::4])] + [(w, H), (0, H)]
        d.polygon(pts, fill=col + (255,))
        # soft darkening just below the ridge line (smooth, no stripes)
        shade = Image.new("RGBA", (w, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
        sd.polygon([(int(x), float(y) + 60) for x, y in zip(xs[::8], ys[::8])] + [(w, H), (0, H)], fill=mix(col, (0, 0, 0), 0.22) + (110,))
        shade = shade.filter(ImageFilter.GaussianBlur(40))
        lay.alpha_composite(Image.composite(shade, Image.new("RGBA", (w, H)), lay.getchannel("A")))
        d = ImageDraw.Draw(lay)
        d.line(pts[:-2], fill=edge + (edge_a,), width=3)
        if trees:
            tc = tree_col or mix(col, (0, 0, 0), 0.35)
            for k in range(trees):
                x = r.randint(0, w - 1); y = ys[x]; s = r.uniform(18, 40)
                d.polygon([(x - s * 0.5, y + 4), (x + s * 0.5, y + 4), (x, y - s * 1.6)], fill=tc)
        return texture(lay, tex, seed)
    return cached(("ridge", base_y, amp, col, seed, rough, w, trees), mk)


def ground(y0, kind="grass", seed=4, col=None, w=W + 2 * PAD):
    """Foreground ground plane from y0 down, with perspective texture."""
    pal = {"grass": (96, 140, 70), "steppe": (168, 150, 96), "dirt": (120, 92, 64), "concrete": (128, 128, 132),
           "snow": (232, 236, 242), "sand": (214, 190, 140), "mud": (88, 70, 52), "rock": (110, 104, 98)}
    base = col or pal[kind]

    def mk():
        lay = vgrad([(0, mix(base, (255, 255, 255), 0.12)), (1, mix(base, (0, 0, 0), 0.3))], w, H - y0)
        lay = texture(lay, 0.22, seed)
        d = ImageDraw.Draw(lay); r = random.Random(seed)
        hh = H - y0
        if kind in ("grass", "steppe"):
            for _ in range(900):
                yy = r.random() ** 1.6 * hh; x = r.uniform(0, w); s = 3 + yy / hh * 22
                c = mix(base, (255, 255, 230) if r.random() < 0.5 else (20, 30, 10), r.uniform(0.1, 0.35))
                for k in range(3):
                    a = r.uniform(-0.5, 0.5)
                    d.line([(x, yy), (x + s * 0.6 * math.sin(a), yy - s * (0.8 + r.random()))], fill=c, width=max(1, int(1 + yy / hh * 3)))
        elif kind in ("dirt", "sand", "mud", "rock", "snow"):
            for _ in range(500):
                yy = r.random() ** 1.5 * hh; x = r.uniform(0, w); s = 2 + yy / hh * 14
                c = mix(base, (0, 0, 0) if r.random() < 0.6 else (255, 255, 255), r.uniform(0.1, 0.3))
                d.ellipse([x - s, yy - s * 0.5, x + s, yy + s * 0.5], fill=c)
        elif kind == "concrete":
            for k in range(-12, 13):
                d.line([(w / 2 + k * 30, 0), (w / 2 + k * 260, hh)], fill=mix(base, (0, 0, 0), 0.15), width=3)
            for j in range(1, 9):
                yy = hh * (j / 9) ** 1.8; d.line([(0, yy), (w, yy)], fill=mix(base, (0, 0, 0), 0.15), width=3)
        out = Image.new("RGBA", (w, H), (0, 0, 0, 0)); out.paste(lay, (0, y0))
        hz = Image.new("RGBA", (w, H), (0, 0, 0, 0))
        ImageDraw.Draw(hz).rectangle([0, y0 - 4, w, y0 + 40], fill=mix(base, (255, 255, 255), 0.35) + (90,))
        out.alpha_composite(hz.filter(ImageFilter.GaussianBlur(14)))
        return out
    return cached(("ground", y0, kind, seed, base, w), mk)


def haze(y, col=(230, 230, 240), a=110, h=260):
    def mk():
        lay = Image.new("RGBA", (W + 2 * PAD, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle([0, y - h / 2, W + 2 * PAD, y + h / 2], fill=col + (a,))
        return lay.filter(ImageFilter.GaussianBlur(h / 3))
    return cached(("haze", y, col, a, h), mk)


# ---------------- sets with parallax ----------------
class Set:
    def __init__(self, layers, mood="day"):
        self.layers = layers  # list of (image or callable(t)->image, depth 0=far..1=near)
        self.mood = mood

    def render(self, t, D=4.0, move="pan_right", amount=1.0):
        p = ease(t / max(D, 0.01))
        dx = {"pan_right": -1, "pan_left": 1}.get(move, 0) * (p - 0.5) * 2 * PAD * 0.8 * amount
        dy = (-(p - 0.5) * 120 * amount) if move == "rise" else 0
        img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        SV.emit_clear()                                         # a new frame: forget last frame's glowing things
        global _SET_FRAMES
        for li, (lay, depth) in enumerate(self.layers):
            L = lay(t) if callable(lay) else lay
            pdy = (-(p - 0.5) * 60 * depth) if move == "push" else 0   # push = gentle vertical drift; cam() does the zoom
            ox = (L.width - W) / 2 - dx * depth
            oy = (L.height - H) / 2 - dy * depth - pdy
            crop = L.crop((int(ox), int(oy), int(ox) + W, int(oy) + H))
            if PAPER_ON:                                       # each layer is painted on its own sheet of paper
                crop = _paper_layer(crop, ox, oy, li, t)
            img.alpha_composite(crop)
        _SET_FRAMES += 1
        return img


def foreground(kind="grass", col=(60, 80, 40), seed=9):
    """Out-of-focus foreground clumps in the bottom corners (below the caption zone) for depth. Cached."""
    def mk():
        w = W + 2 * PAD + 200; lay = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed)
        c = mix(col, (0, 0, 0), 0.55)
        for side in (0, 1):
            for k in range(14):
                x = (r.uniform(-40, 380) if side == 0 else w - r.uniform(-40, 380)); y = H + 40
                if kind in ("grass", "steppe"):
                    hh = r.uniform(180, 420); bend = r.uniform(-90, 90)
                    d.polygon([(x - 16, y), (x + 16, y), (x + bend, y - hh)], fill=c + (255,))
                else:
                    rr = r.uniform(60, 150); d.ellipse([x - rr * 1.4, y - rr * 1.1 - 40, x + rr * 1.4, y + rr], fill=c + (255,))
        return lay.filter(ImageFilter.GaussianBlur(9))
    return cached(("fg", kind, col, seed), mk)


def outdoor_set(kind="grass", mood="day", seed=1, horizon=1000, mountains=True, trees=0, fg=True):
    """kind: grass, steppe, dirt, sand, snow, mud, rock, concrete. A full landscape: sky, clouds, 2-3 ridges, ground."""
    far = {"day": (150, 170, 200), "dawn": (150, 120, 150), "dusk": (120, 80, 110), "night": (30, 36, 60),
           "storm": (90, 96, 108), "overcast": (160, 166, 176), "fire": (70, 30, 26)}[mood]
    gcol = {"grass": (96, 140, 70), "steppe": (168, 150, 96), "dirt": (120, 92, 64), "sand": (214, 190, 140),
            "snow": (232, 236, 242), "mud": (88, 70, 52), "rock": (110, 104, 98), "concrete": (128, 128, 132)}[kind]
    if mood in ("night", "storm"): gcol = mix(gcol, (20, 24, 40), 0.55)
    if mood in ("dusk", "fire"): gcol = mix(gcol, (90, 40, 30), 0.3)
    mid = mix(far, gcol, 0.55)
    layers = [(sky(mood, seed, horizon / H + 0.02), 0.0), (lambda t: clouds(t, mood, seed, y0=200, y1=horizon - 260), 0.1)]
    if mountains:
        layers.append((ridge(horizon - 30, 150, far, seed, 1.0, edge_a=40, tex=0.08), 0.2))
    layers.append((haze(horizon - 20, mix(far, (255, 255, 255), 0.5), 90), 0.25))
    layers.append((ridge(horizon + 10, 50, mid, seed + 1, 0.8, edge_a=50, trees=trees), 0.45))
    layers.append((ground(horizon + 20, kind, seed + 2, gcol), 0.9))
    if fg: layers.append((foreground(kind, gcol, seed + 5), 1.3))
    return Set(layers, mood)


def city_set(mood="day", seed=1, horizon=1080):
    def skyline(base, depth_col, n, hmin, hmax, win, sd):
        def mk():
            w = W + 2 * PAD; lay = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(sd)
            x = -20
            while x < w:
                bw = r.randint(70, 160); bh = r.randint(hmin, hmax)
                c = mix(depth_col, (255, 255, 255), r.uniform(-0.05, 0.12)) if r.random() < 0.5 else mix(depth_col, (0, 0, 0), r.uniform(0, 0.12))
                d.rectangle([x, base - bh, x + bw, base], fill=c)
                d.rectangle([x + bw - 14, base - bh, x + bw, base], fill=mix(c, (0, 0, 0), 0.2))
                if r.random() < 0.3: d.rectangle([x + bw * 0.4, base - bh - 30, x + bw * 0.5, base - bh], fill=c)
                for wy in range(base - bh + 14, base - 20, 26):
                    for wx in range(x + 10, x + bw - 20, 22):
                        lit = r.random() < win
                        d.rectangle([wx, wy, wx + 11, wy + 14], fill=(255, 220, 140) if lit else mix(c, (0, 0, 0), 0.25))
                x += bw + r.randint(0, 12)
            return texture(lay, 0.1, sd)
        return cached(("sky_l", base, depth_col, n, hmin, hmax, win, sd), mk)
    night = mood in ("night", "dusk", "storm")
    far = (120, 136, 170) if not night else (40, 46, 74)
    near = (150, 150, 160) if not night else (36, 38, 54)
    layers = [(sky(mood, seed, horizon / H), 0.0), (lambda t: clouds(t, mood, seed, y0=200, y1=horizon - 450, n=6), 0.1),
              (skyline(horizon - 10, far, 0, 160, 420, 0.35 if night else 0.05, seed), 0.25),
              (haze(horizon - 60, mix(far, (255, 255, 255), 0.4), 70), 0.3),
              (skyline(horizon + 30, near, 1, 220, 560, 0.5 if night else 0.08, seed + 1), 0.5),
              (ground(horizon + 30, "concrete", seed + 2), 0.9)]
    return Set(layers, mood)


def sea_set(mood="day", seed=1, horizon=980):
    def water(t):
        top = {"day": (70, 120, 170), "dawn": (110, 100, 140), "dusk": (110, 70, 90), "night": (16, 24, 50),
               "storm": (46, 58, 70), "overcast": (100, 116, 130), "fire": (80, 36, 30)}[mood]
        rough = 2.2 if mood == "storm" else 1.0
        WW = W + 2 * PAD
        lay = Image.new("RGBA", (WW, H), (0, 0, 0, 0))
        # (drawn full size: polygons are cheap; the old blur-free path is kept)
        g = vgrad([(0, mix(top, (255, 255, 255), 0.2)), (1, mix(top, (0, 0, 0), 0.55))], WW, H - horizon)
        lay.paste(g, (0, horizon))
        d = ImageDraw.Draw(lay)
        # rolling swells: rows of dark troughs and light crests, bigger towards the viewer
        for row in range(18):
            k = (row / 17) ** 1.6; yy = horizon + 8 + k * (H - horizon - 10)
            amp = (4 + 40 * k) * rough; wl = 60 + 420 * k; spd = (20 + 70 * k) * (1 if row % 2 else -0.7)
            pts = [(x, yy + amp * (0.7 * math.sin((x + t * spd) / wl * 6.28 + row * 1.9) + 0.3 * math.sin((x - t * spd * 0.6) / (wl * 0.43) * 6.28 + row * 3.1))) for x in range(-20, WW + 40, 12)]
            d.polygon(pts + [(WW + 40, yy + amp * 3), (-20, yy + amp * 3)], fill=mix(top, (0, 0, 0), 0.12 + 0.25 * k) + (230,))
            d.line(pts, fill=mix(top, (255, 255, 255), 0.25 + 0.2 * k) + (150,), width=int(2 + 5 * k))
            if mood == "storm" and k > 0.3:
                r = random.Random(row)
                for c in range(int(4 + 10 * k)):
                    x = (r.uniform(0, WW) + t * spd) % WW; y = yy + amp * math.sin((x + t * spd) / wl * 6.28 + row) - 4
                    d.ellipse([x - 30 * k - 6, y - 8 * k - 3, x + 30 * k + 6, y + 6], fill=(235, 240, 245, 200))
        return lay
    layers = [(sky(mood, seed, horizon / H + 0.01), 0.0), (lambda t: clouds(t, mood, seed, y0=200, y1=horizon - 200), 0.1),
              (haze(horizon, (230, 230, 240) if mood == "day" else (120, 110, 130), 80, 120), 0.2), (water, 0.6)]
    return Set(layers, mood)


def space_set(seed=1, earth=True, earth_y=1500, sun=True):
    def mk_stars(sd, n, big):
        def mk():
            w = W + 2 * PAD; lay = Image.new("RGBA", (w, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(sd)
            for _ in range(n):
                x, y = r.uniform(0, w), r.uniform(0, H); s = r.uniform(0.8, big); b = r.randint(140, 255)
                d.ellipse([x - s, y - s, x + s, y + s], fill=(b, b, min(255, b + 30), 255))
            return lay
        return cached(("stars", sd, n, big), mk)

    def mk_bg():
        img = vgrad([(0, (4, 5, 14)), (1, (10, 12, 30))])
        n = noise(W // 4, H // 4, 3, seed, 4)
        for col, off in (((70, 40, 120), 0), ((30, 70, 140), 0.3)):
            m = np.clip((noise(W // 4, H // 4, 2, seed + int(off * 10) + 3, 3) - 0.5) * 3, 0, 1) * 110
            lay = Image.new("RGBA", (W // 4, H // 4), col + (0,)); lay.putalpha(Image.fromarray(m.astype(np.uint8)))
            img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR))
        return img

    def mk_earth():
        lay = Image.new("RGBA", (W + 2 * PAD, H), (0, 0, 0, 0)); R = 1500; cx = (W + 2 * PAD) / 2; cy = earth_y + R - 200
        glow(lay, cx, cy - R + 40, 900, (120, 180, 255), 0.0)
        d = ImageDraw.Draw(lay)
        for k, (rr, a) in enumerate(((R + 60, 40), (R + 30, 70), (R + 12, 120))):
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(110, 170, 255, a))
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(30, 80, 160, 255))
        r = random.Random(seed)
        for _ in range(26):
            a = r.uniform(-1.2, 1.2); rad = r.uniform(R * 0.7, R * 0.98)
            x, y = cx + rad * math.sin(a), cy - rad * math.cos(a); s = r.uniform(60, 200)
            d.ellipse([x - s, y - s * 0.4, x + s, y + s * 0.4], fill=(70, 130, 70, 255))
        for _ in range(40):
            a = r.uniform(-1.2, 1.2); rad = r.uniform(R * 0.8, R * 0.995)
            x, y = cx + rad * math.sin(a), cy - rad * math.cos(a); s = r.uniform(40, 160)
            d.ellipse([x - s, y - s * 0.25, x + s, y + s * 0.25], fill=(255, 255, 255, 150))
        m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
        sh = Image.new("RGBA", lay.size, (0, 0, 20, 0)); sd = ImageDraw.Draw(sh)
        sd.ellipse([cx - R + 300, cy - R + 160, cx + R + 700, cy + R + 300], fill=(0, 0, 20, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(80)); sh.putalpha(ImageChops.multiply(sh.getchannel("A"), m))
        lay.alpha_composite(sh)
        return texture(lay, 0.06, seed)
    layers = [(cached(("spacebg", seed), mk_bg), 0.0), (mk_stars(seed, 260, 1.4), 0.08), (mk_stars(seed + 1, 80, 2.4), 0.18)]
    if earth: layers.append((cached(("earth", seed, earth_y), mk_earth), 0.35))
    s = Set(layers, "space")
    s.sun = sun
    return s


def interior_set(kind="office", mood="day", seed=1, floor_y=1180, window=True):
    """kind: office, hospital, control, hangar, bunker, cabin, school, warehouse. Back wall, window light, floor, lamps."""
    walls = {"office": (196, 186, 166), "hospital": (210, 222, 218), "control": (70, 84, 96), "hangar": (120, 124, 128),
             "bunker": (96, 100, 92), "cabin": (150, 112, 80), "school": (220, 200, 160), "warehouse": (140, 122, 100)}
    floors = {"office": (120, 90, 64), "hospital": (190, 196, 196), "control": (60, 64, 70), "hangar": (110, 112, 116),
              "bunker": (80, 80, 74), "cabin": (110, 80, 56), "school": (140, 100, 70), "warehouse": (100, 96, 92)}
    wc, fc = walls[kind], floors[kind]
    if mood == "night": wc, fc = mix(wc, (20, 24, 40), 0.55), mix(fc, (20, 24, 40), 0.55)

    def mk():
        img = vgrad([(0, mix(wc, (0, 0, 0), 0.25)), (0.6, wc), (1, mix(wc, (0, 0, 0), 0.1))], W + 2 * PAD, H)
        img = texture(img, 0.12, seed)
        d = ImageDraw.Draw(img); w = W + 2 * PAD
        if kind in ("hospital", "bunker", "school"):
            for x in range(0, w, 90): d.line([(x, 0), (x, floor_y)], fill=mix(wc, (0, 0, 0), 0.08), width=2)
            for y in range(40, floor_y, 90): d.line([(0, y), (w, y)], fill=mix(wc, (0, 0, 0), 0.08), width=2)
        if kind in ("office", "cabin", "warehouse"):
            d.rectangle([0, floor_y - 300, w, floor_y], fill=mix(wc, (0, 0, 0), 0.12))
            for x in range(0, w, 120): d.line([(x, floor_y - 300), (x, floor_y)], fill=mix(wc, (0, 0, 0), 0.22), width=3)
        if kind == "control":
            for k in range(6):
                x = 60 + k * 220
                d.rounded_rectangle([x, 500, x + 190, 760], radius=10, fill=(30, 38, 46), outline=INK, width=6)
                for j in range(5):
                    d.line([(x + 20, 540 + j * 40), (x + 40 + (k * 37 + j * 53) % 130, 540 + j * 40)], fill=(80, 255, 140), width=6)
        if window and kind not in ("control", "bunker"):
            wx0, wy0, wx1, wy1 = w // 2 + 120, 360, w // 2 + 460, 820
            out = {"day": (190, 220, 245), "dawn": (255, 200, 160), "dusk": (240, 140, 100), "night": (20, 28, 60)}.get(mood, (190, 220, 245))
            d.rectangle([wx0 - 16, wy0 - 16, wx1 + 16, wy1 + 16], fill=mix(wc, (255, 255, 255), 0.4), outline=INK, width=6)
            d.rectangle([wx0, wy0, wx1, wy1], fill=out)
            d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=mix(wc, (255, 255, 255), 0.4), width=10)
            d.line([(wx0, (wy0 + wy1) / 2), (wx1, (wy0 + wy1) / 2)], fill=mix(wc, (255, 255, 255), 0.4), width=10)
            if mood != "night":
                lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
                ImageDraw.Draw(lay).polygon([(wx0, wy0), (wx1, wy0), (wx1 - 260, H), (wx0 - 620, H)], fill=(255, 245, 220, 34))
                img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))
        fl = vgrad([(0, mix(fc, (255, 255, 255), 0.1)), (1, mix(fc, (0, 0, 0), 0.35))], w, H - floor_y)
        fl = texture(fl, 0.18, seed + 3); fd = ImageDraw.Draw(fl)
        for k in range(-14, 15): fd.line([(w / 2 + k * 40, 0), (w / 2 + k * 230, H - floor_y)], fill=mix(fc, (0, 0, 0), 0.12), width=3)
        img.paste(fl, (0, floor_y))
        d = ImageDraw.Draw(img)
        d.rectangle([0, floor_y - 18, w, floor_y], fill=mix(wc, (0, 0, 0), 0.35))
        for x in (w * 0.25, w * 0.6):
            d.rectangle([x - 70, 70, x + 70, 96], fill=(240, 240, 230), outline=INK, width=4)
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).polygon([(x - 70, 96), (x + 70, 96), (x + 330, floor_y + 200), (x - 330, floor_y + 200)], fill=(255, 250, 225, 26))
            img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
        return img
    return Set([(cached(("int", kind, mood, seed, floor_y, window), mk), 0.5)], mood)


# ---------------- lighting & grading ----------------
def contact_shadow(img, x, y, w, a=150):
    """Soft oval shadow on the ground under a subject (blurred on a small patch only: ~1 ms)."""
    b = max(4, int(w / 30)); pw, ph = int(w + 6 * b), int(w * 0.14 + 6 * b)
    key = ("cs", int(w), a)
    if key not in _c:
        lay = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse([3 * b, 3 * b, 3 * b + w, 3 * b + w * 0.14], fill=(0, 0, 0, a))
        _c[key] = lay.filter(ImageFilter.GaussianBlur(b))
    img.alpha_composite(_c[key], (int(x - pw / 2), int(y - ph / 2))) if x - pw / 2 >= 0 and y - ph / 2 >= 0 else _paste(img, _c[key], int(x - pw / 2), int(y - ph / 2))


def _paste(img, sprite, x, y):
    """alpha_composite that tolerates negative / off-frame positions."""
    sx, sy = max(0, -x), max(0, -y)
    if sx >= sprite.width or sy >= sprite.height or x >= img.width or y >= img.height: return
    img.alpha_composite(sprite.crop((sx, sy, sprite.width, sprite.height)), (max(0, x), max(0, y)))


def god_rays(img, src, target, col=(255, 230, 180), n=6, a=34, spread=0.5, seed=3, t=None):
    """Soft light shafts from src towards target. Cached, so ~5 ms per frame. Pass t for a gentle shimmer."""
    key = ("rays", tuple(int(v) for v in src), tuple(int(v) for v in target), col, n, a, spread, seed)
    if key not in _c:
        lay = Image.new("RGBA", (W // 2, H // 2), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed)
        ang = math.atan2(target[1] - src[1], target[0] - src[0]); L = 1400; s0 = (src[0] / 2, src[1] / 2)
        for i in range(n):
            a0 = ang + r.uniform(-spread, spread); wdt = r.uniform(0.05, 0.12)
            d.polygon([s0, (s0[0] + L * math.cos(a0 - wdt), s0[1] + L * math.sin(a0 - wdt)),
                       (s0[0] + L * math.cos(a0 + wdt), s0[1] + L * math.sin(a0 + wdt))], fill=col + (int(a * r.uniform(0.6, 1.2)),))
        _c[key] = lay.filter(ImageFilter.GaussianBlur(24)).resize((W, H), Image.BILINEAR)
    lay = _c[key]
    if t is not None:
        k = 0.85 + 0.15 * math.sin(t * 1.3)
        lay = lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * k)))
    img.alpha_composite(lay)


def dust(img, t, n=60, col=(255, 240, 210), seed=5, region=(0, 200, W, 1500)):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = random.Random(seed)
    for i in range(n):
        x = (r.uniform(region[0], region[2]) + t * r.uniform(-12, 12)) % W
        y = (r.uniform(region[1], region[3]) - t * r.uniform(4, 16)) % H
        s = r.uniform(1, 3.2); a = int(120 * (0.5 + 0.5 * math.sin(t * 2 + i)))
        d.ellipse([x - s, y - s, x + s, y + s], fill=col + (a,))
    img.alpha_composite(lay)


def depth_blur(layer, amount):
    return layer.filter(ImageFilter.GaussianBlur(amount)) if amount > 0 else layer


GRADES = {"day": ((1.0, 1.0, 1.0), 1.06, 1.08), "dawn": ((1.06, 0.98, 0.92), 1.05, 1.1), "dusk": ((1.08, 0.94, 0.9), 1.08, 1.12),
          "night": ((0.9, 0.96, 1.1), 1.08, 0.95), "storm": ((0.95, 0.98, 1.04), 1.1, 0.85), "fire": ((1.1, 0.95, 0.85), 1.1, 1.15),
          "cold": ((0.92, 1.0, 1.08), 1.06, 0.92), "tense": ((1.0, 0.98, 0.95), 1.12, 0.95), "space": ((0.95, 0.98, 1.08), 1.08, 1.05)}


def _grade_lut(mood):
    gains, contrast, _ = GRADES.get(mood, GRADES["day"])
    lut = []
    for ch in range(3):
        for v in range(256):
            x = v * gains[ch]; x = (x - 128) * contrast + 128
            lut.append(int(max(0, min(255, x))))
    return lut


def grade(img, mood="day", vignette=0.35):
    """Colour grade (gains + contrast in one LUT, then saturation) and vignette: ~15 ms."""
    _, _, sat = GRADES.get(mood, GRADES["day"])
    rgb = img.convert("RGB").point(cached(("lut", mood), lambda: _grade_lut(mood)))
    if abs(sat - 1) > 0.01: rgb = ImageEnhance.Color(rgb).enhance(sat)
    out = rgb.convert("RGBA")
    if vignette: out.alpha_composite(cached(("vig", vignette), lambda: _vig(vignette)))
    return out


def _vig(s):
    y, x = np.mgrid[0:H, 0:W]
    r = np.hypot((x - W / 2) / (W * 0.62), (y - H * 0.46) / (H * 0.6))
    a = (np.clip(r - 0.55, 0, 1) ** 1.6 * 255 * s * 1.8).clip(0, 255).astype(np.uint8)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.putalpha(Image.fromarray(a)); return lay


# ---------------- transitions ----------------
def whip(a, b, p, direction=1):
    """Whip-pan from frame a to frame b; p 0..1 over ~0.25 s around the cut (rebuilt 24 Dec 2026: the old one
    blurred a quarter-size frame and read as a video glitch). Both shots slide together at full resolution with a
    light motion blur, and hand-inked speed lines streak across at the peak, like a drawn camera whip. ~60 ms."""
    import cv2
    p = clamp(p)
    if p <= 0: return a
    if p >= 1: return b
    q = p * p * (3 - 2 * p)
    off = int(q * W) * direction
    A = np.asarray(a.convert("RGB")); B = np.asarray(b.convert("RGB"))
    can = np.empty_like(A)
    if direction > 0:
        can[:, :W - off] = A[:, off:]; can[:, W - off:] = B[:, :off]
    else:
        o = -off; can[:, o:] = A[:, :W - o]; can[:, :o] = B[:, W - o:]
    edge = 1 - abs(p - 0.5) * 2                                   # 0 at the ends, 1 at the cut
    k = int(3 + 26 * edge)
    if k > 3:
        small = cv2.resize(can, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.blur(small, (k, 1)), (W, H), interpolation=cv2.INTER_LINEAR)
        can = cv2.addWeighted(can, 1 - 0.75 * edge, bl, 0.75 * edge, 0)
    out = Image.fromarray(can).convert("RGBA")
    if edge > 0.15:                                              # inked speed lines
        rnd = random.Random(int(direction * 7 + 3))
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        a_ = int(200 * (edge - 0.15) / 0.85)
        for i in range(22):
            y = rnd.uniform(60, H - 60); ln = rnd.uniform(260, 900) * (0.5 + edge)
            x0 = rnd.uniform(-200, W) - direction * q * 300
            th = rnd.choice((3, 4, 6, 9))
            col = (24, 20, 18, a_) if i % 4 else (246, 238, 220, int(a_ * 0.8))
            d.line([(x0, y), (x0 + ln, y)], fill=col, width=th)
            d.ellipse([x0 + ln - th / 2, y - th / 2, x0 + ln + th / 2, y + th / 2], fill=col)
        out.alpha_composite(ov)
    return out


# ---------------- people ----------------
SKINS = [(247, 214, 186), (236, 192, 156), (214, 160, 120), (176, 120, 84), (128, 84, 58), (96, 62, 44)]
HAIRS = [(40, 30, 24), (70, 46, 30), (120, 80, 44), (200, 160, 90), (160, 160, 160), (20, 20, 24), (150, 60, 30)]
ROLES = {
    "worker": dict(shirt=(60, 90, 150), trousers=(50, 56, 70), vest=True, head="hardhat", head_col=(250, 200, 40)),
    "rescuer": dict(shirt=(70, 100, 70), trousers=(60, 70, 54), vest=False, head="cap", head_col=(60, 80, 60)),
    "doctor": dict(shirt=(236, 240, 240), trousers=(90, 120, 150), vest=False, head=None, coat=True),
    "soldier": dict(shirt=(96, 110, 70), trousers=(80, 92, 60), vest=False, head="helmet_mil", head_col=(90, 104, 66)),
    "scientist": dict(shirt=(240, 240, 236), trousers=(60, 60, 70), vest=False, head=None, coat=True, glasses=True),
    "cosmonaut": dict(shirt=(220, 222, 216), trousers=(220, 222, 216), vest=False, head="space", head_col=(230, 230, 226)),
    "sailor": dict(shirt=(40, 60, 110), trousers=(36, 44, 70), vest=False, head="beanie", head_col=(40, 40, 50)),
    "civilian": dict(shirt=None, trousers=None, vest=False, head=None),
    "official": dict(shirt=(46, 50, 60), trousers=(40, 42, 50), vest=False, head="hat", head_col=(40, 40, 46), tie=True),
    "diver": dict(shirt=(30, 34, 40), trousers=(30, 34, 40), vest=False, head="hood", head_col=(30, 34, 40)),
    "miner": dict(shirt=(80, 70, 60), trousers=(60, 56, 50), vest=False, head="miner", head_col=(220, 200, 60), dirty=True),
    "firefighter": dict(shirt=(60, 50, 40), trousers=(60, 50, 40), vest=True, vest_col=(240, 200, 60), head="fire", head_col=(200, 40, 30)),
}


def look(role="civilian", seed=0, **over):
    r = random.Random(seed * 7919 + len(role))
    L = dict(skin=r.choice(SKINS), hair=r.choice(HAIRS), hair_style=r.choice(["short", "short", "side", "curly", "long", "bald", "bun"]),
             shirt=r.choice([(180, 60, 50), (60, 110, 170), (90, 140, 90), (210, 170, 60), (120, 80, 140), (230, 230, 225)]),
             trousers=r.choice([(50, 56, 70), (90, 76, 60), (40, 40, 46), (70, 90, 120)]), shoes=(40, 34, 30),
             vest=False, vest_col=(255, 150, 30), head=None, head_col=(250, 200, 40), coat=False, glasses=r.random() < 0.15,
             tie=False, dirty=False, moustache=r.random() < 0.2, seed=seed)
    for k, v in ROLES.get(role, {}).items():
        if v is not None: L[k] = v
    L.update(over)
    return L


ARM = {  # (front shoulder angle, front elbow bend, back shoulder angle, back elbow bend), degrees; 0 = straight down, + = forward
    "stand": (12, 8, -12, 8), "point": (95, 0, -10, 10), "wave": (165, 35, -12, 8), "hands_head": (150, 140, 150, 140),
    "run": (55, 80, -50, 70), "walk": (22, 12, -22, 12), "carry": (80, 20, 75, 20), "kneel": (20, 30, -10, 20),
    "salute": (130, 150, -10, 8), "arms_crossed": (40, 120, 40, 120), "reach": (120, 5, 100, 5), "cover_mouth": (130, 160, -12, 8),
}


def person_chibi(img, x, fy, h, L=None, pose="stand", expression="neutral", facing=1, t=0.0, walk=None, silhouette=False,
           rim=(255, 200, 140), shadow=True, scale_head=1.0, light=None, light_side=-1):
    """Big-head chibi with shading, drawn standing on (x, fy). h = full height in px (350-500 for featured characters).
    light: rim-light colour from the scene's key light (e.g. (255, 210, 160) at dawn); light_side: -1 = light from the left.
    Returns dict of useful points (hands, head) for attaching props. ~5 ms (drawn on a small local canvas)."""
    L = L or look()
    bx0, by0 = int(x - h * 0.85), int(fy - h * 1.45)
    bw, bh = int(h * 1.7), int(h * 1.55)
    lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    X = lambda v: v - bx0
    Y = lambda v: v - by0
    ow = max(3, int(h * 0.012)); ink = INK
    R = h * 0.24 * scale_head
    bob = math.sin(t * 2.2 + L.get("seed", 0)) * h * 0.006
    if walk is None: walk = t * (7.5 if pose == "run" else 4.2) if pose in ("run", "walk") else None
    kneel = pose == "kneel"
    lean = (0.12 if pose == "run" else 0.0) * facing
    leg = h * (0.2 if not kneel else 0.11)
    torso = h * 0.28
    hip_y = fy - leg + bob; neck_y = hip_y - torso
    hx = x + lean * torso
    cx, cy = (x + lean * (torso + R), neck_y - R * 0.88)
    tw = R * 1.25
    skin, sk_d = L["skin"], mix(L["skin"], (90, 40, 20), 0.28)
    shirt = L["shirt"]; trous = L["trousers"]
    if shadow and not silhouette: contact_shadow(img, x, fy + 2, h * 0.55, 120)

    def P(px, py): return (X(px), Y(py))
    fa, fb, ba, bb = ARM.get(pose, ARM["stand"])
    if walk is not None:
        fa += math.sin(walk) * (40 if pose == "run" else 22); ba -= math.sin(walk) * (40 if pose == "run" else 22)
    if pose == "wave": fb += math.sin(t * 9) * 25
    both_front = pose in ("hands_head", "carry", "arms_crossed", "reach")

    def arm(name, sa, eb):
        side = (1 if name == "front" else -1) if both_front else (facing if name == "front" else -facing)
        sx = hx + side * tw * 0.46; sy = neck_y + R * 0.22
        dirx = facing if pose not in ("hands_head", "arms_crossed") else (1 if name == "front" else -1)
        la = h * 0.13; a1 = math.radians(sa); a2 = math.radians(sa + eb)
        ex, ey = sx + dirx * la * math.sin(a1), sy + la * math.cos(a1)
        if pose == "arms_crossed": ex, ey = sx, sy + la * 0.9
        hxp, hyp = ex + dirx * la * math.sin(a2), ey + la * math.cos(a2)
        if pose == "arms_crossed": hxp, hyp = hx - dirx * tw * 0.3, ey - la * 0.1
        if pose == "hands_head": hxp, hyp = cx + dirx * R * 0.95, cy + R * 0.1
        if pose == "cover_mouth" and name == "front": hxp, hyp = cx + facing * R * 0.35, cy + R * 0.5
        return (sx, sy), (ex, ey), (hxp, hyp)

    hands = {}

    def draw_arm(name, geo, shade):
        (sx, sy), (ex, ey), (hxp, hyp) = geo
        col = mix(shirt, (0, 0, 0), shade)
        d.line([P(sx, sy), P(ex, ey), P(hxp, hyp)], fill=ink, width=int(R * 0.36) + 2 * ow, joint="curve")
        d.line([P(sx, sy), P(ex, ey), P(hxp, hyp)], fill=col, width=int(R * 0.36), joint="curve")
        hr = R * 0.17
        d.ellipse([X(hxp - hr), Y(hyp - hr), X(hxp + hr), Y(hyp + hr)], fill=skin if not L.get("dirty") else mix(skin, (60, 50, 40), 0.3), outline=ink, width=max(2, ow - 1))
        if pose == "point" and name == "front":
            d.line([P(hxp, hyp), P(hxp + facing * hr * 1.8, hyp - hr * 0.2)], fill=skin, width=int(hr * 0.8))
        hands[name] = (hxp, hyp)

    back_geo = arm("back", ba, bb); front_geo = arm("front", fa, fb)
    if not both_front: draw_arm("back", back_geo, 0.22)          # back arm BEHIND the body
    for side, ph in ((-1, 0), (1, math.pi)):
        a = (math.sin(walk + ph) * (0.6 if pose == "run" else 0.35)) if walk is not None else 0.0
        top = (x + side * tw * 0.22, hip_y)
        lw = int(R * 0.44); lc = trous if side < 0 else mix(trous, (0, 0, 0), 0.15)
        if kneel and side == 1:
            knee = (top[0] + facing * leg * 1.2, hip_y + leg * 0.2); foot = (knee[0] + facing * leg * 0.2, fy); seg = [top, knee, foot]
        elif kneel:
            knee = (top[0] - facing * leg * 0.1, fy - 4); foot = (knee[0] - facing * leg * 1.1, fy); seg = [top, knee, foot]
        else:
            foot = (top[0] + facing * math.sin(a) * leg, fy - max(0, math.cos(walk + ph) if walk is not None else 0) * leg * 0.25)
            seg = [top, foot]
        d.line([P(*p) for p in seg], fill=ink, width=lw + 2 * ow, joint="curve")
        d.line([P(*p) for p in seg], fill=lc, width=lw, joint="curve")
        d.rounded_rectangle([X(foot[0] - R * 0.24 + facing * R * 0.08), Y(foot[1] - R * 0.16), X(foot[0] + R * 0.3 + facing * R * 0.08), Y(foot[1] + R * 0.05)],
                            radius=int(R * 0.1), fill=L["shoes"], outline=ink, width=ow)
    tb = [hx - tw / 2, neck_y, hx + tw / 2, hip_y + R * 0.1]
    if L.get("coat"):
        d.rounded_rectangle([X(tb[0] - R * 0.05), Y(tb[1]), X(tb[2] + R * 0.05), Y(hip_y + leg * 0.45)], radius=int(R * 0.25), fill=shirt, outline=ink, width=ow)
    d.rounded_rectangle([X(tb[0]), Y(tb[1]), X(tb[2]), Y(tb[3])], radius=int(R * 0.3), fill=shirt, outline=ink, width=ow)
    shx0, shx1 = (tb[0] + tw * 0.62, tb[2]) if facing > 0 else (tb[0], tb[0] + tw * 0.38)
    d.rounded_rectangle([X(shx0), Y(tb[1] + ow), X(shx1), Y(tb[3] - ow)], radius=int(R * 0.25), fill=mix(shirt, (0, 0, 0), 0.16))
    if L.get("vest"):
        vc = L["vest_col"]
        d.rounded_rectangle([X(tb[0] + ow), Y(tb[1] + R * 0.12), X(tb[2] - ow), Y(tb[3] - ow)], radius=int(R * 0.25), fill=vc)
        for yy in (0.45, 0.75):
            y = lerp(tb[1], tb[3], yy); d.rectangle([X(tb[0] + ow), Y(y - R * 0.05), X(tb[2] - ow), Y(y + R * 0.05)], fill=(235, 238, 240))
    if L.get("tie"): d.polygon([P(hx, neck_y + 4), P(hx - R * 0.08, neck_y + R * 0.4), P(hx, neck_y + R * 0.6), P(hx + R * 0.08, neck_y + R * 0.4)], fill=(170, 40, 40))
    if L.get("coat"): d.line([P(hx, neck_y + 4), P(hx, hip_y + leg * 0.4)], fill=mix(shirt, (0, 0, 0), 0.25), width=ow)
    if both_front: draw_arm("back", back_geo, 0.1)
    draw_arm("front", front_geo, 0.0)
    d.ellipse([X(cx - R * 0.16), Y(neck_y - R * 0.2), X(cx + R * 0.16), Y(neck_y + R * 0.08)], fill=sk_d)
    ear_x = cx - facing * R * 0.86
    d.ellipse([X(ear_x - R * 0.16), Y(cy - R * 0.02), X(ear_x + R * 0.16), Y(cy + R * 0.3)], fill=skin, outline=ink, width=ow)
    d.ellipse([X(cx - R), Y(cy - R), X(cx + R), Y(cy + R)], fill=skin, outline=ink, width=ow)
    pr = int(R * 1.2); patch = Image.new("RGBA", (2 * pr, 2 * pr), (0, 0, 0, 0)); pd = ImageDraw.Draw(patch)
    pd.ellipse([pr - R + ow, pr - R + ow, pr + R - ow, pr + R - ow], fill=sk_d + (120,))
    hl = Image.new("L", (2 * pr, 2 * pr), 0); off = -light_side * R * 0.25 if light else facing * R * 0.25
    ImageDraw.Draw(hl).ellipse([pr - R * 1.15 + off, pr - R * 1.1, pr + R * 0.85 + off, pr + R * 0.85], fill=255)
    patch.putalpha(ImageChops.subtract(patch.getchannel("A"), hl))
    lay.alpha_composite(patch, (int(X(cx) - pr), int(Y(cy) - pr))); d = ImageDraw.Draw(lay)
    hs = L["hair_style"]; hc = L["hair"]
    if L.get("head") in (None, "beanie", "cap", "hat") and hs != "bald":
        if hs in ("short", "side", "bun", "long"):
            if hs == "long":
                d.rounded_rectangle([X(cx - R * 1.05), Y(cy - R * 0.3), X(cx - R * 0.55), Y(cy + R * 1.15)], radius=int(R * 0.25), fill=hc, outline=ink, width=ow)
                d.rounded_rectangle([X(cx + R * 0.55), Y(cy - R * 0.3), X(cx + R * 1.05), Y(cy + R * 1.15)], radius=int(R * 0.25), fill=hc, outline=ink, width=ow)
            d.chord([X(cx - R * 1.02), Y(cy - R * 1.06), X(cx + R * 1.02), Y(cy + R * 0.6)], 180, 360, fill=hc, outline=ink, width=ow)
            if hs == "side": d.polygon([P(cx - facing * R, cy - R * 0.4), P(cx + facing * R * 0.4, cy - R * 0.75), P(cx + facing * R * 0.95, cy - R * 0.2)], fill=hc)
            if hs == "bun": d.ellipse([X(cx - R * 0.3), Y(cy - R * 1.4), X(cx + R * 0.3), Y(cy - R * 0.85)], fill=hc, outline=ink, width=ow)
            d.arc([X(cx - R * 0.7), Y(cy - R * 0.95), X(cx + R * 0.2), Y(cy - R * 0.3)], 200, 260, fill=mix(hc, (255, 255, 255), 0.35), width=max(2, ow))
        elif hs == "curly":
            for k in range(9):
                a = math.radians(180 + k * 22.5); px, py = cx + R * 0.85 * math.cos(a), cy + R * 0.85 * math.sin(a) - R * 0.1
                d.ellipse([X(px - R * 0.3), Y(py - R * 0.3), X(px + R * 0.3), Y(py + R * 0.3)], fill=hc, outline=ink, width=max(2, ow - 1))
    ex0 = cx + facing * R * 0.12
    blink = ((t * 0.5 + L.get("seed", 0) * 0.37) % 3.2) < 0.08
    ey = cy + R * 0.12; es = R * 0.17
    for side in (-1, 1):
        exx = ex0 + side * R * 0.36
        if expression == "relieved" or blink:
            d.arc([X(exx - es), Y(ey - es * 0.6), X(exx + es), Y(ey + es * 0.8)], 200 if expression == "relieved" else 10, 340 if expression == "relieved" else 170, fill=ink, width=max(3, ow))
        else:
            big = 1.25 if expression == "shocked" else (0.75 if expression in ("focused", "determined") else 1.0)
            d.ellipse([X(exx - es), Y(ey - es * 1.25 * big), X(exx + es), Y(ey + es * 1.25 * big)], fill=(255, 255, 255), outline=ink, width=max(2, ow - 1))
            prr = es * (0.5 if expression == "shocked" else 0.68); px = exx + facing * es * 0.25
            d.ellipse([X(px - prr), Y(ey - prr * 1.1), X(px + prr), Y(ey + prr * 1.1)], fill=(30, 26, 30))
            d.ellipse([X(px - prr * 0.6), Y(ey - prr * 0.9), X(px - prr * 0.05), Y(ey - prr * 0.3)], fill=(255, 255, 255))
        by = ey - es * (2.2 if expression in ("shocked", "worried", "sad") else 1.8)
        tilt = {"worried": 0.35, "sad": 0.45, "determined": -0.4, "focused": -0.25, "shocked": 0.1}.get(expression, 0.0)
        inner = exx - side * es; outer = exx + side * es * 1.2
        d.line([P(outer, by + tilt * es * 0.8), P(inner, by - tilt * es * 0.8)], fill=mix(hc, (0, 0, 0), 0.3), width=max(3, int(R * 0.07)))
    if L.get("glasses"):
        for side in (-1, 1):
            exx = ex0 + side * R * 0.36
            d.ellipse([X(exx - es * 1.5), Y(ey - es * 1.5), X(exx + es * 1.5), Y(ey + es * 1.5)], outline=ink, width=max(2, ow - 1))
    my = cy + R * 0.55; mx = ex0
    if expression == "shocked": d.ellipse([X(mx - R * 0.12), Y(my - R * 0.12), X(mx + R * 0.12), Y(my + R * 0.18)], fill=(90, 30, 30), outline=ink, width=max(2, ow - 1))
    elif expression == "worried": d.ellipse([X(mx - R * 0.08), Y(my - R * 0.05), X(mx + R * 0.08), Y(my + R * 0.1)], fill=(90, 30, 30))
    elif expression == "sad": d.arc([X(mx - R * 0.2), Y(my), X(mx + R * 0.2), Y(my + R * 0.25)], 200, 340, fill=ink, width=max(3, ow))
    elif expression in ("relieved", "neutral"): d.arc([X(mx - R * 0.18), Y(my - R * 0.15), X(mx + R * 0.18), Y(my + R * 0.1)], 20, 160, fill=ink, width=max(3, ow))
    else: d.line([P(mx - R * 0.15, my + R * 0.04), P(mx + R * 0.15, my + R * 0.02)], fill=ink, width=max(3, ow))
    if L.get("moustache") and expression != "shocked": d.chord([X(mx - R * 0.25), Y(my - R * 0.2), X(mx + R * 0.25), Y(my + R * 0.05)], 180, 360, fill=mix(hc, (0, 0, 0), 0.2))
    if not silhouette:
        for side in (-1, 1):
            bx = ex0 + side * R * 0.55
            d.ellipse([X(bx - R * 0.14), Y(ey + R * 0.2), X(bx + R * 0.14), Y(ey + R * 0.32)], fill=(240, 130, 120, 90))
    if L.get("dirty"):
        for k in range(3): d.ellipse([X(cx - R * 0.5 + k * R * 0.4), Y(cy + R * 0.35), X(cx - R * 0.35 + k * R * 0.4), Y(cy + R * 0.45)], fill=(80, 70, 60, 120))
    hw, hcol = L.get("head"), L.get("head_col", (250, 200, 40))
    if hw in ("hardhat", "miner", "fire", "helmet_mil"):
        d.chord([X(cx - R * 1.08), Y(cy - R * 1.2), X(cx + R * 1.08), Y(cy + R * 0.5)], 180, 360, fill=hcol, outline=ink, width=ow)
        d.rounded_rectangle([X(cx - R * 1.25), Y(cy - R * 0.4), X(cx + R * 1.25), Y(cy - R * 0.22)], radius=int(R * 0.08), fill=mix(hcol, (0, 0, 0), 0.15), outline=ink, width=ow)
        d.arc([X(cx - R * 0.8), Y(cy - R * 1.05), X(cx + R * 0.1), Y(cy - R * 0.2)], 200, 250, fill=(255, 255, 255), width=max(3, int(R * 0.08)))
        if hw == "miner":
            d.ellipse([X(cx - R * 0.2), Y(cy - R * 0.95), X(cx + R * 0.2), Y(cy - R * 0.55)], fill=(255, 250, 200), outline=ink, width=ow)
            glow(img, cx, cy - R * 0.75, R * 0.8, (255, 240, 180), 0.7)
    elif hw == "cap":
        d.chord([X(cx - R * 1.02), Y(cy - R * 1.1), X(cx + R * 1.02), Y(cy + R * 0.45)], 180, 360, fill=hcol, outline=ink, width=ow)
        d.polygon([P(cx + facing * R * 0.2, cy - R * 0.36), P(cx + facing * R * 1.45, cy - R * 0.3), P(cx + facing * R * 1.2, cy - R * 0.18), P(cx + facing * R * 0.2, cy - R * 0.2)], fill=mix(hcol, (0, 0, 0), 0.2), outline=ink)
    elif hw == "beanie":
        d.chord([X(cx - R * 1.03), Y(cy - R * 1.15), X(cx + R * 1.03), Y(cy + R * 0.4)], 180, 360, fill=hcol, outline=ink, width=ow)
        d.rectangle([X(cx - R * 1.03), Y(cy - R * 0.45), X(cx + R * 1.03), Y(cy - R * 0.3)], fill=mix(hcol, (255, 255, 255), 0.15))
    elif hw == "hat":
        d.ellipse([X(cx - R * 1.35), Y(cy - R * 0.58), X(cx + R * 1.35), Y(cy - R * 0.32)], fill=hcol, outline=ink, width=ow)
        d.rounded_rectangle([X(cx - R * 0.8), Y(cy - R * 1.35), X(cx + R * 0.8), Y(cy - R * 0.45)], radius=int(R * 0.2), fill=hcol, outline=ink, width=ow)
    elif hw == "space":
        d.ellipse([X(cx - R * 1.28), Y(cy - R * 1.28), X(cx + R * 1.28), Y(cy + R * 1.28)], outline=hcol, width=int(R * 0.24))
        vis = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); vd = ImageDraw.Draw(vis)
        vd.ellipse([X(cx - R * 1.16), Y(cy - R * 1.16), X(cx + R * 1.16), Y(cy + R * 1.16)], fill=(180, 210, 255, 50))
        vd.arc([X(cx - R * 1.0), Y(cy - R * 1.0), X(cx + R * 0.6), Y(cy + R * 0.6)], 200, 250, fill=(255, 255, 255, 170), width=int(R * 0.1))
        lay.alpha_composite(vis); d = ImageDraw.Draw(lay)
        d.ellipse([X(cx - R * 1.4), Y(cy - R * 1.4), X(cx + R * 1.4), Y(cy + R * 1.4)], outline=ink, width=ow)
    elif hw == "hood":
        d.chord([X(cx - R * 1.1), Y(cy - R * 1.12), X(cx + R * 1.1), Y(cy + R * 1.1)], 150, 390, fill=hcol, outline=ink, width=ow)
    a = lay.getchannel("A")
    if silhouette:
        sil = Image.new("RGBA", (bw, bh), (18, 18, 26, 255)); sil.putalpha(a)
        if rim:
            off = Image.new("L", (bw, bh), 0); off.paste(a, (int(-facing * 9), -7))
            rl = Image.new("RGBA", (bw, bh), rim + (255,)); rl.putalpha(ImageChops.subtract(a, off)); sil.alpha_composite(rl)
        lay = sil
    elif light:
        off = Image.new("L", (bw, bh), 0); off.paste(a, (int(-light_side * 6), 4))
        rim_a = ImageChops.subtract(a, off).point(lambda v: int(v * 0.55))
        rl = Image.new("RGBA", (bw, bh), tuple(light) + (255,)); rl.putalpha(rim_a); lay.alpha_composite(rl)
    _paste(img, lay, bx0, by0)
    return dict(hands=hands, head=(cx, cy), head_r=R)


def _span(poly, y):
    """Left and right x of a closed polygon at height y (for clipping stripes and belts to the body)."""
    xs = []
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    return (min(xs), max(xs)) if len(xs) >= 2 else None


def _chaikin(pts, n=2):
    """Round off a closed polygon's corners (Chaikin's corner cutting)."""
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1), (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        pts = out
    return pts


def _figure(d, x, fy, h, L, pose="stand", facing=1, t=0.0, walk=None, sil=None, scale_head=1.0, expression="neutral",
            canvas=None, ox=0, oy=0, recoil=0.0, travel=None):
    """Draw ONE person in the channel's figure design onto ImageDraw d (coordinates already local: ox, oy subtracted).
    Used by BOTH ST.person (colour, ink lines, face) and ST.crowd (sil=colour: one flat dark tone, no lines), so
    featured people and crowds are always the same design. Returns (hands, head centre, head radius, body polygon)."""
    X = lambda v: v - ox
    Y = lambda v: v - oy
    P = lambda px, py: (px - ox, py - oy)
    col = (lambda c: sil) if sil else (lambda c: c)
    ink = sil if sil else INK
    ow = 0 if sil else max(3, int(h * 0.008))
    hr = h * 0.112 * scale_head
    skin = col(L["skin"]); sk_d = col(mix(L["skin"], (90, 40, 20), 0.3))
    shirt = L["shirt"]; trous = L["trousers"]
    coat = L.get("coat"); dress = L.get("dress", False)
    # pose can be a name, or (pose_a, pose_b, k) from ST.act(): a smooth blend between two poses (k may go slightly
    # below 0 or above 1 for anticipation and overshoot)
    if isinstance(pose, tuple): pa, pb, kb = pose
    else: pa, pb, kb = pose, pose, 1.0
    pose = pb if kb >= 0.5 else pa                                    # the pose that decides legs, hands and drawing order
    kneel = pose == "kneel"
    kneel_amt = lerp(1.0 if pa == "kneel" else 0.0, 1.0 if pb == "kneel" else 0.0, clamp(kb))
    seed = L.get("seed", 0)
    bob = math.sin(t * 2.2 + seed) * h * 0.004
    breath = (math.sin(t * 2.6 + seed * 1.3) * 0.5 + 0.5) * h * 0.005    # shoulders rise and fall (breathing)
    if walk is None and pose in ("run", "walk"):
        amp_ = 0.55 if pose == "run" else 0.32
        if travel is not None:                                        # legs locked to the ground: a planted foot never slides
            sig_ = 0.4 if pose == "run" else 0.6                       # share of the cycle a foot is on the ground
            walk = 2 * math.pi * abs(travel) * sig_ / (2 * 0.2 * h * math.sin(amp_))
        else:
            walk = t * (7.5 if pose == "run" else 4.2)                # on the spot (only for a treadmill-style shot)
            _MOTION_WARN.add(f"{pose} pose with no travel= (legs move but the person doesn't)")
    run_amt = lerp(1.0 if pa == "run" else 0.0, 1.0 if pb == "run" else 0.0, clamp(kb))
    lean = 0.09 * run_amt * facing - recoil * 0.11 * facing           # recoil: thrown back by a blast or a shock
    drop = h * 0.13 * kneel_amt + recoil * h * 0.03                    # ... and squashed down a little
    S = fy - h * 0.80 + bob + drop - breath                           # top of the shoulders
    hipY = fy - h * 0.36 + bob + drop * 0.9
    hx = x + lean * h * 0.45                                          # chest centre (leans forward when running)
    bx = x + lean * h * 0.2                                           # hip centre
    nod = math.sin(t * 1.9 + seed * 0.7 + 0.8) * h * 0.003 - recoil * h * 0.012   # the head lags the body slightly
    cx, cy = hx + lean * h * 0.18 + facing * h * 0.006 - recoil * facing * h * 0.02, S - hr * 1.08 + nod  # head centre
    sw = h * 0.135
    lw_top, lw_bot = h * 0.062, h * 0.045                             # trouser leg widths
    hem = fy - h * (0.2 if (coat or dress) else 0.33) + bob + (drop * 0.9 if not dress else drop * 0.6)
    if kneel and coat: hem = hipY + h * 0.05

    # ---------- legs ----------
    def leg(side, ph, near):
        a = (math.sin(walk + ph) * (0.55 if pose == "run" else 0.32)) if walk is not None else 0.0
        hip = (bx + side * h * 0.048, hipY)
        if kneel_amt > 0.02:                                           # kneeling, or going down / getting up: blend the legs
            if near: kk = (hip[0] + facing * h * 0.15, hipY + h * 0.02); kf = (kk[0] + facing * h * 0.01, fy)
            else: kk = (hip[0] - facing * h * 0.01, fy - h * 0.02); kf = (kk[0] - facing * h * 0.15, fy - h * 0.01)
            sf = (x + side * h * 0.05, fy)                             # standing foot
            sk = ((hip[0] + sf[0]) / 2 + facing * h * 0.004, (hipY + fy) / 2)
            k_ = clamp(kneel_amt)
            knee = (lerp(sk[0], kk[0], k_), lerp(sk[1], kk[1], k_)); foot = (lerp(sf[0], kf[0], k_), lerp(sf[1], kf[1], k_))
        else:
            if walk is not None:
                # stride: on the ground the foot moves back at EXACTLY the body's speed (no sliding), then swings forward
                runs = pose == "run"
                Ls = h * 0.2 * math.sin(0.55 if runs else 0.32); sig = 0.4 if runs else 0.6
                u_ = ((walk + ph) / (2 * math.pi)) % 1.0
                if u_ < sig: off = Ls * (1 - 2 * u_ / sig); lift = 0.0
                else:
                    v_ = (u_ - sig) / (1 - sig); off = -Ls + 2 * Ls * ease(v_)
                    lift = math.sin(math.pi * v_) * h * (0.08 if runs else 0.035)
                a = math.asin(clamp(off / (h * 0.2), -1, 1))
            else:
                off, lift = 0.0, 0.0
            fx_ = x + side * h * 0.05 + facing * off
            knee = ((hip[0] + fx_) / 2 + facing * (abs(a) * h * 0.06 + h * 0.004), (hipY + fy) / 2 - lift * 0.4)
            foot = (fx_, fy - lift)
        c = col(trous if near else mix(trous, (0, 0, 0), 0.2))
        if dress and not sil: c = col(mix(L["skin"], (40, 30, 40), 0.55) if L.get("tights", True) else L["skin"])
        for w_, cc in (((lw_top + 2 * ow, lw_bot + 2 * ow), ink), ((lw_top, lw_bot), c)):
            d.line([P(*hip), P(*knee)], fill=cc, width=int(w_[0]), joint="curve")
            d.line([P(*knee), P(*foot)], fill=cc, width=int(w_[1]), joint="curve")
            rr = w_[0] / 2; d.ellipse([X(knee[0] - rr * 0.9), Y(knee[1] - rr * 0.9), X(knee[0] + rr * 0.9), Y(knee[1] + rr * 0.9)], fill=cc)
        # shoe: a rounded wedge pointing the way the person faces
        fx0, fy0 = foot; L_ = h * 0.085; Hs = h * 0.036
        shoe = _chaikin([(fx0 - facing * L_ * 0.35, fy0 - Hs), (fx0 + facing * L_ * 0.25, fy0 - Hs * 0.95), (fx0 + facing * L_ * 0.72, fy0 - Hs * 0.35),
                         (fx0 + facing * L_ * 0.7, fy0 + Hs * 0.15), (fx0 - facing * L_ * 0.38, fy0 + Hs * 0.15)], 2)
        d.polygon([P(*p) for p in shoe], fill=col(L["shoes"]), outline=ink if ow else None, width=ow)
        if not sil: d.line([P(fx0 - facing * L_ * 0.3, fy0 + Hs * 0.05), P(fx0 + facing * L_ * 0.66, fy0 + Hs * 0.05)], fill=(30, 26, 24), width=max(2, ow))
    leg(-facing, 0.0, False); leg(facing, math.pi, True)

    # ---------- arms ----------
    def angles(p_):
        fa, fb, ba, bb = ARM.get(p_, ARM["stand"])
        if walk is not None and p_ in ("run", "walk"):
            fa += math.sin(walk) * (45 if p_ == "run" else 22); ba -= math.sin(walk) * (45 if p_ == "run" else 22)
        elif p_ not in ("hands_head", "cover_mouth", "arms_crossed", "carry"):    # idle: arms drift a little, never frozen
            fa += math.sin(t * 1.7 + seed) * 4; ba += math.sin(t * 1.5 + seed + 2) * 4
        if p_ == "wave": fb += math.sin(t * 9) * 25
        fa += recoil * 35; ba += recoil * 25                          # arms fly up and back on a recoil
        return fa, fb, ba, bb
    both_front = pose in ("hands_head", "carry", "arms_crossed", "reach", "cover_mouth")
    hands = {}

    def arm_geo(name, sa, eb, pose=pose):
        side = facing if name == "front" else -facing
        sx, sy = hx + side * sw * 0.86, S + h * 0.035
        la, lb = h * 0.16, h * 0.145
        a1 = math.radians(sa); a2 = math.radians(sa + eb)
        ex, ey = sx + facing * la * math.sin(a1), sy + la * math.cos(a1)
        wx, wy = ex + facing * lb * math.sin(a2), ey + lb * math.cos(a2)
        if pose == "hands_head": ex, ey = sx + side * h * 0.075, sy + h * 0.05; wx, wy = cx + side * hr * 0.92, cy - hr * 0.15
        if pose == "arms_crossed": ex, ey = sx + side * h * 0.015, sy + la * 0.85; wx, wy = hx - side * sw * 0.35, ey - la * 0.18
        if pose == "cover_mouth" and name == "front": ex, ey = sx + facing * h * 0.05, sy + la * 0.82; wx, wy = cx + facing * hr * 0.4, cy + hr * 0.62
        if pose == "carry": ex, ey = sx + facing * h * 0.05, sy + la * 0.9; wx, wy = hx + facing * sw * 1.5, S + h * 0.2
        return (sx, sy), (ex, ey), (wx, wy)

    def draw_arm(name, geo, shade):
        (sx, sy), (ex, ey), (wx, wy) = geo
        c = col(mix(shirt, (0, 0, 0), shade))
        wu, wf = h * 0.058, h * 0.046
        for (a_, b_), cc in ((( wu + 2 * ow, wf + 2 * ow), ink), ((wu, wf), c)):
            d.line([P(sx, sy), P(ex, ey)], fill=cc, width=int(a_), joint="curve")
            d.line([P(ex, ey), P(wx, wy)], fill=cc, width=int(b_), joint="curve")
            r1 = a_ / 2; d.ellipse([X(sx - r1), Y(sy - r1), X(sx + r1), Y(sy + r1)], fill=cc)
            r2 = (a_ + b_) / 4; d.ellipse([X(ex - r2), Y(ey - r2), X(ex + r2), Y(ey + r2)], fill=cc)
        if not sil:                                                    # cuff
            ang = math.atan2(wy - ey, wx - ex); px_, py_ = -math.sin(ang), math.cos(ang)
            cxx, cyy = wx - math.cos(ang) * h * 0.012, wy - math.sin(ang) * h * 0.012
            d.line([P(cxx - px_ * wf * 0.5, cyy - py_ * wf * 0.5), P(cxx + px_ * wf * 0.5, cyy + py_ * wf * 0.5)], fill=INK, width=max(2, ow - 1))
        # mitten hand with a thumb
        ang = math.atan2(wy - ey, wx - ex)
        hxp, hyp = wx + math.cos(ang) * h * 0.022, wy + math.sin(ang) * h * 0.022
        rr = h * 0.026
        d.ellipse([X(hxp - rr), Y(hyp - rr * 1.1), X(hxp + rr), Y(hyp + rr * 1.1)], fill=skin, outline=ink if ow else None, width=ow)
        tx, ty = hxp + facing * rr * 0.75, hyp - rr * 0.35
        d.ellipse([X(tx - rr * 0.45), Y(ty - rr * 0.45), X(tx + rr * 0.45), Y(ty + rr * 0.45)], fill=skin, outline=ink if ow else None, width=max(1, ow - 1) if ow else 0)
        if pose == "point" and name == "front":
            fx2, fy2 = hxp + facing * rr * 2.1, hyp - rr * 0.2
            d.line([P(hxp, hyp), P(fx2, fy2)], fill=ink, width=int(rr * 0.85) + 2 * ow); d.line([P(hxp, hyp), P(fx2, fy2)], fill=skin, width=int(rr * 0.85))
        hands[name] = (hxp, hyp)

    def geo_for(p_):
        fa, fb, ba, bb = angles(p_)
        return arm_geo("back", ba, bb, p_), arm_geo("front", fa, fb, p_)
    if pa == pb or kb >= 1.0 and kb <= 1.0:
        back, front = geo_for(pb if kb >= 0.5 else pa)
    else:                                                             # blend every joint between the two poses
        (b0, f0), (b1, f1) = geo_for(pa), geo_for(pb)
        mixp = lambda g0, g1: tuple((lerp(p0[0], p1[0], kb), lerp(p0[1], p1[1], kb)) for p0, p1 in zip(g0, g1))
        back, front = mixp(b0, b1), mixp(f0, f1)
    if not both_front: draw_arm("back", back, 0.22)

    # ---------- long hair behind the body ----------
    hc = L["hair"]; hs = L["hair_style"]; hw_ = L.get("head")
    if hs == "long" and hw_ in (None, "cap", "hat", "beanie"):
        d.rounded_rectangle([X(cx - hr * 1.02), Y(cy - hr * 0.3), X(cx + hr * 1.02), Y(S + hr * 1.0)], radius=int(hr * 0.5), fill=col(hc), outline=ink if ow else None, width=ow)

    # ---------- torso: rounded shoulders, chest, waist, hips, hem ----------
    waistY = fy - h * 0.47 + bob + drop
    hemw = h * (0.13 if coat else (0.19 if dress else 0.105))
    chest = sw * 0.95; waist = h * (0.092 if not coat else 0.105)
    side_pts = lambda sd: [(hx + sd * sw * 0.45, S - h * 0.008), (hx + sd * sw * 0.92, S + h * 0.012), (hx + sd * sw * 1.02, S + h * 0.06),
                           (hx + sd * chest, S + h * 0.14), ((hx + bx) / 2 + sd * waist, waistY), (bx + sd * hemw, hem)]
    right = side_pts(1); left = side_pts(-1)
    body = _chaikin(right + left[::-1], 2)
    d.polygon([P(*p) for p in body], fill=col(shirt), outline=ink if ow else None, width=ow)
    if not sil and canvas is not None:
        # cel shadow down the far side of the body, following its curve
        far = -facing
        sh = [((hx + bx) / 2 + far * waist * 0.15, S + h * 0.02)] + [(px - far * h * 0.0, py) for px, py in (left if far < 0 else right)[1:]] + [(bx + far * hemw * 0.3, hem)]
        sh = [(px if (px - hx) * far > 0 else hx + far * sw * 0.25, py) for px, py in sh]
        m = Image.new("L", canvas.size, 0); ImageDraw.Draw(m).polygon([P(*p) for p in body], fill=255)
        s2 = Image.new("L", canvas.size, 0); ImageDraw.Draw(s2).polygon([P(*p) for p in _chaikin(sh, 2)], fill=255)
        shade = Image.new("RGBA", canvas.size, mix(shirt, (20, 10, 30), 0.2) + (255,)); shade.putalpha(ImageChops.multiply(m, s2))
        canvas.alpha_composite(shade)
        d = ImageDraw.Draw(canvas)
        d.polygon([P(*p) for p in body], outline=INK, width=ow)
        cl = hx + facing * sw * 0.14                                 # centre line (3/4 view: shifted to the facing side)
        if L.get("vest"):
            vc = L.get("vest_col", (255, 150, 30))
            vest = _chaikin([(hx - sw * 0.55, S + h * 0.04), (hx + sw * 0.55, S + h * 0.04), (hx + chest * 0.9, S + h * 0.14),
                             ((hx + bx) / 2 + waist * 0.95, waistY), (bx + hemw * 0.95, hem - ow), (bx - hemw * 0.95, hem - ow),
                             ((hx + bx) / 2 - waist * 0.95, waistY), (hx - chest * 0.9, S + h * 0.14)], 1)
            d.polygon([P(*p) for p in vest], fill=vc, outline=INK, width=max(2, ow - 1))
            for f_ in (0.45, 0.72):
                yy = lerp(S + h * 0.05, hem, f_)
                sp_a, sp_b = _span(vest, yy - h * 0.009), _span(vest, yy + h * 0.009)
                if sp_a and sp_b:
                    m_ = max(3, ow)
                    d.polygon([P(sp_a[0] + m_, yy - h * 0.009), P(sp_a[1] - m_, yy - h * 0.009), P(sp_b[1] - m_, yy + h * 0.009), P(sp_b[0] + m_, yy + h * 0.009)], fill=(236, 238, 240))
        # collar / neckline
        if coat or L.get("tie") or L.get("collar", True):
            v = [(cx - hr * 0.55, S - h * 0.004), (cl, S + h * (0.12 if (coat or L.get("tie")) else 0.06)), (cx + hr * 0.55, S - h * 0.004)]
            under = (236, 236, 232) if (coat or L.get("tie")) else mix(shirt, (255, 255, 255), 0.3)
            d.polygon([P(*p) for p in v], fill=under, outline=INK, width=max(2, ow - 1))
            if L.get("tie"):
                d.polygon([P(cl, S + h * 0.012), P(cl - h * 0.016, S + h * 0.06), P(cl, S + h * 0.15), P(cl + h * 0.016, S + h * 0.06)], fill=(170, 40, 40), outline=INK)
        if coat:
            d.line([P(cl, S + h * 0.12), P(bx + facing * sw * 0.14, hem)], fill=INK, width=max(2, ow - 1))
            for k in range(3):
                by_ = S + h * (0.16 + 0.07 * k); d.ellipse([X(cl - facing * h * 0.02 - 4), Y(by_ - 4), X(cl - facing * h * 0.02 + 4), Y(by_ + 4)], fill=INK)
        elif not dress and not L.get("vest"):
            for k in range(2):
                by_ = S + h * (0.11 + 0.08 * k); d.ellipse([X(cl - 3), Y(by_ - 3), X(cl + 3), Y(by_ + 3)], fill=mix(shirt, (0, 0, 0), 0.45))
        if not coat and not dress:                                   # belt where the shirt meets the trousers
            sp = _span(body, hem - h * 0.014)
            if sp: d.line([P(sp[0] + ow, hem - h * 0.014), P(sp[1] - ow, hem - h * 0.014)], fill=mix(trous, (0, 0, 0), 0.4), width=max(3, int(h * 0.016)))
        if L.get("dirty"):
            for k in range(4): d.ellipse([X(hx - sw * 0.5 + k * sw * 0.3), Y(S + h * (0.12 + 0.06 * (k % 2))), X(hx - sw * 0.38 + k * sw * 0.3), Y(S + h * (0.14 + 0.06 * (k % 2)))], fill=(70, 60, 50))
    if both_front: draw_arm("back", back, 0.12)

    # ---------- neck and head ----------
    nw = hr * 0.38
    d.rounded_rectangle([X(cx - nw), Y(cy + hr * 0.55), X(cx + nw), Y(S + h * 0.012)], radius=int(nw * 0.4), fill=sk_d, outline=ink if ow else None, width=ow)
    if hs == "curly" and hw_ is None:
        for k in range(10):
            a_ = math.pi * 0.95 + k * math.pi * 1.1 / 9
            px, py = cx + hr * 0.9 * math.cos(a_), cy + hr * 0.92 * math.sin(a_) - hr * 0.08
            d.ellipse([X(px - hr * 0.38), Y(py - hr * 0.38), X(px + hr * 0.38), Y(py + hr * 0.38)], fill=col(hc), outline=ink if ow else None, width=ow)
    ex_ = cx - facing * hr * 0.88                                     # one ear, on the far side of the face (3/4 view)
    d.ellipse([X(ex_ - hr * 0.17), Y(cy - hr * 0.08), X(ex_ + hr * 0.17), Y(cy + hr * 0.32)], fill=skin, outline=ink if ow else None, width=ow)
    head = _chaikin([(cx - hr * 0.98, cy - hr * 0.2), (cx - hr * 0.9, cy - hr * 0.95), (cx, cy - hr * 1.12), (cx + hr * 0.9, cy - hr * 0.95),
                     (cx + hr * 0.98, cy - hr * 0.2), (cx + hr * 0.8 + facing * hr * 0.05, cy + hr * 0.6), (cx + facing * hr * 0.18, cy + hr * 1.0),
                     (cx - hr * 0.8 + facing * hr * 0.05, cy + hr * 0.6)], 2)
    d.polygon([P(*p) for p in head], fill=skin, outline=ink if ow else None, width=ow)
    if not sil and canvas is not None:
        m = Image.new("L", canvas.size, 0); ImageDraw.Draw(m).polygon([P(*p) for p in head], fill=255)
        s2 = Image.new("L", canvas.size, 0); sd2 = ImageDraw.Draw(s2)
        edge = cx - facing * hr * 0.42
        if facing > 0: sd2.rectangle([X(cx - hr * 1.5), Y(cy - hr * 1.5), X(edge), Y(cy + hr * 1.5)], fill=255)
        else: sd2.rectangle([X(edge), Y(cy - hr * 1.5), X(cx + hr * 1.5), Y(cy + hr * 1.5)], fill=255)
        sd2.rectangle([X(cx - hr * 1.5), Y(cy + hr * 0.62), X(cx + hr * 1.5), Y(cy + hr * 1.5)], fill=255)   # under the jaw
        shade = Image.new("RGBA", canvas.size, sk_d + (150,)); shade.putalpha(ImageChops.multiply(m, s2).point(lambda v: v * 150 // 255))
        canvas.alpha_composite(shade); d = ImageDraw.Draw(canvas)
        d.polygon([P(*p) for p in head], outline=INK, width=ow)
    hcol = col(hc)
    if hw_ in (None, "cap", "hat", "beanie") and hs != "bald":
        if hs in ("short", "side", "bun", "long"):
            cap_ = _chaikin([(cx - hr * 1.02, cy - hr * 0.05), (cx - hr * 0.98, cy - hr * 0.95), (cx, cy - hr * 1.22), (cx + hr * 0.98, cy - hr * 0.95),
                             (cx + hr * 1.02, cy - hr * 0.05), (cx + facing * hr * 0.6, cy - hr * 0.55), (cx - facing * hr * 0.2, cy - hr * 0.62)], 2)
            d.polygon([P(*p) for p in cap_], fill=hcol, outline=ink if ow else None, width=ow)
            if hs == "side": d.polygon([P(cx - facing * hr * 0.3, cy - hr * 0.6), P(cx + facing * hr * 0.95, cy - hr * 0.35), P(cx + facing * hr * 0.8, cy - hr * 0.8)], fill=hcol)
            if hs == "bun": d.ellipse([X(cx - hr * 0.42), Y(cy - hr * 1.62), X(cx + hr * 0.42), Y(cy - hr * 0.85)], fill=hcol, outline=ink if ow else None, width=ow)
            if not sil: d.arc([X(cx - hr * 0.7), Y(cy - hr * 1.05), X(cx + hr * 0.2), Y(cy - hr * 0.35)], 200, 255, fill=mix(hc, (255, 255, 255), 0.4), width=max(2, ow))
        elif hs == "curly":
            for k in range(7):
                a_ = math.pi + (k + 0.5) * math.pi / 7
                px, py = cx + hr * 0.68 * math.cos(a_), cy + hr * 0.78 * math.sin(a_) - hr * 0.15
                d.ellipse([X(px - hr * 0.36), Y(py - hr * 0.36), X(px + hr * 0.36), Y(py + hr * 0.36)], fill=hcol)

    # ---------- face ----------
    if not sil:
        ex0 = cx + facing * hr * 0.2
        blink = ((t * 0.5 + seed * 0.37) % 3.2) < 0.08
        ey = cy + hr * 0.08; es = hr * 0.19
        for side in (-1, 1):
            exx = ex0 + side * hr * 0.36 * (0.82 if side == -facing else 1.0)
            if expression == "relieved" or blink:
                d.arc([X(exx - es), Y(ey - es * 0.6), X(exx + es), Y(ey + es * 0.8)], 200 if expression == "relieved" else 10, 340 if expression == "relieved" else 170, fill=INK, width=max(3, ow))
            else:
                big = 1.25 if expression == "shocked" else (0.75 if expression in ("focused", "determined") else 1.0)
                d.ellipse([X(exx - es), Y(ey - es * 1.22 * big), X(exx + es), Y(ey + es * 1.22 * big)], fill=(255, 255, 255), outline=INK, width=max(2, ow - 1))
                prr = es * (0.5 if expression == "shocked" else 0.64); px = exx + facing * es * 0.3
                d.ellipse([X(px - prr), Y(ey - prr * 1.1), X(px + prr), Y(ey + prr * 1.1)], fill=(30, 26, 30))
                d.ellipse([X(px - prr * 0.62), Y(ey - prr * 0.92), X(px - prr * 0.05), Y(ey - prr * 0.32)], fill=(255, 255, 255))
            by = ey - es * (2.1 if expression in ("shocked", "worried", "sad") else 1.75)
            tilt = {"worried": 0.35, "sad": 0.45, "determined": -0.4, "focused": -0.25, "shocked": 0.1}.get(expression, 0.0)
            inner = exx - side * es; outer = exx + side * es * 1.2
            d.line([P(outer, by + tilt * es * 0.8), P(inner, by - tilt * es * 0.8)], fill=mix(hc, (0, 0, 0), 0.35), width=max(3, int(hr * 0.11)))
        if L.get("glasses"):
            for side in (-1, 1):
                exx = ex0 + side * hr * 0.36
                d.ellipse([X(exx - es * 1.45), Y(ey - es * 1.45), X(exx + es * 1.45), Y(ey + es * 1.45)], outline=INK, width=max(2, ow - 1))
        nx = ex0 + facing * hr * 0.1                                   # nose
        d.line([P(nx, ey + hr * 0.12), P(nx + facing * hr * 0.16, ey + hr * 0.34), P(nx, ey + hr * 0.38)], fill=sk_d, width=max(2, ow))
        for side in (-1, 1):                                            # cheeks
            bxx = ex0 + side * hr * 0.5
            d.ellipse([X(bxx - hr * 0.14), Y(ey + hr * 0.32), X(bxx + hr * 0.14), Y(ey + hr * 0.44)], fill=mix(L["skin"], (240, 110, 100), 0.35))
        my = cy + hr * 0.6; mx = ex0
        if expression == "shocked": d.ellipse([X(mx - hr * 0.14), Y(my - hr * 0.12), X(mx + hr * 0.14), Y(my + hr * 0.22)], fill=(90, 30, 30), outline=INK, width=max(2, ow - 1))
        elif expression == "worried": d.ellipse([X(mx - hr * 0.1), Y(my - hr * 0.05), X(mx + hr * 0.1), Y(my + hr * 0.11)], fill=(90, 30, 30))
        elif expression == "sad": d.arc([X(mx - hr * 0.22), Y(my), X(mx + hr * 0.22), Y(my + hr * 0.26)], 200, 340, fill=INK, width=max(3, ow))
        elif expression in ("relieved", "neutral"): d.arc([X(mx - hr * 0.2), Y(my - hr * 0.16), X(mx + hr * 0.2), Y(my + hr * 0.1)], 20, 160, fill=INK, width=max(3, ow))
        else: d.line([P(mx - hr * 0.16, my + hr * 0.04), P(mx + hr * 0.16, my + hr * 0.02)], fill=INK, width=max(3, ow))
        if L.get("moustache") and expression != "shocked": d.chord([X(mx - hr * 0.26), Y(my - hr * 0.24), X(mx + hr * 0.26), Y(my + hr * 0.04)], 180, 360, fill=mix(hc, (0, 0, 0), 0.2))
        if L.get("dirty"):
            for k in range(3): d.ellipse([X(cx - hr * 0.5 + k * hr * 0.4), Y(cy + hr * 0.38), X(cx - hr * 0.36 + k * hr * 0.4), Y(cy + hr * 0.48)], fill=(80, 70, 60, 130))

    # ---------- headgear ----------
    hgc = col(L.get("head_col", (250, 200, 40)))
    o_ = ink if ow else None
    if hw_ in ("hardhat", "miner", "fire", "helmet_mil"):
        d.chord([X(cx - hr * 1.12), Y(cy - hr * 1.36), X(cx + hr * 1.12), Y(cy + hr * 0.4)], 180, 360, fill=hgc, outline=o_, width=ow)
        d.rounded_rectangle([X(cx - hr * 1.32), Y(cy - hr * 0.5), X(cx + hr * 1.32), Y(cy - hr * 0.3)], radius=int(hr * 0.08), fill=col(mix(L.get("head_col", (250, 200, 40)), (0, 0, 0), 0.15)), outline=o_, width=ow)
        if not sil: d.arc([X(cx - hr * 0.8), Y(cy - hr * 1.2), X(cx + hr * 0.1), Y(cy - hr * 0.3)], 200, 250, fill=(255, 255, 255), width=max(3, int(hr * 0.1)))
        if hw_ == "miner" and not sil:
            d.ellipse([X(cx - hr * 0.22), Y(cy - hr * 1.05), X(cx + hr * 0.22), Y(cy - hr * 0.6)], fill=(255, 250, 200), outline=INK, width=ow)
    elif hw_ == "cap":
        d.chord([X(cx - hr * 1.04), Y(cy - hr * 1.22), X(cx + hr * 1.04), Y(cy + hr * 0.36)], 180, 360, fill=hgc, outline=o_, width=ow)
        d.polygon([P(cx + facing * hr * 0.2, cy - hr * 0.44), P(cx + facing * hr * 1.5, cy - hr * 0.36), P(cx + facing * hr * 1.25, cy - hr * 0.22), P(cx + facing * hr * 0.2, cy - hr * 0.26)], fill=col(mix(L.get("head_col", (60, 60, 60)), (0, 0, 0), 0.2)), outline=o_)
    elif hw_ == "beanie":
        d.chord([X(cx - hr * 1.05), Y(cy - hr * 1.26), X(cx + hr * 1.05), Y(cy + hr * 0.32)], 180, 360, fill=hgc, outline=o_, width=ow)
        d.rectangle([X(cx - hr * 1.05), Y(cy - hr * 0.54), X(cx + hr * 1.05), Y(cy - hr * 0.36)], fill=col(mix(L.get("head_col", (60, 60, 60)), (255, 255, 255), 0.15)))
    elif hw_ == "hat":
        d.ellipse([X(cx - hr * 1.55), Y(cy - hr * 0.66), X(cx + hr * 1.55), Y(cy - hr * 0.36)], fill=hgc, outline=o_, width=ow)
        d.rounded_rectangle([X(cx - hr * 0.85), Y(cy - hr * 1.5), X(cx + hr * 0.85), Y(cy - hr * 0.54)], radius=int(hr * 0.2), fill=hgc, outline=o_, width=ow)
    elif hw_ == "space":
        d.ellipse([X(cx - hr * 1.38), Y(cy - hr * 1.42), X(cx + hr * 1.38), Y(cy + hr * 1.3)], outline=hgc, width=int(hr * 0.26))
        if not sil: d.arc([X(cx - hr * 1.0), Y(cy - hr * 1.05), X(cx + hr * 0.6), Y(cy + hr * 0.6)], 200, 250, fill=(255, 255, 255), width=int(hr * 0.12))
    elif hw_ == "hood":
        d.chord([X(cx - hr * 1.15), Y(cy - hr * 1.25), X(cx + hr * 1.15), Y(cy + hr * 1.1)], 150, 390, fill=hgc, outline=o_, width=ow)

    draw_arm("front", front, 0.0)
    return hands, (cx, cy), hr, body


def person(img, x, fy, h, L=None, pose="stand", expression="neutral", facing=1, t=0.0, walk=None, silhouette=False,
           rim=(255, 200, 140), shadow=True, scale_head=1.0, light=None, light_side=-1, recoil=0.0, travel=None):
    """A character in the channel's figure design, the SAME design ST.crowd uses (rebuilt 10 Dec 2026 at the user's
    request): real proportions, rounded shoulders, a shaped torso (chest, waist, hips), collar, buttons and belt (or a
    coat, dress, hi-vis vest, tie), tapered sleeves with cuffs and mitten hands, tapered trousers and proper shoes, a
    3/4 head with a jaw, one ear, nose, cheeks and expressions, and role headgear. Cel shadow on the far side, ink
    outlines, and an inner rim light from the scene's key light. silhouette=True gives exactly the crowd look.
    Standing on (x, fy), h tall (350-500 px for featured characters). Returns dict(hands, head, head_r).
    (The old big-head chibi is ST.person_chibi, kept only for old shot files.)"""
    L = L or look()
    if "dress" not in L: L = dict(L, dress=(L.get("hair_style") in ("long", "bun") and L.get("trousers") == L.get("shirt")))
    pad = int(h * 0.6)
    bx0, by0 = int(x - pad), int(fy - h * 1.3)
    bw, bh = 2 * pad, int(h * 1.4)
    lay = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if shadow and not silhouette: contact_shadow(img, x, fy + 2, h * 0.38, 120)
    if silhouette:
        hands, head, hr, _ = _figure(d, x, fy, h, L, pose, facing, t, walk, sil=(22, 22, 30), scale_head=scale_head, ox=bx0, oy=by0,
                                     recoil=recoil, travel=travel)
        a = lay.getchannel("A")
        if rim:
            off = Image.new("L", (bw, bh), 0); off.paste(a, (-2, -2))
            rl = Image.new("RGBA", (bw, bh), rim + (255,)); rl.putalpha(ImageChops.subtract(a, off).point(lambda v: int(v * 0.75))); lay.alpha_composite(rl)
    else:
        hands, head, hr, _ = _figure(d, x, fy, h, L, pose, facing, t, walk, sil=None, scale_head=scale_head, expression=expression,
                                     recoil=recoil, travel=travel,
                                     canvas=lay, ox=bx0, oy=by0)
        arr = np.asarray(lay).copy()
        ow = max(3, int(h * 0.008))
        a0 = (arr[..., 3] > 127).astype(np.uint8) * 255                  # everything that belongs to the figure
        a0 = cv2.morphologyEx(a0, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        ring = cv2.dilate(a0, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ow + 1, 2 * ow + 1)))
        ring = cv2.GaussianBlur(ring, (3, 3), 0)
        base = np.zeros_like(arr); base[..., :3] = INK; base[..., 3] = ring   # one unbroken ink contour, same width all round
        fig = arr.copy(); fig[..., 3] = np.where(arr[..., 3] > 0, 255, 0).astype(np.uint8)
        out = Image.fromarray(base, "RGBA"); out.alpha_composite(Image.fromarray(fig, "RGBA"))
        if light:                                                         # rim light, kept inside the contour
            inner = cv2.erode(a0, np.ones((2 * ow + 3, 2 * ow + 3), np.uint8))
            dx_, dy_ = int(-light_side * 3), 3
            sh = np.zeros_like(inner)
            ys, xs = slice(max(0, dy_), bh + min(0, dy_)), slice(max(0, dx_), bw + min(0, dx_))
            yd, xd = slice(max(0, -dy_), bh + min(0, -dy_)), slice(max(0, -dx_), bw + min(0, -dx_))
            sh[ys, xs] = inner[yd, xd]
            rimA = cv2.subtract(inner, sh)
            rl = Image.new("RGBA", (bw, bh), tuple(light) + (255,)); rl.putalpha(Image.fromarray((rimA.astype(np.uint16) * 90 // 255).astype(np.uint8)))
            out.alpha_composite(rl)
        lay = out
    _paste(img, lay, bx0, by0)
    SV.emit_alpha(np.asarray(lay)[..., 3], bx0, by0, on=False)          # a person in front of a fire hides its glow
    return dict(hands=hands, head=head, head_r=hr)


def crowd(img, x0, x1, fy, n, h, seed=1, t=0.0, col=(22, 22, 30), rim=(255, 200, 140), rows=2, lost=None, ghost=0.0,
          ghost_col=(245, 238, 225), fall=None, fall_t=0.0, fall_from="left", react=None, hit=None):
    """A varied crowd of silhouettes in the SAME figure design as ST.person (people in shadow or seen from a distance):
    never faces of real victims. Each person gets their own hair, hat, coat or dress, pose (arms down, raised, pointing,
    hand to the face), a slightly different dark tone and a sway; back rows are smaller and fade into the distance.
    Use about one person per 0.4 x h of width, e.g. n=12 for 960 px at h=300.
    SHOWING THE TOLL (no gore): lost=(xa, xb) marks everyone standing between xa and xb as lost (e.g. the people under a
    falling walkway). ghost=None hides them completely: use it from the moment of contact for the rest of the video
    (they are under the rubble, water or smoke). (ghost 0..1, which turned them into empty outlines, is no longer used:
    the user dropped the outlines on 10 Dec 2026.)
    The same seed always gives the same people, so the outlines stand exactly where those people stood.
    INVISIBLE KILLERS (gas, smog, cold; the user's direction, 10 Dec 2026): fall=(xa, xb) makes everyone standing
    between xa and xb collapse as fall_t goes 0 -> 1: they clutch their face, sink to their knees and tip over onto
    the ground, one after another from fall_from ("left", "right" or "random"), like the gas reaching them. Silhouettes
    only. Keep it short and cover them soon after (fog, darkness or a cut).
    REACTIONS (10 Dec 2026): react=t_react makes the crowd turn from standing to shocked poses (hands on heads, hands
    to mouths, pointing) one by one in the 0.6 s after t_react, blending smoothly. hit=(t_hit, x_hit) rocks them back
    from a blast at x_hit, nearest first and hardest."""
    r = random.Random(seed)
    bx0, by0 = int(max(0, x0 - h * 0.5)), int(max(0, fy - h * 1.4))
    bx1, by1 = int(min(W, x1 + h * 0.5)), int(min(H, fy + h * 0.1))
    if bx1 <= bx0 or by1 <= by0: return
    lay = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0))
    for row in range(rows - 1, -1, -1):
        k = 1 - row * 0.2
        fade = row / max(1, rows - 1) * 0.42 if rows > 1 else 0.0
        rl = Image.new("RGBA", lay.size, (0, 0, 0, 0)); d = ImageDraw.Draw(rl)
        m = max(1, n // rows)
        people = []
        for i in range(m):
            x = lerp(x0, x1, (i + 0.5 + r.uniform(-0.3, 0.3) + row * 0.5) / m)
            hh = h * k * r.uniform(0.86, 1.08)
            y = fy - row * h * 0.12 + r.uniform(-4, 4)
            tint = r.choice(((0, 0, 0), (40, 20, 24), (14, 24, 40), (22, 30, 18), (34, 26, 16)))
            c = mix(mix(col, tint, 0.45), (86, 92, 116), fade)
            hs = r.choice(("short", "short", "side", "curly", "long", "bun", "bald"))
            head = r.choice((None, None, None, None, "cap", "hat", "beanie"))
            Lp = dict(skin=c, hair=c, hair_style=hs, shirt=c, trousers=c, shoes=c, head=head, head_col=c,
                      coat=r.random() < 0.25, dress=(hs in ("long", "bun") and r.random() < 0.6), seed=i + row * 50)
            pose = r.choices(("stand", "stand", "stand", "point", "cover_mouth", "hands_head", "wave"), (5, 5, 5, 1, 1, 1, 1))[0]
            people.append((y, x, hh, c, Lp, pose, 1 if r.random() < 0.5 else -1))
        gl = None
        for y, x, hh, c, Lp, pose, fc in sorted(people, key=lambda p: p[0]):
            sway = math.sin(t * 1.8 + x * 0.01) * hh * 0.008
            if lost and lost[0] <= x <= lost[1]:
                if ghost is None: continue
                if gl is None: gl = Image.new("RGBA", lay.size, (0, 0, 0, 0))
                _figure(ImageDraw.Draw(gl), x, y, hh, Lp, "stand", fc, 0.0, None, sil=c + (255,), ox=bx0, oy=by0)
                continue
            if fall and fall[0] <= x <= fall[1]:
                span = max(1.0, fall[1] - fall[0])
                u = (x - fall[0]) / span if fall_from == "left" else (fall[1] - x) / span if fall_from == "right" else random.Random(int(x)).random()
                pp = clamp((fall_t - u * 0.5) / 0.5)
                if pp > 0:
                    pad_ = int(hh * 1.2)
                    tl = Image.new("RGBA", (2 * pad_, pad_ + int(hh * 0.15)), (0, 0, 0, 0))
                    _figure(ImageDraw.Draw(tl), pad_, pad_, hh, Lp, "cover_mouth" if pp < 0.2 else "kneel", fc, t, None,
                            sil=c + (255,), ox=0, oy=0)
                    ang = ease(clamp((pp - 0.3) / 0.7)) * 84 * (1 if fc < 0 else -1)
                    if abs(ang) > 0.5: tl = tl.rotate(ang, center=(pad_, pad_ - hh * 0.02), resample=Image.BILINEAR)
                    rl.alpha_composite(tl, (int(x - pad_ - bx0), int(y - pad_ - by0))) if (x - pad_ - bx0) >= 0 and (y - pad_ - by0) >= 0 \
                        else _paste(rl, tl, int(x - pad_ - bx0), int(y - pad_ - by0))
                    continue
            rc = 0.0
            if react is not None:
                rr_ = random.Random(int(x * 7 + y))
                later = rr_.choice(("hands_head", "hands_head", "cover_mouth", "point", "stand"))
                pose = act(t, [(0, pose), (react + rr_.uniform(0, 0.6), later)], dur=0.3)
            if hit is not None:
                rc = recoil_at(t, hit[0], 0.8, dist=clamp(abs(x - hit[1]) / W))
            _figure(d, x + sway, y, hh, Lp, pose, fc, t, None, sil=c + (255,), ox=bx0, oy=by0, recoil=rc)
        if gl is not None:
            ga = np.asarray(gl.getchannel("A"))
            if ghost < 1:                                               # the silhouette fades ...
                body = gl.copy(); body.putalpha(Image.fromarray((ga.astype(np.uint16) * int(255 * (1 - ghost)) // 255).astype(np.uint8)))
                rl.alpha_composite(body)
            if ghost > 0:                                               # ... into an empty outline that stays
                g_ = min(1.0, ghost)
                k_ = max(4, int(h * 0.018))
                inner = cv2.erode(ga, np.ones((k_, k_), np.uint8))
                edge = cv2.subtract(ga, inner)
                halo = cv2.subtract(cv2.dilate(ga, np.ones((5, 5), np.uint8)), ga)      # thin dark line outside, for contrast
                for m_, c_, a_ in ((halo, (20, 16, 24), 0.45), (inner, ghost_col, 0.16), (edge, ghost_col, 0.95)):
                    ol = Image.new("RGBA", lay.size, tuple(c_) + (255,))
                    ol.putalpha(Image.fromarray((m_.astype(np.uint16) * int(255 * a_ * g_) // 255).astype(np.uint8)))
                    rl.alpha_composite(ol)
        if rim:
            a = rl.getchannel("A"); off = Image.new("L", rl.size, 0); off.paste(a, (-2, -2))
            rimc = mix(rim, (120, 130, 150), fade)
            rr = Image.new("RGBA", rl.size, rimc + (255,)); rr.putalpha(ImageChops.subtract(a, off).point(lambda v: int(v * 0.75 * (1 - fade * 0.6))))
            rl.alpha_composite(rr)
        lay.alpha_composite(rl)
    img.alpha_composite(lay, (bx0, by0))
    SV.emit_alpha(np.asarray(lay)[..., 3], bx0, by0, on=False)


# ---------------- motion: fluid acting, springs, camera (added 10 Dec 2026) ----------------
_MOTION_WARN = set()


def motion_report(clear=True):
    """Problems the engine noticed while rendering (e.g. a walk/run pose used without travel=, so the legs move but
    the person stays put). Print it after rendering; the video must not be posted until it is empty."""
    out = sorted(_MOTION_WARN)
    if clear: _MOTION_WARN.clear()
    return out


def walk_x(t, t0, x0, speed, h, run=False):
    """Where a walking/running person is at time t, and how far they have gone (pass it as travel=).
    speed in px per second; a natural pace is about 0.9 x height per second walking, 2.2 x height running.
    Returns (x, travel). Before t0 they stand at x0."""
    d = max(0.0, t - t0) * speed
    return x0 + d, d

def ease_out_back(u, s_=1.7):
    """0 -> 1 with a small overshoot past 1 before settling (things that arrive with energy)."""
    u = clamp(u) - 1
    return 1 + u * u * ((s_ + 1) * u + s_)


def ease_in_out_back(u, s_=1.2):
    """Anticipation (dips a little below 0 first) and overshoot (past 1) - the classic 'cartoon' move."""
    u = clamp(u); s2 = s_ * 1.525
    if u < 0.5: return ((2 * u) ** 2 * ((s2 + 1) * 2 * u - s2)) / 2
    return ((2 * u - 2) ** 2 * ((s2 + 1) * (2 * u - 2) + s2) + 2) / 2


def spring(t, t0, k=7.0, w=15.0):
    """A decaying spring kick after t0: 0 before, jumps to 1 at t0 and wobbles back to 0. For recoil, sway, bounces."""
    if t < t0: return 0.0
    a = t - t0
    return math.exp(-k * a) * math.cos(w * a)


def act(t, keys, dur=0.32, style="back"):
    """Fluid acting: blend smoothly between poses instead of snapping. keys = [(time, pose), ...] in time order, e.g.
    ST.act(t, [(0, "stand"), (1.1, "hands_head"), (2.4, "point")]). Each change takes `dur` seconds with a little
    anticipation and overshoot (style "back"), or a plain ease ("smooth"). Pass the result straight to ST.person
    (pose=ST.act(...)) or ST.crowd. Costs nothing extra."""
    prev = keys[0][1]
    for i, (k_t, p_) in enumerate(keys):
        if t < k_t:
            break
        if i > 0 and t < k_t + dur:
            u = (t - k_t) / dur
            kb = ease_in_out_back(u) if style == "back" else ease(u)
            return (keys[i - 1][1], p_, kb)
        prev = p_
    return prev


def recoil_at(t, t_hit, strength=1.0, dist=0.0):
    """How hard a person is rocked back by a blast or a shock at t_hit: a fast push, then a springy settle.
    dist (0..1) delays and weakens it for people further away. Pass to ST.person(..., recoil=...)."""
    t0 = t_hit + dist * 0.12
    if t < t0: return 0.0
    a = t - t0
    return strength * (1 - dist * 0.6) * math.exp(-a * 5.5) * (1.0 if a < 0.06 else math.cos((a - 0.06) * 13) * 0.9 + 0.1)


def handheld(t, amount=1.0, seed=3):
    """A gentle, smooth 'handheld camera' drift (dx, dy in px, rotation in degrees) so no shot is ever frozen.
    Layered sines at unrelated speeds: never repeats visibly, never jitters."""
    r = random.Random(seed); ph = [r.uniform(0, 6.3) for _ in range(6)]
    dx = 5 * math.sin(t * 0.63 + ph[0]) + 2.5 * math.sin(t * 1.37 + ph[1])
    dy = 4 * math.sin(t * 0.71 + ph[2]) + 2 * math.sin(t * 1.53 + ph[3])
    rot = 0.25 * math.sin(t * 0.41 + ph[4]) + 0.1 * math.sin(t * 1.1 + ph[5])
    return dx * amount, dy * amount, rot * amount


def shake(t, impacts, strength=1.0):
    """A camera shake that feels physical: a big first jolt in one direction, then a quick, smoothly decaying
    wobble (not random jitter). impacts = [(t0, power 0..1), ...]. Returns (dx, dy, rotation degrees)."""
    dx = dy = rot = 0.0
    for t0, pw in impacts:
        a = t - t0
        if a < 0 or a > 1.6: continue
        env = math.exp(-a * 4.2) * pw * strength
        dx += env * (34 * math.sin(a * 31 + 0.3) + 12 * math.sin(a * 53))
        dy += env * (26 * math.sin(a * 37 + 1.7) + 10 * math.sin(a * 61 + 0.4))
        rot += env * 1.6 * math.sin(a * 23 + 0.9)
    return dx, dy, rot


def camera(img, t, zoom=1.0, dx=0.0, dy=0.0, rot=0.0, impacts=(), handheld_amt=1.0, cx=W / 2, cy=H * 0.48):
    """Move the camera over a finished shot in ONE warp (~12 ms): zoom about (cx, cy), pan by (dx, dy), plus the
    smooth handheld drift and the physical shake from `impacts`. Use it in place of hand-made jitter. The frame is
    zoomed in a touch (1.03 at least) so the edges never show."""
    hx, hy, hr_ = handheld(t, handheld_amt)
    sx, sy, sr = shake(t, impacts)
    z = max(zoom, 1.03 + 0.0012 * (abs(sx) + abs(sy)))
    M = cv2.getRotationMatrix2D((cx, cy), rot + hr_ + sr, z)
    M[0, 2] += dx + hx + sx; M[1, 2] += dy + hy + sy
    arr = cv2.warpAffine(np.asarray(img.convert("RGB")), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(arr).convert("RGBA")


def smear(img, key, draw_fn, dx, dy, vx, vy, copies=4):
    """ST.stamp for FAST-moving props (a falling walkway, a flying beam, a capsule dropping): the prop plus a few
    fading copies trailing behind along its velocity (vx, vy in px per frame), like the smear frames in hand-drawn
    animation. Below ~12 px per frame it is just a normal stamp."""
    speed = math.hypot(vx, vy)
    if speed > 12:
        spr, x, y = sprite(key, draw_fn)
        n = int(min(copies, speed / 12))
        for i in range(n, 0, -1):
            f = i / (n + 1)
            ghost = spr.copy(); ghost.putalpha(ghost.getchannel("A").point(lambda v, a_=0.45 * (1 - f): int(v * a_)))
            _paste(img, ghost, int(x + dx - vx * f * 1.6), int(y + dy - vy * f * 1.6))
    stamp(img, key, draw_fn, dx, dy)


# ---------------- gauge variety ----------------
YEL_ = (255, 214, 60)


def _box(img, box, fill=(20, 22, 26), rad=24, outline=INK):
    SV._shadow(img, box, rad=rad, blur=10)
    ImageDraw.Draw(img).rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=7)


def digital_panel(img, cx, cy, label, value, unit="", state="danger", w=620, t=0.0):
    """A big digital readout. state: ok (green), warn (amber), danger (red, flashing)."""
    col = {"ok": (110, 255, 140), "warn": (255, 200, 60), "danger": (255, 70, 60)}[state]
    on = state != "danger" or int(t * 4) % 2 == 0
    _box(img, [cx - w / 2, cy - 150, cx + w / 2, cy + 150], fill=(16, 18, 20))
    SV.keep_box([cx - w / 2, cy - 150, cx + w / 2, cy + 150], 24)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - w / 2 + 26, cy - 110, cx + w / 2 - 26, cy + 120], radius=12, fill=(8, 12, 10))
    d.text((cx - w / 2 + 44, cy - 128), label.upper(), font=F(BLACK, 34), fill=(200, 200, 200), anchor="lm")
    d.ellipse([cx + w / 2 - 70, cy - 142, cx + w / 2 - 40, cy - 112], fill=col if on else mix(col, (0, 0, 0), 0.7))
    txt = f"{value}{unit}"
    f = F(BLACK, 140 if len(txt) <= 7 else 100)
    if on: glow(img, cx, cy + 10, w * 0.45, col, 0.25)
    d = ImageDraw.Draw(img)
    d.text((cx, cy + 12), txt, font=f, fill=col if on else mix(col, (0, 0, 0), 0.4), anchor="mm")
    lay = Image.new("RGBA", (int(w), 230), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for y in range(0, 230, 6): ld.line([(26, y), (w - 26, y)], fill=(0, 0, 0, 50))
    img.alpha_composite(lay, (int(cx - w / 2), int(cy - 110)))


def warning_panel(img, cx, cy, text, t=0.0, w=820, sub=None):
    """Hazard-striped warning sign that flashes."""
    on = int(t * 3) % 2 == 0
    box = [cx - w / 2, cy - 130, cx + w / 2, cy + 130]
    SV._shadow(img, box, rad=16, blur=10)
    SV.keep_box(box, 16)
    lay = Image.new("RGBA", (int(w), 260), (250, 200, 40, 255)); ld = ImageDraw.Draw(lay)
    for k in range(-10, 40): ld.polygon([(k * 60, 0), (k * 60 + 30, 0), (k * 60 - 230, 260), (k * 60 - 260, 260)], fill=INK)
    ld.rounded_rectangle([26, 26, w - 26, 234], radius=10, fill=(200, 30, 30) if on else (130, 20, 20))
    img.alpha_composite(lay, (int(box[0]), int(box[1])))
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, radius=16, outline=INK, width=7)
    d.text((cx, cy - (18 if sub else 0)), text.upper(), font=F(BLACK, 82 if len(text) < 12 else 60), fill="white", anchor="mm")
    if sub: d.text((cx, cy + 62), sub.upper(), font=F(BLACK, 34), fill=(255, 220, 200), anchor="mm")
    if on: glow(img, cx, cy, w * 0.6, (255, 60, 40), 0.25)


def level_tank(img, x, y, w, h, frac, label, col=(80, 160, 230), danger_at=None, t=0.0):
    """Vertical tank/level indicator (water rising, oxygen left, fuel...). frac 0..1."""
    _box(img, [x - 14, y - 14, x + w + 14, y + h + 14], fill=(40, 44, 50), rad=20)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=(14, 16, 20))
    fy = y + h * (1 - clamp(frac))
    wave = [(x + k, fy + math.sin(k / 18 + t * 5) * 6) for k in range(0, int(w) + 1, 6)]
    d.polygon(wave + [(x + w, y + h), (x, y + h)], fill=col)
    d.line(wave, fill=mix(col, (255, 255, 255), 0.45), width=5)
    for k in range(11):
        yy = y + h * k / 10; d.line([(x + w - 30, yy), (x + w, yy)], fill=(220, 220, 220), width=3)
    if danger_at is not None:
        yy = y + h * (1 - danger_at); d.line([(x, yy), (x + w, yy)], fill=(255, 60, 50), width=6)
    d.rounded_rectangle([x + 12, y + 10, x + 30, y + h - 10], radius=8, fill=mix(col, (255, 255, 255), 0.3))
    SV._label(img, x + w / 2, y + h + 70, label.upper(), size=36, bg=INK)
    ImageDraw.Draw(img).text((x + w / 2, fy - 40 if frac < 0.85 else fy + 50), f"{int(round(frac * 100))}%", font=F(BLACK, 54), fill="white", anchor="mm", stroke_width=6, stroke_fill=INK)


def thermometer(img, cx, y_top, h, frac, label, reading, t=0.0):
    r = h * 0.12
    _box(img, [cx - r * 1.6, y_top - 30, cx + r * 1.6, y_top + h + r * 2.2], fill=(236, 232, 222), rad=int(r))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - r * 0.45, y_top, cx + r * 0.45, y_top + h], radius=int(r * 0.45), fill=(255, 255, 255), outline=INK, width=5)
    lvl = y_top + h * (1 - clamp(frac))
    col = mix((60, 140, 255), (255, 50, 30), clamp(frac))
    d.rectangle([cx - r * 0.25, lvl, cx + r * 0.25, y_top + h + 4], fill=col)
    d.ellipse([cx - r, y_top + h - r * 0.2, cx + r, y_top + h + r * 1.8], fill=col, outline=INK, width=5)
    for k in range(9): d.line([(cx + r * 0.5, y_top + h * k / 9), (cx + r * 0.9, y_top + h * k / 9)], fill=INK, width=3)
    if frac > 0.7: glow(img, cx, y_top + h + r * 0.8, r * 3, (255, 80, 40), 0.4 + 0.2 * math.sin(t * 8))
    SV._label(img, cx, y_top - 80, label.upper(), size=34, bg=INK)
    SV._label(img, cx, y_top + h + r * 2.2 + 70, reading, size=54, bg=SV.RED)


def geiger(img, cx, cy, frac, label="RADIATION", t=0.0, s=1.0):
    """Handheld Geiger counter whose needle and clicks (flashes) rise with frac."""
    w, h = 560 * s, 380 * s
    _box(img, [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(220, 190, 60), rad=int(30 * s))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx - w / 2 + 30 * s, cy - h / 2 + 30 * s, cx + w / 2 - 30 * s, cy + 40 * s], radius=int(14 * s), fill=(246, 240, 224), outline=INK, width=5)
    pcx, pcy, pr = cx, cy + 30 * s, 230 * s
    d.arc([pcx - pr, pcy - pr, pcx + pr, pcy + pr], 215, 325, fill=INK, width=4)
    d.arc([pcx - pr, pcy - pr, pcx + pr, pcy + pr], 300, 325, fill=SV.RED, width=14)
    jit = math.sin(t * 50) * 2 * frac
    a = math.radians(215 + 110 * clamp(frac) + jit)
    d.line([(pcx, pcy), (pcx + pr * 0.95 * math.cos(a), pcy + pr * 0.95 * math.sin(a))], fill=SV.RED, width=int(8 * s))
    d.text((cx, cy + 75 * s), label.upper(), font=F(BLACK, int(34 * s)), fill=INK, anchor="mm")
    for k in range(5): d.ellipse([cx - 120 * s + k * 60 * s, cy + 110 * s, cx - 100 * s + k * 60 * s, cy + 130 * s], fill=(60, 56, 40))
    if (t * (3 + 20 * frac)) % 1 < 0.25 * (0.3 + frac): glow(img, cx + w / 2 - 50 * s, cy - h / 2 + 50 * s, 60 * s, (255, 80, 40), 0.9)


def altimeter(img, x, y, h, value, label="ALTITUDE", unit="KM", step=10, t=0.0):
    """Vertical scrolling tape (altitude, depth). value moves the tape; centre box shows the reading."""
    w = 260
    _box(img, [x, y, x + w, y + h], fill=(18, 20, 24))
    lay = Image.new("RGBA", (w, int(h)), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    px_per = 22.0
    for k in range(-60, 61):
        v = (math.floor(value) + k)
        yy = h / 2 - (v - value) * px_per
        if 0 <= yy <= h:
            major = v % step == 0
            ld.line([(0, yy), (60 if major else 30, yy)], fill=(220, 220, 220), width=4 if major else 2)
            if major and abs(yy - h / 2) > 50: ld.text((80, yy), str(int(v)), font=F(BLACK, 36), fill=(220, 220, 220), anchor="lm")
    img.alpha_composite(lay, (int(x), int(y)))
    d = ImageDraw.Draw(img)
    d.polygon([(x - 30, y + h / 2), (x + 6, y + h / 2 - 26), (x + 6, y + h / 2 + 26)], fill=YEL_)
    d.rounded_rectangle([x + 70, y + h / 2 - 44, x + w + 40, y + h / 2 + 44], radius=10, fill=(10, 10, 12), outline=YEL_, width=5)
    d.text((x + w / 2 + 50, y + h / 2), f"{value:,.0f} {unit}", font=F(BLACK, 46), fill=YEL_, anchor="mm")
    SV._label(img, x + w / 2, y - 60, label.upper(), size=34, bg=INK)


# ---------------- static props: draw once, stamp every frame ----------------
def sprite(key, draw_fn):
    """Draw a static prop ONCE (draw_fn(layer) draws in normal frame coordinates onto a blank frame),
    crop it to its bounding box and cache it. Returns (image, x, y)."""
    def mk():
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_fn(lay)
        bb = lay.getbbox() or (0, 0, 1, 1)
        return lay.crop(bb), bb[0], bb[1]
    return cached(("sprite", key), mk)


def stamp(img, key, draw_fn, dx=0, dy=0):
    """Paste a cached static prop (see sprite) shifted by (dx, dy). ~1-3 ms instead of re-drawing every frame.
    Use for anything that doesn't change shape during the shot: vehicles, buildings, rigs, capsules, machinery."""
    spr, x, y = sprite(key, draw_fn)
    _paste(img, spr, int(x + dx), int(y + dy))


# ---------------- custom sets (for any setting the ready-made sets don't cover) ----------------
def layer(key, draw_fn, tex=0.1, w=W + 2 * PAD):
    """A cached, textured background layer for a CUSTOM set. draw_fn(img, d, w) draws onto a blank transparent
    (w x H) image; w is wider than the frame so the layer can pan. Built once per video, then free every frame.
    Combine layers with ST.Set([(layer, depth), ...], mood): depth 0 = far (moves least) .. 1 = near."""
    def mk():
        img = Image.new("RGBA", (w, H), (0, 0, 0, 0)); draw_fn(img, ImageDraw.Draw(img), w)
        return texture(img, tex, abs(hash(key)) % 997) if tex else img
    return cached(("layer", key), mk)


# ---------------- whole-video looks (style experiments, added 9 Dec 2026) ----------------
_style_cache = {}
PAPER_ON = False      # set ST.PAPER_ON = True for the hand-made look: paper on every set layer
_SET_FRAMES = 0


def _grain(seed, amt):
    k = ("grain", seed, amt)
    if k not in _style_cache:
        g = np.random.default_rng(seed).normal(0, amt, (H // 2, W // 2)).astype(np.float32)
        _style_cache[k] = np.asarray(Image.fromarray(np.clip(g + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) - 128
    return _style_cache[k]


def _halftone():
    if "ht" not in _style_cache:
        y, x = np.mgrid[0:H, 0:W]
        d = np.hypot((x % 10) - 5, (y % 10) - 5)
        _style_cache["ht"] = (d < 2.6).astype(np.float32)
    return _style_cache["ht"]


def _noir_parts():
    if "noir" not in _style_cache:
        curve = [int(max(0.0, min(1.0, (v / 255.0 - 0.06) / 0.88)) ** 1.35 * 255) for v in range(256)]
        tint = [[min(255, int(c * f)) for c in curve] for f in (0.86, 0.93, 1.06)]
        warm = [min(255, int(v * 255 / 110)) for v in range(256)]
        grains = []
        for sd in range(6):
            g = np.random.default_rng(sd).normal(0, 9, (H // 2, W // 2)).astype(np.float32) + 128
            gi = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
            grains.append(Image.merge("RGB", (gi, gi, gi)))
        _style_cache["noir"] = (curve, tint, warm, grains)
    return _style_cache["noir"]


def style(img, look="clean", t=0.0):
    """Finishing look for the WHOLE video, applied to every finished frame (after ST.grade, before captions/banner).
    look: "clean" (the normal studio look, no change) or "noir" (dark cinematic: near-monochrome blue-black, only
    fire/red/orange keep their colour, crushed blacks, film grain, heavy vignette). ~25 ms per frame.
    (A "comic" filter was tried on 9 Dec 2026 and rejected: banding, scratchy edges, broken gauge text.)"""
    if look in (None, "clean"): return img
    if look == "ink": return ink_look(img, t)
    if look != "noir": raise ValueError("look must be clean, noir or ink")
    curve, tint, warm, grains = _noir_parts()
    rgb = img.convert("RGB")
    lum = rgb.convert("L")
    mono = Image.merge("RGB", tuple(lum.point(tc) for tc in tint))
    r, g, b = rgb.split()
    mask = ImageChops.subtract(r, b).point(warm)                        # warm (fire/red/orange) areas keep their colour
    keep = rgb.point(curve * 3)
    out = Image.composite(keep, mono, mask)
    out = ImageChops.add(out, grains[int(t * 24) % 6], 1.0, -128)
    out = out.convert("RGBA")
    out.alpha_composite(cached(("vig", 0.55), lambda: _vig(0.55)))
    return out


# ---------------- ink look (experiment from 11 Dec 2026, the user's pick) ----------------
INK_PAPER = (236, 228, 210)


def _hatch():
    if "hatch" not in _style_cache:
        y, x = np.mgrid[0:H // 2, 0:W // 2]
        d1 = ((x + y) % 6) < 1.4                                       # diagonal hatching
        d2 = ((x - y) % 6) < 1.4                                       # cross-hatching
        dist = np.sqrt(((x % 6) - 2.5) ** 2 + (((y + 3 * ((x // 6) % 2)) % 6) - 2.5) ** 2).astype(np.float32)
        _style_cache["hatch"] = (d1, d1 | d2, dist)                     # dist: distance to the nearest screentone dot centre
    return _style_cache["hatch"]


def _ink_paper():
    """Cream paper with a faint grain, as a full-size uint8 RGB image (made once)."""
    if "inkpaper" not in _style_cache:
        p = _paper_map()[PP:PP + H, PP:PP + W].astype(np.float32) / 255.0
        p = 1 - (1 - p) * 0.55                                           # lighter grain than the old paper look
        _style_cache["inkpaper"] = np.clip(np.array(INK_PAPER, np.float32) * p, 0, 255).astype(np.uint8)
    return _style_cache["inkpaper"]


_ink_prev = {}


def ink_look(img, t=0.0):
    """The 'ink on paper' look for the WHOLE video (the user's pick, 10 Dec 2026; improved 10 Dec 16:40): every frame
    becomes ink drawing on grainy cream paper, like a printed comic.
    - Lines: one clean ink line on the dark side of every edge (difference-of-Gaussians, not edge detection, so no
      doubled lines), thicker where the contrast is stronger, like a brush pen; the drawing's own outlines stay solid.
    - Tones: solid ink for the darkest areas, cross-hatching, then single hatching, then light screentone dots for
      mid tones (skin, grass, sky gradients), so faces and ground keep their shape without going black.
    - Colour: ONLY things that give off light keep colour (the user's rule, 10 Dec 2026): fire, explosions, sparks,
      lamps and glows, as flat red / orange / yellow. They mark themselves in SV.EMIT while the shot is drawn (FX
      effects and SV.glow do it automatically); clothes, vests, props and labels stay ink however bright they are.
      So apply the ink look to the shot image straight after the shot function, BEFORE cam() (punch-in, shake), so
      the mask lines up. A custom light source drawn by hand should call SV.emit_circle(x, y, r).
    - Text: every label, counter, readout and number panel drawn with SV / ST text helpers stays in FULL colour (the
      user's rule, 10 Dec 2026); they mark themselves in SV.KEEP. Text drawn by hand in a shot should call
      SV.keep_box([x0, y0, x1, y1]). Captions and the banner go on after the look, so they are always in colour.
    - Timing: the drawing changes 12 times a second (each drawing held for 2-3 frames) like hand-drawn animation,
      except at a cut, which always gets a new drawing straight away.
    Apply in frame_at after the shot and cam(), before captions and the banner. Never on the photo memorial, real
    inserts or the cover. About 35 ms per new drawing; held frames are free."""
    rgb = np.asarray(img.convert("RGB"))
    small = cv2.resize(rgb, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    thumb = cv2.resize(small, (54, 96), interpolation=cv2.INTER_AREA).astype(np.int16)
    slot = math.floor(t * 12)
    pv = _ink_prev.get("v")
    if pv is not None and pv[0] == slot and np.abs(pv[1] - thumb).mean() < 12:   # same drawing slot and no cut
        return pv[2]
    lum = cv2.cvtColor(small, cv2.COLOR_RGB2GRAY)
    lumf = lum.astype(np.float32)
    g1 = cv2.GaussianBlur(lumf, (0, 0), 0.9); g2 = cv2.GaussianBlur(lumf, (0, 0), 1.7)
    dog = g1 - g2
    lines = dog < -4.0                                                  # ink on the dark side of every edge
    strong = dog < -14.0
    lines = lines | cv2.dilate(strong.astype(np.uint8), np.ones((2, 2), np.uint8)).astype(bool)   # heavier strokes on strong edges
    lines = cv2.morphologyEx(lines.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 1), np.uint8)) | \
            cv2.morphologyEx(lines.astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, 2), np.uint8))
    lines = lines.astype(bool)                                          # (drops single stray specks)
    smooth = cv2.medianBlur(lum, 5)
    hist = np.cumsum(cv2.calcHist([smooth], [0], None, [256], [0, 256]).ravel()); hist /= hist[-1]
    q = lambda f: int(np.searchsorted(hist, f))
    solid = smooth < min(max(q(0.10), 26), 46)
    xh = smooth < min(max(q(0.18), 40), 58)                             # capped low so faces never go cross-hatched
    hh_ = smooth < min(max(q(0.27), 54), 72)
    top = float(min(max(q(0.45), 112), 150))
    d1, d2, dist = _hatch()
    rad = np.clip((top - cv2.GaussianBlur(lumf, (0, 0), 3)) / top, 0, 1) * 2.6   # halftone: dots grow smoothly with darkness
    halftone = dist < rad
    ink_m = solid | lines | (xh & d2) | (hh_ & d1) | halftone
    hsv = cv2.cvtColor(small, cv2.COLOR_RGB2HSV)
    hu, sa, va = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    em = cv2.dilate(SV.EMIT, np.ones((3, 3), np.uint8))
    burning = em == 255                                                 # fire, fireballs, sparks, flashes
    light = em >= 128                                                   # the bright core of lamps and glows
    warm = (hu < 34) | (hu > 170)
    acc = ((burning & warm & (sa > 110) & (va > 140)) | (light & warm & (sa > 50) & (va > 215))).astype(np.uint8)
    acc = cv2.morphologyEx(acc, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    acc = cv2.morphologyEx(acc, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cnts, _ = cv2.findContours(acc, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(acc, cnts, -1, 1, -1)                              # fill the holes letters leave in labels
    acc = acc > 0
    acc_edge = cv2.morphologyEx(acc.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    white_in_acc = acc & (va > 200) & (sa < 90)                         # white lettering on a red label stays white
    colr = np.zeros_like(small)
    colr[acc & ((hu < 12) | (hu > 170))] = (214, 40, 32)
    colr[acc & (hu >= 12) & (hu < 22)] = (240, 120, 30)
    colr[acc & (hu >= 22) & (hu < 32)] = (250, 206, 50)
    # build the masks at half size, then scale them up smoothly so the ink edges are anti-aliased
    ink_a = ((ink_m & ~acc) | acc_edge | (acc & solid)).astype(np.uint8) * 255
    ink_a = cv2.resize(ink_a, (W, H), interpolation=cv2.INTER_LINEAR)
    acc_a = cv2.resize((acc & ~white_in_acc).astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_LINEAR)
    colr = cv2.resize(colr, (W, H), interpolation=cv2.INTER_NEAREST)
    out = _ink_paper().copy()
    out = (out.astype(np.uint16) * (255 - acc_a[..., None]) // 255 + colr.astype(np.uint16) * acc_a[..., None] // 255)
    ink_col = np.array(INK, np.uint16)
    out = (out * (255 - ink_a[..., None]) // 255 + ink_col * ink_a[..., None] // 255).astype(np.uint8)
    if SV.KEEP.any():                                                   # on-screen text stays in full colour ...
        k8 = cv2.resize(SV.KEEP, (W, H), interpolation=cv2.INTER_LINEAR)
        k8 = cv2.GaussianBlur(k8, (5, 5), 0)                              # smooth, rounded panel edges
        ring = cv2.dilate(k8, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
        ring = cv2.GaussianBlur(ring, (3, 3), 0)
        a_r = ring.astype(np.uint16)[..., None]; a_k = k8.astype(np.uint16)[..., None]
        ink_col = np.array(INK, np.uint16)
        o = out.astype(np.uint16) * (255 - a_r) // 255 + ink_col * a_r // 255          # ... inside a bold ink outline
        out = (o * (255 - a_k) // 255 + rgb.astype(np.uint16) * a_k // 255).astype(np.uint8)
    res = Image.fromarray(out).convert("RGBA")
    _ink_prev["v"] = (slot, thumb, res)
    return res


# ---------------- hand-made finish (experiment, added 10 Dec 2026) ----------------
def twos(rel):
    """Hand-drawn timing: drawings change 12 times a second (each held for 2 frames at 24/30 fps), like 2D animation
    'on twos'. Pass the SHOT's time through this before calling the shot function; keep the camera (cam/zoom/shake)
    on the real time so camera moves stay smooth."""
    return math.floor(rel * 12) / 12


W0, H0 = W, H
PP = 320   # extra paper on every side, so the sheet can slide with camera moves


def _paper_map():
    """A sheet of drawing paper as a multiply map (uint8, 255 = no change): soft uneven tone, fibres and fine tooth.
    It is bigger than the frame by PP on every side, so it can move with the camera."""
    if "paper" in _style_cache: return _style_cache["paper"]
    rng = np.random.default_rng(11)
    W, H = W0 + 2 * PP, H0 + 2 * PP
    # 1) soft, uneven tone (mottling) at a few scales
    tone = np.zeros((H, W), np.float32)
    for div, amp in ((120, 0.55), (40, 0.30), (14, 0.15)):
        n = rng.normal(0, 1, (H // div + 2, W // div + 2)).astype(np.float32)
        tone += cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * amp
    tone = cv2.GaussianBlur(tone, (0, 0), 6)
    # 2) fibres: thousands of short, faint curved strands, some lighter and some darker
    fib = np.zeros((H, W), np.float32)
    for _ in range(7600):
        x, y = rng.uniform(0, W), rng.uniform(0, H); ang = rng.uniform(0, np.pi); L = rng.uniform(6, 30); bend = rng.uniform(-0.6, 0.6)
        pts = []
        for k in range(6):
            u = k / 5; a_ = ang + bend * (u - 0.5)
            pts.append((x + np.cos(a_) * L * (u - 0.5), y + np.sin(a_) * L * (u - 0.5)))
        cv2.polylines(fib, [np.array(pts, np.int32)], False, float(rng.choice((-1.0, 1.0)) * rng.uniform(0.4, 1.0)), 1, cv2.LINE_AA)
    fib = cv2.GaussianBlur(fib, (0, 0), 0.6)
    # 3) tooth: fine grain lit from the top-left (raised bumps catch light, pits fall into shadow)
    g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.9)
    relief = g - np.roll(np.roll(g, 1, 0), 1, 1)
    m = 0.945 + 0.052 * tone + 0.050 * fib + 0.052 * relief           # around 0.82-1.0 of the original brightness
    m = np.clip(m, 0.78, 1.0)
    warm = np.stack([m * 255, m * 252, m * 244], 2)                    # very slightly warm, like cream paper
    out = np.clip(warm, 0, 255).astype(np.uint8)
    _style_cache["paper"] = out
    return out


def _boil_maps():
    if "boil" not in _style_cache:
        maps = []
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        for k in range(3):
            rng = np.random.default_rng(40 + k)
            fx = cv2.resize(rng.normal(0, 1, (H // 48, W // 48)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
            fy = cv2.resize(rng.normal(0, 1, (H // 48, W // 48)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
            maps.append((xx + fx * 1.6, yy + fy * 1.6))
        _style_cache["boil"] = maps
    return _style_cache["boil"]


def _paper_variant(i):
    k = ("paperv", i % 4)
    if k not in _style_cache:
        p = _paper_map()
        p = p[:, ::-1] if i % 2 else p
        p = p[::-1] if (i // 2) % 2 else p
        _style_cache[k] = np.ascontiguousarray(np.dstack([p, np.full(p.shape[:2], 248, np.uint8)]))
    return _style_cache[k]


def _paper_layer(crop, ox, oy, li, t):
    """Multiply one set layer's visible crop by its own sheet of paper, fixed to the layer (so it moves exactly with it).
    The sheet shifts a few pixels per drawing, like paper on animation pegs."""
    p = _paper_variant(li)
    peg = ((0, 0), (3, -2), (-2, 3))[int(t * 12) % 3]
    x0 = int(np.clip(80 + ox + peg[0], 0, p.shape[1] - W)); y0 = int(np.clip(PP + oy + peg[1], 0, p.shape[0] - H))
    out = cv2.multiply(np.asarray(crop), p[y0:y0 + H, x0:x0 + W], scale=1 / 248.0)
    return Image.fromarray(out, "RGBA")


_last_set_count = -1


def handmade(img, ta):
    """Hand-made finish, applied to a shot's image BEFORE the camera (cam(): punch-in, push, shake) and before captions.
    - 'line boil': a gentle wobble of every outline, one of 3 drawings, changing 12 times a second.
    - paper: with ST.PAPER_ON = True, every set layer is painted on its own sheet of paper that moves with that layer
      (multiplane, like classic animation); characters and props drawn on top stay clean, like painted cels. A shot that
      used no ST set gets one full-frame sheet here instead.
    Use together with twos() on the shot time."""
    global _last_set_count
    maps = _boil_maps()
    mx, my = maps[int(ta * 12) % 3]
    a = np.asarray(img.convert("RGB"))
    a = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if not PAPER_ON or _SET_FRAMES == _last_set_count:          # no set rendered for this frame: paper the whole frame
        paper = _paper_map(); peg = ((0, 0), (3, -2), (-2, 3))[int(ta * 12) % 3]
        a = cv2.multiply(a, paper[PP + peg[1]:PP + peg[1] + H, PP + peg[0]:PP + peg[0] + W], scale=1 / 248.0)
    _last_set_count = _SET_FRAMES
    return Image.fromarray(a).convert("RGBA")
