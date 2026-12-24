"""severity.py: the "show the forces, not the bodies" effects kit for Animated Facts (built 2 Dec 2026).

Self-contained (PIL + numpy only); works alongside cartoon.py / byford.py / piper2.py.
Every frame is 1080x1920 RGBA, the same as the shot functions s_xxx(t, D) in piper2.py.

USE IN A SHOT FUNCTION:   import severity as SV
  SV.gauge(img, cx, cy, r, frac, "PRESSURE", "9 ATM")        dial, needle, red zone, readout
  SV.needle(t, t0, v0, v1)                                     springy needle value (overshoot + settle)
  SV.counter(img, cx, cy, value, "DEAD")                       rolling odometer number + label
  SV.timer_bar(img, "0.004 SECONDS", progress)                 stopwatch strip under the title banner
  img = SV.freeze(img, p)                                      freeze-frame: drain colour, darken, corner brackets
  SV.callout(img, x, y, tx, ty, "DOOR OPENS", p)               leader line + label pointing at a part
  img = SV.xray(outside, inside, p)                            scan-wipe from a scene into its blueprint/cutaway
  img = SV.blueprint(img)                                      turn any scene into a cyan blueprint/X-ray look
  SV.hatched_wall(img, box)                                    cross-section wall for cutaways
  SV.flow(img, t, src, dst, "air"|"water"|"gas"|"fire"|"steam", strength)   rushing particles
  SV.fog_creep(img, t, progress, ground_y)                     heavy gas/smoke rolling along the ground
  SV.scale_compare(img, x, ground_y, "bus"|"person"|"house"|"tower"|"pitch", px_per_m, p)
  img = SV.map_drop(t, D, lat, lon, "VAJONT, ITALY")            full-shot globe-to-pin zoom (needs internet once)
  SV.shockwave(img, cx, cy, age)                               expanding blast ring
  SV.helmet / SV.stopped_clock / SV.boots                     respectful aftermath objects (NO candles: the user's rule, 4 Dec 2026)
  img = SV.cover(bg, title, kicker, stat)                     profile-grid title card (hold 0.6 s at the end)
  SV.commons_search("query") / SV.fetch_photo(url, path)       find FREE-licence photos on Wikimedia Commons / download
  img = SV.photo_memorial(t, D, photo, caption, credit, lines, date_line)   memorial card with a REAL photo

USE IN frame_at() (after cam(), before captions):
  img = SV.impact_overlay(img, ta, IMPACTS)    IMPACTS = [(t0, hold)]: white flash, then hard black for `hold` s
  (and skip captions/banner while SV.in_blackout(ta, IMPACTS) is True)

USE IN THE SOUND MIX (numpy float arrays at sample rate sr):
  bed = SV.impact_audio(bed, sr, t0, hold)     ducks the music/SFX bed to near-silence and adds a fading ~4 kHz ring.
  Apply it to the bed BEFORE adding the voice (put a voice pause at the impact in the script).

RULES (from claude/video-workflow-and-standard.md): never blood, gore, injuries, remains or bodies; real people
only as silhouettes; children never shown. These effects show forces, numbers and scale instead.
"""
import math, os, json, random, urllib.request, urllib.error
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageChops, ImageEnhance

W, H = 1080, 1920
INK = (16, 12, 14)
RED = (226, 52, 40)
YEL = (255, 214, 60)
CYAN = (110, 220, 255)
FONT_DIR = "/usr/share/fonts/opentype/inter/"
_fonts, _cache = {}, {}


def F(name, size):
    k = (name, int(size))
    if k not in _fonts:
        _fonts[k] = __import__("PIL.ImageFont", fromlist=["x"]).truetype(os.path.join(FONT_DIR, name), max(4, int(size)))
    return _fonts[k]


BLACK = "InterDisplay-Black.otf"
MED = "Inter-Medium.otf"


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, f): return a + (b - a) * f
def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def pop(t, t0, d=0.3):
    """0 before t0, overshoots to ~1.1 then settles at 1 (good for things appearing)."""
    a = (t - t0) / d
    if a <= 0: return 0.0
    if a >= 1: return 1.0
    return 1 + 2.7 * (a - 1) ** 3 + 1.7 * (a - 1) ** 2


def mix(c1, c2, f): return tuple(int(lerp(a, b, f)) for a, b in zip(c1, c2))


# ---------------- glow ----------------
def _glow_sprite(col):
    k = ("glow", col)
    if k not in _cache:
        y, x = np.mgrid[0:256, 0:256]
        r = np.hypot(x - 128, y - 128) / 128
        a = (np.clip(1 - r, 0, 1) ** 2 * 255).astype(np.uint8)
        arr = np.zeros((256, 256, 4), np.uint8); arr[..., :3] = col; arr[..., 3] = a
        _cache[k] = Image.fromarray(arr, "RGBA")
    return _cache[k]


# ---------------- emissive mask (added 10 Dec 2026, for the ink look) ----------------
# Things that GIVE OFF light (fire, explosions, sparks, lamps, glows) mark themselves here while a shot is drawn, in
# shot coordinates at half size. ST.style(img, "ink") keeps colour only where this mask is set, so clothes, vests and
# props stay ink even when they are orange or red. Set.render clears it at the start of every frame; people and
# crowds drawn in front of a fire clear the part they cover.
EMIT = np.zeros((H // 2, W // 2), np.uint8)


KEEP = np.zeros((H // 2, W // 2), np.uint8)   # on-screen text and number panels: the ink look keeps them in full colour


def emit_clear():
    EMIT[:] = 0
    KEEP[:] = 0


def keep_box(box, rad=14):
    """Mark a text box (labels, counters, readouts, panels) so the ink look leaves it in full colour. rad: the box's
    corner radius, so only the panel itself is kept (no square corners of background around it)."""
    x0, y0, x1, y1 = (int(round(v / 2)) for v in box)
    r = max(0, min(int(rad / 2), (x1 - x0) // 2, (y1 - y0) // 2))
    cv2.rectangle(KEEP, (x0 + r, y0), (x1 - r, y1), 255, -1)
    cv2.rectangle(KEEP, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(KEEP, (cx, cy), r, 255, -1)


def emit_circle(x, y, r, v=255):
    """v=255: a burning or exploding object (fire, sparks, flash); v=128: a light's bright core (lamps, glows)."""
    if r > 1: cv2.circle(EMIT, (int(x / 2), int(y / 2)), max(1, int(r / 2)), v, -1)


def emit_alpha(alpha, x0, y0, on=True):
    """Mark (on=True) or clear (on=False) the emissive mask with a local alpha array placed at (x0, y0)."""
    h, w = alpha.shape[:2]
    if w < 2 or h < 2: return
    sm = cv2.resize(alpha, (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA)
    X0, Y0 = int(x0 // 2), int(y0 // 2); hh, ww = sm.shape
    sx, sy = max(0, -X0), max(0, -Y0); ex, ey = min(ww, W // 2 - X0), min(hh, H // 2 - Y0)
    if ex <= sx or ey <= sy: return
    reg = EMIT[Y0 + sy:Y0 + ey, X0 + sx:X0 + ex]; part = sm[sy:ey, sx:ex] > 100
    if on: reg[part] = 255
    else: reg[part] = 0


def glow(img, x, y, r, col=(255, 170, 60), a=1.0):
    if r < 2 or a <= 0: return
    if a > 0.3: emit_circle(x, y, r * 0.2, 128)                       # only the bright core of a glow
    g = _glow_sprite(tuple(col)).resize((int(r * 2), int(r * 2)))
    if a < 1: g.putalpha(g.getchannel("A").point(lambda v: int(v * a)))
    _local_comp(img, g, int(x - r), int(y - r))


def _local_comp(img, sprite, x, y):
    """alpha_composite a small sprite at (x, y), clipped to the frame (no full-frame layer)."""
    sx, sy = max(0, -x), max(0, -y)
    if sx >= sprite.width or sy >= sprite.height or x >= img.width or y >= img.height: return
    img.alpha_composite(sprite.crop((sx, sy, min(sprite.width, img.width - x), min(sprite.height, img.height - y))), (max(0, x), max(0, y)))


def _shadow(img, box, rad=20, off=(8, 12), blur=10, a=120):
    x0, y0, x1, y1 = box; m = int(blur * 3) + 2
    pw, ph = int(x1 - x0) + 2 * m, int(y1 - y0) + 2 * m
    lay = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([m, m, m + x1 - x0, m + y1 - y0], radius=rad, fill=(0, 0, 0, a))
    _local_comp(img, lay.filter(ImageFilter.GaussianBlur(blur)), int(x0 + off[0] - m), int(y0 + off[1] - m))


CAPTION_NOW = None          # set by vidkit each frame: the caption on screen


def _words(s):
    import re
    return re.findall(r"[a-z0-9']+", s.lower().replace("’", "'"))


def echoes_caption(text):
    """True when a label only repeats the caption on screen (e.g. label "TOO LATE" over the caption "Too late.").
    Labels that add something (a number, a name the caption lacks) are kept."""
    if not CAPTION_NOW or not text: return False
    lw, cw = _words(text), _words(CAPTION_NOW)
    if len(lw) < 2 or not cw: return False
    if lw == cw: return True
    n = len(lw)
    inside = any(cw[i:i + n] == lw for i in range(len(cw) - n + 1))
    return inside and n >= 0.75 * len(cw)


def _label(img, x, y, text, size=44, fg=(255, 255, 255), bg=INK, p=1.0, pad=(22, 12)):
    if p <= 0 or echoes_caption(text): return
    f = F(BLACK, size * max(0.2, p))
    d = ImageDraw.Draw(img)
    tw = d.textlength(text, font=f); th = size * max(0.2, p)
    box = [x - tw / 2 - pad[0], y - th / 2 - pad[1], x + tw / 2 + pad[0], y + th / 2 + pad[1]]
    _shadow(img, box, rad=14, blur=6, a=110)
    keep_box(box)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, radius=14, fill=bg, outline=INK, width=5)
    d.text((x, y), text, font=f, fill=fg, anchor="mm")
    return box


# ---------------- 1. gauges ----------------
def needle(t, t0, v0, v1, k=5.5, w=17.0):
    """Value that slams from v0 to v1 at t0 with a springy overshoot and settle."""
    if t < t0: return v0
    a = t - t0
    return v1 + (v0 - v1) * math.exp(-k * a) * math.cos(w * a)


def gauge(img, cx, cy, r, frac, title, readout=None, red_from=0.72, t=0.0, ticks=("0", "", "", "", "", "MAX")):
    """Round dial. frac 0..1 (can briefly exceed for overshoot). Glows and trembles in the red zone."""
    frac_c = clamp(frac, -0.05, 1.08)
    danger = frac_c >= red_from
    jit = (math.sin(t * 61) * 0.012 + math.sin(t * 37) * 0.008) if danger else 0.0
    if danger: glow(img, cx, cy, r * 1.9, (255, 60, 40), 0.45 + 0.2 * math.sin(t * 10))
    _shadow(img, [cx - r, cy - r, cx + r, cy + r], rad=int(r), off=(10, 16), blur=14, a=140)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 156, 164), outline=INK, width=8)
    d.ellipse([cx - r * 0.97, cy - r * 0.97, cx + r * 0.9, cy + r * 0.9], fill=(196, 202, 210))
    fr = r * 0.84
    d.ellipse([cx - fr, cy - fr, cx + fr, cy + fr], fill=(246, 240, 226), outline=INK, width=5)
    A0, A1 = 135, 405  # PIL degrees, clockwise from 3 o'clock
    ra = A0 + (A1 - A0) * red_from
    d.arc([cx - fr * 0.86, cy - fr * 0.86, cx + fr * 0.86, cy + fr * 0.86], ra, A1, fill=RED, width=int(r * 0.11))
    d.arc([cx - fr * 0.86, cy - fr * 0.86, cx + fr * 0.86, cy + fr * 0.86], A0, ra, fill=(60, 160, 80), width=int(r * 0.05))
    for i in range(21):
        a = math.radians(A0 + (A1 - A0) * i / 20)
        r0 = fr * (0.66 if i % 4 == 0 else 0.73)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + fr * 0.8 * math.cos(a), cy + fr * 0.8 * math.sin(a))],
               fill=INK, width=6 if i % 4 == 0 else 3)
    for i, tk in enumerate(ticks):
        if not tk: continue
        a = math.radians(A0 + (A1 - A0) * i / (len(ticks) - 1))
        d.text((cx + fr * 0.56 * math.cos(a), cy + fr * 0.56 * math.sin(a) - fr * 0.06), tk, font=F(BLACK, r * 0.11), fill=INK, anchor="mm")
    d.text((cx, cy + fr * 0.7), title, font=F(BLACK, r * 0.12), fill=INK, anchor="mm")
    a = math.radians(A0 + (A1 - A0) * (frac_c + jit))
    nx, ny = cx + fr * 0.78 * math.cos(a), cy + fr * 0.78 * math.sin(a)
    bx, by = cx - fr * 0.16 * math.cos(a), cy - fr * 0.16 * math.sin(a)
    d.line([(bx + 5, by + 7), (nx + 5, ny + 7)], fill=(0, 0, 0, 90), width=int(r * 0.06))
    d.line([(bx, by), (nx, ny)], fill=RED, width=int(r * 0.055))
    d.ellipse([cx - r * 0.1, cy - r * 0.1, cx + r * 0.1, cy + r * 0.1], fill=INK)
    d.ellipse([cx - r * 0.05, cy - r * 0.07, cx + r * 0.02, cy - r * 0.01], fill=(120, 120, 130))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).chord([cx - fr * 0.9, cy - fr * 0.95, cx + fr * 0.7, cy + fr * 0.3], 190, 300, fill=(255, 255, 255, 70))
    img.alpha_composite(lay)
    if readout:
        f = F(BLACK, r * 0.24)
        tw = ImageDraw.Draw(img).textlength(readout, font=f)
        by0 = cy + r + 28
        box = [cx - tw / 2 - 26, by0, cx + tw / 2 + 26, by0 + r * 0.36]
        _shadow(img, box, rad=12, blur=6)
        keep_box(box, 12)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle(box, radius=12, fill=(14, 18, 16), outline=INK, width=5)
        col = (255, 80, 60) if danger else (110, 255, 140)
        glow(img, cx, (box[1] + box[3]) / 2, tw * 0.6, col, 0.25)
        ImageDraw.Draw(img).text((cx, (box[1] + box[3]) / 2), readout, font=f, fill=col, anchor="mm")


# ---------------- 2. rolling counter ----------------
def counter(img, cx, cy, value, label=None, size=150, col=YEL, bg=(22, 18, 22), comma=True):
    """Counting number. value is a float; shows clean whole digits (never half-rolled). Use count_to() for the value.
    The FINAL number shown must equal the number in the narration and caption exactly."""
    value = max(0.0, value)
    n = int(math.floor(value)); frac = value - n
    s = f"{n:,}" if comma else str(n)
    f = F(BLACK, size)
    d = ImageDraw.Draw(img)
    dw = d.textlength("0", font=f) * 1.02
    cw = d.textlength(",", font=f)
    widths = [cw if ch == "," else dw for ch in s]
    total = sum(widths)
    box = [cx - total / 2 - 30, cy - size * 0.72, cx + total / 2 + 30, cy + size * 0.72]
    _shadow(img, box, rad=22, blur=10)
    keep_box(box, 22)
    d.rounded_rectangle(box, radius=22, fill=bg, outline=INK, width=7)
    # Clean digits only (fixed 4 Dec 2026): no half-rolled digits. A changing number "ticks" with a small bounce instead.
    x = cx - total / 2
    tick = (value - n) if frac > 0 else 0.0
    bounce = -size * 0.06 * math.sin(min(1.0, tick * 3) * math.pi) if 0 < tick < 0.34 else 0.0
    for ch, wd in zip(s, widths):
        d.text((x + wd / 2, cy + (size * 0.1 if ch == "," else bounce)), ch, font=f, fill=col, anchor="mm")
        x += wd
    d = ImageDraw.Draw(img)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle([box[0] + 8, cy - 4, box[2] - 8, cy + 4], fill=(0, 0, 0, 60))
    img.alpha_composite(lay)
    if label:
        _label(img, cx, box[3] + 48, label, size=max(30, int(size * 0.28)), bg=RED)


# ---------------- 3. "how fast" timer strip ----------------
def timer_bar(img, text, progress, y=330, col=RED):
    """Stopwatch strip just under the title banner (banner sits at y~225)."""
    d = ImageDraw.Draw(img)
    x0, x1 = 170, 910
    _shadow(img, [x0, y - 42, x1, y + 42], rad=42, blur=8)
    keep_box([x0, y - 42, x1, y + 42], 84)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y - 42, x1, y + 42], radius=42, fill=(18, 16, 20), outline=INK, width=6)
    fx = lerp(x0 + 90, x1 - 8, clamp(progress))
    if progress > 0:
        d.rounded_rectangle([x0 + 86, y - 30, fx, y + 30], radius=30, fill=col)
    sx, sy = x0 + 46, y
    d.ellipse([sx - 30, sy - 26, sx + 30, sy + 34], fill=(240, 240, 240), outline=INK, width=4)
    d.rectangle([sx - 7, sy - 40, sx + 7, sy - 26], fill=(240, 240, 240), outline=INK, width=3)
    a = -math.pi / 2 + progress * math.tau * 3
    d.line([(sx, sy + 4), (sx + 20 * math.cos(a), sy + 4 + 20 * math.sin(a))], fill=RED, width=5)
    d.text(((x0 + 100 + x1) / 2, y), text, font=F(BLACK, 46), fill="white", anchor="mm", stroke_width=5, stroke_fill=INK)


# ---------------- 4. freeze-frame breakdown ----------------
def freeze(img, p, tint=(70, 110, 150)):
    """Drain colour, darken and add corner brackets. p: 0 = normal, 1 = fully frozen."""
    if p <= 0: return img
    base = img.convert("RGB")
    g = ImageOps.grayscale(base).convert("RGB")
    g = ImageChops.multiply(g, Image.new("RGB", g.size, mix(tint, (255, 255, 255), 0.55)))
    out = Image.blend(base, g, clamp(p) * 0.85).convert("RGBA")
    out.alpha_composite(Image.new("RGBA", out.size, (0, 0, 0, int(70 * clamp(p)))))
    d = ImageDraw.Draw(out)
    m, L, wd = 60, 110, 10
    a = int(255 * clamp(p))
    for (x, y, sx, sy) in ((m, 420, 1, 1), (W - m, 420, -1, 1), (m, H - 420, 1, -1), (W - m, H - 420, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=(255, 255, 255, a), width=wd)
        d.line([(x, y), (x, y + sy * L)], fill=(255, 255, 255, a), width=wd)
    if p > 0.5:
        d.rounded_rectangle([W - 300, 440, W - 90, 500], radius=12, fill=RED)
        d.text((W - 195, 470), "|| FROZEN", font=F(BLACK, 32), fill="white", anchor="mm")
    return out


def callout(img, x, y, tx, ty, text, p, col=YEL):
    """Dot on the part at (x, y), a leader line to the label at (tx, ty). p 0..1 grows it in."""
    if p <= 0: return
    q = clamp(p)
    d = ImageDraw.Draw(img)
    rr = 16 + 6 * math.sin(q * 6)
    glow(img, x, y, 60, col, 0.6 * q)
    d = ImageDraw.Draw(img)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=INK, width=6, fill=col)
    ex, ey = lerp(x, tx, ease(q * 1.6)), lerp(y, ty, ease(q * 1.6))
    d.line([(x, y), (ex, ey)], fill=INK, width=12)
    d.line([(x, y), (ex, ey)], fill=col, width=6)
    if q > 0.55:
        _label(img, tx, ty, text, size=40, fg=INK, bg=col, p=pop(q, 0.55, 0.45))


# ---------------- 5. X-ray / blueprint / cutaway ----------------
def _grid():
    if "grid" not in _cache:
        g = Image.new("RGBA", (W, H), (10, 26, 54, 255)); d = ImageDraw.Draw(g)
        for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=(30, 60, 100), width=1 if x % 200 else 3)
        for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=(30, 60, 100), width=1 if y % 200 else 3)
        _cache["grid"] = g
    return _cache["grid"]


def blueprint(img, keep=0.22):
    """Turn a scene into a cyan blueprint / X-ray: edges in cyan over a navy grid, with a little of the original."""
    rgb = img.convert("RGB")
    small = rgb.resize((W // 2, H // 2))
    e = ImageOps.grayscale(small).filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 22 else int(v * 8))
    e = e.filter(ImageFilter.MaxFilter(3)).resize((W, H))
    out = _grid().copy()
    tinted = ImageChops.multiply(ImageOps.grayscale(rgb).convert("RGB"), Image.new("RGB", (W, H), (120, 200, 255)))
    out = Image.blend(out.convert("RGB"), tinted, keep).convert("RGBA")
    lines = Image.new("RGBA", (W, H), CYAN + (0,)); lines.putalpha(e)
    out.alpha_composite(lines.filter(ImageFilter.GaussianBlur(2)))
    out.alpha_composite(lines)
    return out


def xray(outside, inside, p, scan_col=CYAN):
    """Scan line sweeps down; above it the scene shows `inside` (pass blueprint(inside) for the X-ray look)."""
    if p <= 0: return outside
    if p >= 1: return inside
    y = int(lerp(-40, H + 40, ease(p)))
    out = outside.copy()
    if y > 0: out.paste(inside.crop((0, 0, W, min(H, y))), (0, 0))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k, a in ((60, 40), (26, 90), (8, 255)):
        d.rectangle([0, y - k, W, y + k], fill=scan_col + (a,))
    out.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    return out


def hatched_wall(img, box, col=(150, 156, 166), hatch=INK, step=26):
    """A cross-section wall (steel/concrete cut face) for cutaway drawings."""
    x0, y0, x1, y1 = [int(v) for v in box]
    d = ImageDraw.Draw(img)
    d.rectangle(box, fill=col)
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for k in range(-(y1 - y0), (x1 - x0), step):
        ld.line([(k, y1 - y0), (k + (y1 - y0), 0)], fill=hatch + (120,), width=3)
    img.alpha_composite(lay, (x0, y0))
    ImageDraw.Draw(img).rectangle(box, outline=INK, width=5)


# ---------------- 6. rushing particles & creeping fog ----------------
_KIND = {
    "air": dict(col=(235, 245, 255), size=(6, 14), streak=True, blur=1, speed=1.6, alpha=210),
    "water": dict(col=(90, 170, 240), size=(10, 26), streak=False, blur=1, speed=0.9, alpha=230),
    "gas": dict(col=(170, 210, 110), size=(40, 90), streak=False, blur=12, speed=0.35, alpha=120),
    "fire": dict(col=(255, 150, 50), size=(10, 24), streak=False, blur=2, speed=1.0, alpha=240, glow=True),
    "steam": dict(col=(240, 240, 245), size=(30, 70), streak=False, blur=10, speed=0.5, alpha=140),
    "molasses": dict(col=(70, 34, 12), size=(30, 60), streak=False, blur=2, speed=0.45, alpha=255),
}


def flow(img, t, src, dst, kind="air", strength=1.0, spread=80, n=90, seed=1):
    """Particles streaming from src to dst, fanning out by `spread` px. strength 0..1 scales count & speed."""
    if strength <= 0: return
    K = _KIND[kind]
    rnd = random.Random(seed)
    (sx, sy), (ex, ey) = src, dst
    L = math.hypot(ex - sx, ey - sy) or 1
    ux, uy = (ex - sx) / L, (ey - sy) / L
    px, py = -uy, ux
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    glows = []
    for i in range(int(n * strength)):
        off, sp0, lat, sz = rnd.random(), rnd.uniform(0.7, 1.3), rnd.uniform(-1, 1), rnd.uniform(*K["size"])
        ph = (t * K["speed"] * sp0 * (0.6 + 0.4 * strength) + off) % 1
        lx = lat * spread * (0.2 + ph) + math.sin(t * 3 + i) * 6
        x, y = sx + ux * L * ph + px * lx, sy + uy * L * ph + py * lx
        a = int(K["alpha"] * (1 - ph) ** 0.5)
        if K["streak"]:
            ln = 40 + 90 * strength
            d.line([(x, y), (x - ux * ln, y - uy * ln)], fill=K["col"] + (a,), width=int(sz * 0.5))
        else:
            r = sz * (0.6 + ph)
            d.ellipse([x - r, y - r, x + r, y + r], fill=K["col"] + (a,))
            if K.get("glow") and i % 3 == 0: glows.append((x, y, r * 3))
    bb = lay.getbbox()
    if bb:
        m = int(K["blur"] * 3) + 2 if K["blur"] else 0
        bb = (max(0, bb[0] - m), max(0, bb[1] - m), min(W, bb[2] + m), min(H, bb[3] + m))
        part = lay.crop(bb)
        if K["blur"]: part = part.filter(ImageFilter.GaussianBlur(K["blur"]))
        img.alpha_composite(part, (bb[0], bb[1]))
    for x, y, r in glows[:20]: glow(img, x, y, r, (255, 140, 40), 0.5)


def fog_creep(img, t, progress, ground_y, col=(150, 190, 120), alpha=170, height=380, from_left=True, seed=3):
    """A heavy cloud hugging the ground, its front edge advancing with progress 0..1 (e.g. the Lake Nyos CO2)."""
    if progress <= 0: return
    front = lerp(-200, W + 400, clamp(progress))
    sm = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(sm)
    rnd = random.Random(seed)
    for i in range(60):
        bx = rnd.uniform(-0.2, 1.0)
        x = (front * bx if from_left else W - front * bx) / 4
        y = (ground_y - rnd.uniform(0, height) * (0.4 + 0.6 * bx)) / 4 + math.sin(t * 0.8 + i) * 3
        r = rnd.uniform(20, 55)
        x += math.sin(t * 0.5 + i * 1.7) * 6
        d.ellipse([x - r, y - r * 0.55, x + r, y + r * 0.55], fill=col + (int(alpha * rnd.uniform(0.5, 1.0)),))
    if front > 0:                                       # (fixed 10 Dec 2026: crashed while the front was still off-screen)
        d.rectangle([0 if from_left else (W - front) / 4, ground_y / 4 - 8, front / 4 if from_left else W / 4, H / 4], fill=col + (alpha,))
    sm = sm.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    img.alpha_composite(sm)


# ---------------- 7. size comparisons ----------------
_REF = {"person": (1.8, "PERSON 1.8 M"), "bus": (4.4, "DOUBLE-DECKER BUS"), "house": (8.0, "HOUSE 8 M"),
        "tower": (96.0, "BIG BEN 96 M"), "pitch": (105.0, "FOOTBALL PITCH 105 M")}


def scale_compare(img, x, ground_y, ref, px_per_m, p=1.0, col=(255, 255, 255), label=True):
    """Draw a familiar silhouette at true scale next to the hazard. p slides it in from below."""
    if p <= 0: return
    hm, name = _REF[ref]
    h = hm * px_per_m
    oy = (1 - clamp(p)) * (h + 200)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = col + (215,)
    g = ground_y + oy
    if ref == "person":
        w = h * 0.28
        d.ellipse([x - w * 0.35, g - h, x + w * 0.35, g - h + w * 0.7], fill=c)
        d.rounded_rectangle([x - w * 0.5, g - h + w * 0.75, x + w * 0.5, g - h * 0.45], radius=int(w * 0.2), fill=c)
        d.rectangle([x - w * 0.42, g - h * 0.47, x - w * 0.06, g], fill=c); d.rectangle([x + w * 0.06, g - h * 0.47, x + w * 0.42, g], fill=c)
    elif ref == "bus":
        w = h * 2.5
        d.rounded_rectangle([x - w / 2, g - h, x + w / 2, g - h * 0.12], radius=int(h * 0.12), fill=c)
        for k in range(6):
            wx = x - w / 2 + w * 0.07 + k * w * 0.15
            for yy in (g - h * 0.86, g - h * 0.5):
                d.rectangle([wx, yy, wx + w * 0.1, yy + h * 0.22], fill=(0, 0, 0, 0))
        for wx in (x - w * 0.32, x + w * 0.32):
            d.ellipse([wx - h * 0.14, g - h * 0.26, wx + h * 0.14, g], fill=c)
    elif ref == "house":
        w = h * 1.0
        d.rectangle([x - w / 2, g - h * 0.6, x + w / 2, g], fill=c)
        d.polygon([(x - w * 0.6, g - h * 0.6), (x + w * 0.6, g - h * 0.6), (x, g - h)], fill=c)
        d.rectangle([x - w * 0.1, g - h * 0.3, x + w * 0.1, g], fill=(0, 0, 0, 0))
    elif ref == "tower":
        w = h * 0.13
        d.rectangle([x - w / 2, g - h * 0.72, x + w / 2, g], fill=c)
        d.rectangle([x - w * 0.62, g - h * 0.84, x + w * 0.62, g - h * 0.72], fill=c)
        d.polygon([(x - w * 0.55, g - h * 0.84), (x + w * 0.55, g - h * 0.84), (x, g - h)], fill=c)
        d.ellipse([x - w * 0.36, g - h * 0.81, x + w * 0.36, g - h * 0.75], fill=(0, 0, 0, 0))
    elif ref == "pitch":
        w = h; th = max(18, h * 0.06)
        d.rectangle([x - w / 2, g - th, x + w / 2, g], fill=(60, 170, 70, 230), outline=c, width=4)
        d.line([(x, g - th), (x, g)], fill=c, width=4)
    img.alpha_composite(lay)
    if label and p >= 1:
        top = g - (h if ref != "pitch" else max(18, h * 0.06))
        d = ImageDraw.Draw(img)
        ax = x + (h * (1.3 if ref == "bus" else 0.55 if ref == "house" else 0.2) + 40 if ref != "pitch" else 0)
        if ref != "pitch":
            d.line([(ax, top), (ax, g)], fill="white", width=5)
            d.line([(ax - 18, top), (ax + 18, top)], fill="white", width=5); d.line([(ax - 18, g), (ax + 18, g)], fill="white", width=5)
        _label(img, x, top - 50, name, size=32, bg=INK)


# ---------------- 8. map drop ----------------
_LAND_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_land.geojson"


def _land():
    if "land" in _cache: return _cache["land"]
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ne_110m_land.geojson")
    polys = []
    try:
        if not os.path.exists(path): urllib.request.urlretrieve(_LAND_URL, path)
        gj = json.load(open(path))
        for ft in gj["features"]:
            g = ft["geometry"]
            parts = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in parts: polys.append(np.radians(np.array(poly[0], float)))
    except Exception:
        polys = []  # no internet: globe without coastlines still works
    _cache["land"] = polys
    return polys


def _ortho(lonlat, lon0, lat0, R, cx, cy):
    lon, lat = lonlat[:, 0], lonlat[:, 1]
    cosc = math.sin(lat0) * np.sin(lat) + math.cos(lat0) * np.cos(lat) * np.cos(lon - lon0)
    x = R * np.cos(lat) * np.sin(lon - lon0)
    y = R * (math.cos(lat0) * np.sin(lat) - math.sin(lat0) * np.cos(lat) * np.cos(lon - lon0))
    back = cosc < 0
    if back.any():
        n = np.hypot(x[back], y[back]) + 1e-9
        x[back] *= R / n; y[back] *= R / n
    return np.stack([cx + x, cy - y], 1), back


def map_drop(t, D, lat, lon, place, start=(20.0, -30.0), **kw):
    """Since 17 Dec 2026 this draws the new 'old atlas' map (mapkit.atlas; takes year=, route=, km=)."""
    import mapkit
    return mapkit.atlas(t, D, lat, lon, place, start=start, **kw)


def map_drop_v1(t, D, lat, lon, place, start=(20.0, -30.0)):
    """Full shot: globe spins to the spot, zooms in, pin drops, place name pops. Real coastlines (Natural Earth 1:110m)."""
    img = Image.new("RGBA", (W, H), (8, 10, 22, 255))
    rnd = random.Random(4); d = ImageDraw.Draw(img)
    for _ in range(160): d.point((rnd.randint(0, W), rnd.randint(0, H)), fill=(200, 210, 255))
    spin = ease(t / max(0.6, D * 0.45))
    zoom = ease((t - D * 0.35) / max(0.4, D * 0.4))
    lat0 = math.radians(lerp(start[0], lat, spin)); lon0 = math.radians(lerp(start[1], lon, spin))
    R = 400 * (1 + 7 * zoom ** 1.6)
    cx, cy = W / 2, 900
    glow(img, cx, cy, min(R * 1.35, 1400), (80, 140, 255), 0.35 * (1 - zoom))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(28, 62, 112))
    for la in range(-60, 90, 30):
        pts = np.radians(np.array([[lo, la] for lo in range(-180, 181, 6)], float))
        xy, back = _ortho(pts, lon0, lat0, R, cx, cy)
        seg = [tuple(p) for p, b in zip(xy, back) if not b]
        if len(seg) > 1: d.line(seg, fill=(50, 90, 140), width=2)
    for lo in range(-180, 180, 30):
        pts = np.radians(np.array([[lo, la] for la in range(-90, 91, 6)], float))
        xy, back = _ortho(pts, lon0, lat0, R, cx, cy)
        seg = [tuple(p) for p, b in zip(xy, back) if not b]
        if len(seg) > 1: d.line(seg, fill=(50, 90, 140), width=2)
    for poly in _land():
        xy, back = _ortho(poly, lon0, lat0, R, cx, cy)
        if back.all(): continue
        d.polygon([tuple(p) for p in xy], fill=(118, 150, 96), outline=(70, 96, 60))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx - R, cy - R, cx + R, cy + R], outline=(140, 200, 255, 150), width=int(10 + 30 * (1 - zoom)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    space = Image.new("RGBA", (W, H), (8, 10, 22, 255))
    img = Image.composite(img, space, m) if R < 1500 else img
    pt, _ = _ortho(np.radians(np.array([[lon, lat]], float)), lon0, lat0, R, cx, cy)
    px, py = pt[0]
    pp = pop(t, D * 0.72, 0.35)
    if pp > 0:
        drop = (1 - clamp(pp)) * 300
        glow(img, px, py, 140, (255, 60, 40), 0.6 * clamp(pp))
        d = ImageDraw.Draw(img)
        d.ellipse([px - 26, py - 9, px + 26, py + 9], fill=(0, 0, 0, 120))
        hy = py - 120 - drop
        d.line([(px, py), (px, hy + 30)], fill=INK, width=12)
        d.ellipse([px - 46, hy - 46, px + 46, hy + 46], fill=RED, outline=INK, width=8)
        d.ellipse([px - 18, hy - 24, px + 4, hy - 2], fill=(255, 160, 150))
    lp = pop(t, D * 0.8, 0.35)
    if lp > 0: _label(img, W / 2, 1420, place, size=64, bg=RED, p=lp, pad=(34, 18))
    return img


# ---------------- 9. impact pack ----------------
def shockwave(img, cx, cy, age, max_r=1300, col=(255, 230, 180)):
    if age < 0 or age > 1.0: return
    r = max_r * ease(age / 0.8) ** 0.7
    a = int(230 * (1 - age))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r * 0.9, cx + r, cy + r * 0.9], outline=col + (a,), width=int(26 + 40 * (1 - age)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    glow(img, cx, cy, r * 0.8, col, 0.5 * (1 - age))


def _impact_state(ta, impacts):
    for t0, hold in impacts:
        a = ta - t0
        if 0 <= a < 0.12: return ("white", 1 - a / 0.12 * 0.3)
        if 0.12 <= a < 0.12 + hold: return ("black", 1.0)
        if 0.12 + hold <= a < 0.12 + hold + 0.18: return ("black", 1 - (a - 0.12 - hold) / 0.18)
    return (None, 0)


def in_blackout(ta, impacts):
    k, a = _impact_state(ta, impacts)
    return k == "black" and a > 0.6


def impact_overlay(img, ta, impacts):
    """Call in frame_at after cam(): white flash for 0.12 s, then hard black for `hold` s, then a quick fade back."""
    k, a = _impact_state(ta, impacts)
    if k == "white": img.alpha_composite(Image.new("RGBA", img.size, (255, 250, 240, int(255 * a))))
    elif k == "black": img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * a))))
    return img


def impact_audio(bed, sr, t0, hold=0.7, ring_hz=4000, ring_db=-20):
    """Duck a music/SFX bed (numpy float, mono or stereo) to near-silence at t0 for `hold` s, plus a fading ring."""
    bed = bed.copy()
    n = bed.shape[0]
    i0 = int(t0 * sr); i1 = int((t0 + 0.12 + hold) * sr); i2 = int((t0 + 0.12 + hold + 0.6) * sr)
    env = np.ones(n)
    a, b = max(0, min(n, i0)), max(0, min(n, i1))
    env[a:b] = 0.04
    c = max(0, min(n, i2))
    if c > b: env[b:c] = np.linspace(0.04, 1, c - b)
    bed *= env[:, None] if bed.ndim == 2 else env
    L = int((hold + 0.6) * sr)
    tt = np.arange(L) / sr
    ring = np.sin(2 * np.pi * ring_hz * tt) * (10 ** (ring_db / 20)) * np.exp(-tt / (hold * 0.6 + 0.2)) * np.clip(tt / 0.03, 0, 1)
    j0 = int((t0 + 0.08) * sr); j1 = min(n, j0 + L)
    if j1 > j0:
        r = ring[: j1 - j0]
        if bed.ndim == 2: bed[j0:j1] += r[:, None]
        else: bed[j0:j1] += r
    return bed


# ---------------- 10. aftermath objects (respectful endings) ----------------
def helmet(img, x, y, s=1.0, col=(240, 196, 40), t=0.0):
    """An empty hard hat / diving helmet resting on the ground at (x, y = ground)."""
    _shadow(img, [x - 150 * s, y - 20 * s, x + 150 * s, y + 20 * s], rad=int(40 * s), off=(0, 6), blur=10, a=150)
    d = ImageDraw.Draw(img)
    d.chord([x - 120 * s, y - 190 * s, x + 120 * s, y + 50 * s], 180, 360, fill=col, outline=INK, width=6)
    d.ellipse([x - 150 * s, y - 34 * s, x + 150 * s, y + 6 * s], fill=mix(col, (0, 0, 0), 0.25), outline=INK, width=6)
    d.rectangle([x - 14 * s, y - 186 * s, x + 14 * s, y - 70 * s], fill=mix(col, (255, 255, 255), 0.3))
    d.arc([x - 100 * s, y - 170 * s, x + 40 * s, y - 20 * s], 200, 260, fill=(255, 255, 240), width=int(10 * s))


def stopped_clock(img, x, y, r, hh, mm, cracked=True):
    """A clock stopped at the moment of the disaster."""
    _shadow(img, [x - r, y - r, x + r, y + r], rad=int(r), off=(10, 14), blur=12, a=150)
    d = ImageDraw.Draw(img)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(70, 56, 46), outline=INK, width=8)
    fr = r * 0.86
    d.ellipse([x - fr, y - fr, x + fr, y + fr], fill=(240, 232, 214), outline=INK, width=4)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        d.line([(x + fr * 0.8 * math.cos(a), y + fr * 0.8 * math.sin(a)), (x + fr * 0.94 * math.cos(a), y + fr * 0.94 * math.sin(a))], fill=INK, width=6 if i % 3 == 0 else 3)
    ah = math.radians((hh % 12 + mm / 60) * 30 - 90); am = math.radians(mm * 6 - 90)
    d.line([(x, y), (x + fr * 0.5 * math.cos(ah), y + fr * 0.5 * math.sin(ah))], fill=INK, width=int(r * 0.07))
    d.line([(x, y), (x + fr * 0.78 * math.cos(am), y + fr * 0.78 * math.sin(am))], fill=INK, width=int(r * 0.04))
    d.ellipse([x - r * 0.06, y - r * 0.06, x + r * 0.06, y + r * 0.06], fill=RED)
    if cracked:
        pts = [(x - fr * 0.1, y - fr * 0.9), (x + fr * 0.05, y - fr * 0.45), (x - fr * 0.15, y - fr * 0.15), (x + fr * 0.2, y + fr * 0.3), (x + fr * 0.05, y + fr * 0.85)]
        d.line(pts, fill=(255, 255, 255), width=4, joint="curve")
        d.line([(x + fr * 0.05, y - fr * 0.45), (x + fr * 0.5, y - fr * 0.6)], fill=(255, 255, 255), width=3)


def boots(img, x, y, s=1.0, col=(40, 36, 34)):
    """A pair of empty work boots standing on the ground at (x, y)."""
    for k, dx in enumerate((-70, 70)):
        bx = x + dx * s
        _shadow(img, [bx - 60 * s, y - 10 * s, bx + 80 * s, y + 14 * s], rad=int(14 * s), off=(0, 4), blur=6, a=150)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([bx - 40 * s, y - 150 * s, bx + 24 * s, y - 40 * s], radius=int(12 * s), fill=col, outline=INK, width=5)
        d.rounded_rectangle([bx - 46 * s, y - 60 * s, bx + 80 * s, y], radius=int(24 * s), fill=col, outline=INK, width=5)
        d.rectangle([bx - 50 * s, y - 12 * s, bx + 84 * s, y], fill=(20, 18, 18))
        for l in range(4): d.line([(bx - 26 * s, y - 136 * s + l * 22 * s), (bx + 12 * s, y - 136 * s + l * 22 * s)], fill=(200, 190, 170), width=int(4 * s))
        d.rectangle([bx - 40 * s, y - 150 * s, bx + 24 * s, y - 138 * s], fill=YEL)


def candle(img, x, y, s, t):
    """RETIRED 4 Dec 2026 (the user's rule): no candles anywhere in the videos. The ending is the real photo
    (photo_memorial). Use stopped_clock / helmet / boots for aftermath objects."""
    raise RuntimeError("SV.candle is retired: the user doesn't want candles. End with SV.photo_memorial instead.")
    glow(img, x, y - 190 * s, 160 * s, (255, 170, 70), 0.6 + 0.08 * math.sin(t * 9))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x - 34 * s, y - 150 * s, x + 34 * s, y], radius=int(10 * s), fill=(246, 236, 218), outline=INK, width=4)
    d.ellipse([x - 34 * s, y - 160 * s, x + 34 * s, y - 140 * s], fill=(255, 248, 232), outline=INK, width=3)
    fl = 1 + 0.12 * math.sin(t * 13) + 0.06 * math.sin(t * 29)
    d.polygon([(x - 13 * s, y - 158 * s), (x + 13 * s, y - 158 * s), (x + 3 * s * math.sin(t * 7), y - (158 + 62 * fl) * s)], fill=(255, 150, 40))
    d.polygon([(x - 6 * s, y - 158 * s), (x + 6 * s, y - 158 * s), (x + 2 * s * math.sin(t * 7), y - (158 + 34 * fl) * s)], fill=(255, 240, 180))


# ---------------- 11. profile-grid cover ----------------
def cover(bg, title, kicker=None, stat=None, accent=RED):
    """A title card for the TikTok profile grid. Rendered as the LAST frame of the video and picked as the cover
    with Buffer's video metadata.thumbnailOffset (ms). The grid crops to roughly the middle 3:4, so all text sits
    between y~420 and y~1500. title: 2-4 punchy words, e.g. "EXPLODED IN 4 MILLISECONDS"; kicker: small top line,
    e.g. "SL-1 REACTOR · 1961"; stat: optional big number line, e.g. "3 DEAD"."""
    img = bg.convert("RGBA").filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 120)))
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).ellipse([-300, 200, W + 300, H - 200], fill=255)
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 200)); dark.putalpha(ImageOps.invert(vg.filter(ImageFilter.GaussianBlur(160))))
    img.alpha_composite(dark)
    d = ImageDraw.Draw(img)
    words = title.upper().split()
    lines, cur = [], ""
    f = F(BLACK, 150)
    for w_ in words:
        test = (cur + " " + w_).strip()
        if d.textlength(test, font=f) > 940 and cur: lines.append(cur); cur = w_
        else: cur = test
    lines.append(cur)
    size = 150 if len(lines) <= 3 else 120
    f = F(BLACK, size)
    while max(d.textlength(l, font=f) for l in lines) > 980 and size > 70:
        size -= 6; f = F(BLACK, size)
    lh = size * 1.02
    total = lh * len(lines)
    y = 960 - total / 2 + lh / 2
    if kicker:
        _label(img, W / 2, y - lh / 2 - 70, kicker.upper(), size=40, bg=accent, pad=(26, 14))
    d = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        col = YEL if i == len(lines) - 1 else (255, 255, 255)
        d.text((W / 2 + 6, y + 10), ln, font=f, fill=(0, 0, 0), anchor="mm", stroke_width=14, stroke_fill=(0, 0, 0))
        d.text((W / 2, y), ln, font=f, fill=col, anchor="mm", stroke_width=12, stroke_fill=INK)
        y += lh
    if stat:
        _label(img, W / 2, y - lh / 2 + 90, stat.upper(), size=54, fg=INK, bg=(255, 255, 255), pad=(30, 16))
    return img


# ---------------- 12. real-photo memorial (added 3 Dec 2026) ----------------
# Rules (claude/video-workflow-and-standard.md, "Real photo at the end"): damage, wreckage, places and rescue crews only;
# NEVER bodies, remains, injured people or identifiable victims. Photos the run finds itself must be free to use
# (public domain, CC0, CC BY, CC BY-SA); photos the user uploads to claude/photos/ are the user's call.
_UA = "AnimatedFactsBot/1.0 (https://github.com/gsmithy12/animated-tragedy-videos; history video research)"
_FREE = ("public domain", "pd", "cc0", "cc by", "cc-by", "cc by-sa", "cc-by-sa", "no restrictions")
_NOT_FREE = ("nc", "nd", "fair use", "non-free", "all rights reserved")


def _http_json(url, tries=7):
    import time
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": _UA})
            with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1: raise
            time.sleep(10 * (k + 1))


def _strip_html(s):
    import re, html
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def is_free_licence(name):
    """True for public domain, CC0, CC BY and CC BY-SA. False for anything NonCommercial/NoDerivs, fair use or unknown."""
    import re
    n = (name or "").lower().replace("_", " ")
    if re.search(r"\b(nc|nd)\b|non.?commercial|no.?deriv|fair use|non.?free|all rights reserved", n): return False
    return bool(re.search(r"public domain|\bpd\b|^pd|cc0|cc.?by(.?sa)?\b|no restrictions", n))


def commons_search(query, limit=12):
    """Search Wikimedia Commons files. Returns FREE-licensed results only: dicts with title, licence, url (original,
    on upload.wikimedia.org), width, height, description, artist, page. Check each picture yourself before using it."""
    from urllib.parse import quote
    url = ("https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&format=json"
           f"&gsrlimit={limit}&gsrsearch={quote(query)}&prop=imageinfo&iiprop=url|size|extmetadata|mime")
    out = []
    for p in (_http_json(url).get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") not in ("image/jpeg", "image/png", "image/tiff", "image/webp"): continue
        m = ii.get("extmetadata", {})
        lic = _strip_html(m.get("LicenseShortName", {}).get("value", ""))
        if not is_free_licence(lic): continue
        out.append(dict(title=p["title"], licence=lic, url=ii.get("url"), width=ii.get("width"), height=ii.get("height"),
                        description=_strip_html(m.get("ImageDescription", {}).get("value", ""))[:300],
                        artist=_strip_html(m.get("Artist", {}).get("value", ""))[:80],
                        page=ii.get("descriptionurl")))
    return out


def fetch_photo(url, path, tries=4):
    """Download an image (original from upload.wikimedia.org, or any direct URL) with a proper User-Agent; retries on 429."""
    import time
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": _UA})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f: f.write(r.read())
            Image.open(path).verify()
            return path
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(4 * (k + 1))


def commons_url(title, width=None):
    """The direct upload.wikimedia.org address of a Commons file, worked out from its name alone (no API call).
    title: "File:Name.jpg" or "Name.jpg". width: a thumbnail width in px (None = the original)."""
    import hashlib
    from urllib.parse import quote
    name = title.split(":", 1)[1] if title.lower().startswith("file:") else title
    name = name.strip().replace(" ", "_"); name = name[0].upper() + name[1:]
    h = hashlib.md5(name.encode("utf-8")).hexdigest(); q = quote(name)
    base = "https://upload.wikimedia.org/wikipedia/commons"
    if not width: return f"{base}/{h[0]}/{h[:2]}/{q}"
    tq = q + (".jpg" if name.lower().endswith((".tif", ".tiff")) else "")
    return f"{base}/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{tq}"


def commons_file(title, path, widths=(1920, 1280, 960, None)):
    """Download a Commons file by its name, skipping the Commons API (which often answers 429 from our servers):
    the original first, then ever smaller thumbnails. Returns the path, or raises if every size failed.
    Find file names with WebSearch/WebFetch on commons.wikimedia.org pages (Category: pages list them)."""
    import time
    err = None
    for rnd in range(3):                                   # Wikimedia serves only its standard thumbnail widths
        for w in widths:                                   # (..., 960, 1280, 1920, ...) to bots; pace the requests
            try: return fetch_photo(commons_url(title, w), path, tries=1)
            except Exception as e: err = e; time.sleep(3)
        time.sleep(20 * (rnd + 1))
    raise err


LIVING_PHOTO = True


def photo_memorial(t, D, photo, caption, credit, lines=("In memory of", "the 3 men", "who lost their lives"), date_line=None, tag="REAL PHOTO"):
    """Full memorial shot with the real photo. photo: PIL image or path. caption: what the photo shows, with the year
    (e.g. "The SL-1 reactor core after the explosion, 1961"). credit: e.g. "Photo: US Dept. of Energy / public domain".
    lines: 3 memorial lines (the middle one is big). Slow push-in on the photo, a 'REAL PHOTO' tag, then the memorial text."""
    if isinstance(photo, str): photo = _cache.setdefault(("path", photo), Image.open(photo).convert("RGB"))
    import hashlib
    key = _cache.get(("id", id(photo)))
    if key is None:
        key = ("ph", photo.size, hashlib.md5(photo.tobytes()).hexdigest()); _cache[("id", id(photo))] = key
    if key not in _cache:
        rgb = photo.convert("RGB")
        grey = ImageOps.autocontrast(ImageOps.grayscale(rgb), cutoff=1).convert("RGB")
        ph = Image.blend(rgb, grey, 0.55)  # slightly desaturated, archival look
        _cache[key] = ph
    ph = _cache[key]
    bkey = key + ("bg",)
    if bkey not in _cache:                                 # the blurred backdrop never changes: build it once
        img0 = Image.new("RGBA", (W, H), (10, 10, 14, 255))
        bgp = ph.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR)
        bg = ImageEnhance.Brightness(bgp.convert("RGB")).enhance(0.28).convert("RGBA")
        _cache[bkey] = Image.blend(img0, bg, 0.8)
    img = _cache[bkey].copy()
    # framed photo with slow push-in
    fw, fh_max = 940, 860
    sc = min(fw / ph.width, fh_max / ph.height, 2.6)  # don't blow small photos up into mush
    pw, phh = int(ph.width * sc), int(ph.height * sc)
    if LIVING_PHOTO:                                       # 24 Dec 2026: the photo gains depth (livephoto.py)
        import livephoto
        crop = livephoto.frame(ph, pw, phh, t, D)
    else:
        z = 1.0 + 0.08 * ease(t / max(D, 0.1))
        zw, zh = int(pw * z), int(phh * z)
        big = ph.resize((zw, zh), Image.LANCZOS)
        crop = big.crop(((zw - pw) // 2, (zh - phh) // 2, (zw - pw) // 2 + pw, (zh - phh) // 2 + phh))
    a = ease(t / 0.5)
    x0, y0 = (W - pw) // 2, 330 + (fh_max - phh) // 2
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _shadow(fl, [x0 - 14, y0 - 14, x0 + pw + 14, y0 + phh + 14], rad=6, off=(10, 16), blur=16, a=170)
    ImageDraw.Draw(fl).rectangle([x0 - 12, y0 - 12, x0 + pw + 12, y0 + phh + 12], fill=(236, 232, 222, 255))
    fl.paste(crop.convert("RGBA"), (x0, y0))
    if a < 1: fl.putalpha(fl.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(fl)
    # credit strip on the photo
    f_c = F(MED, 24)
    cw = ImageDraw.Draw(img).textlength(credit, font=f_c)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rectangle([x0 + pw - cw - 24, y0 + phh - 40, x0 + pw, y0 + phh], fill=(0, 0, 0, 150))
    ld.text((x0 + pw - 12, y0 + phh - 20), credit, font=f_c, fill=(235, 235, 235), anchor="rm")
    img.alpha_composite(lay)
    _label(img, x0 + 120, y0 - 10, tag, size=34, bg=RED, p=pop(t, 0.3, 0.3), pad=(18, 10))
    # caption + memorial text
    d = ImageDraw.Draw(img)
    cy = y0 + phh + 70
    f1 = F(MED, 40)
    words, cur, rows = caption.split(), "", []
    for w_ in words:
        test = (cur + " " + w_).strip()
        if d.textlength(test, font=f1) > 900 and cur: rows.append(cur); cur = w_
        else: cur = test
    rows.append(cur)
    q = ease((t - 0.6) / 0.6)
    for r_ in rows:
        d.text((W / 2, cy), r_, font=f1, fill=(int(225 * q), int(225 * q), int(230 * q)), anchor="mm"); cy += 52
    m = ease((t - 1.4) / 0.8)
    if m > 0:
        cy += 40
        c1 = tuple(int(v * m) for v in (190, 190, 200)); c2 = tuple(int(v * m) for v in (255, 255, 255))
        d.text((W / 2, cy), lines[0], font=F(MED, 44), fill=c1, anchor="mm"); cy += 76
        d.text((W / 2, cy), lines[1], font=F(BLACK, 78), fill=c2, anchor="mm"); cy += 80
        d.text((W / 2, cy), lines[2], font=F(MED, 44), fill=c1, anchor="mm"); cy += 64
        if date_line: d.text((W / 2, cy), date_line, font=F(MED, 34), fill=tuple(int(v * m) for v in (140, 140, 150)), anchor="mm")
    return img



def count_to(t, t0, dur, target, start=0):
    """Value for SV.counter: eases from start to EXACTLY target over dur seconds, then holds the target."""
    if t <= t0: return float(start)
    if t >= t0 + dur: return float(target)
    p = (t - t0) / dur
    return start + (target - start) * (1 - (1 - p) ** 3)
