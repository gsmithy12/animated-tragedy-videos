"""footage.py: short REAL photo / REAL footage inserts inside a video (built 10 Dec 2026).

A 1-2.5 s cut to real material at the twist or the impact, then back to the animation. The clip (or photo) is framed
on a dark, blurred copy of itself, with a red "REAL FOOTAGE" / "REAL PHOTO" tag and a credit strip, a slow push-in,
and a quick white flash in. Same content rules as the memorial photo (claude/real-photos.md): free-to-use or
user-supplied material only; NEVER bodies, remains, injured people or children: check EVERY frame of a clip.

USE:
    import footage as FT
    CLIP = FT.load_clip("clip.mp4", start=12.0, dur=2.0)          # or FT.load_photo("photo.jpg")
    def s_real(t, D): return FT.real_insert(t, D, CLIP, "Photo: NASA / public domain")
    # put s_real in SHOTS like any other shot; skip captions on it (like the photo memorial) or keep one short line.

Finding material: Wikimedia Commons video search works like SV.commons_search but with gsrsearch=filetype:video
plus the topic; NASA, the US National Archives and Internet Archive public-domain films are also free to use.
Download with SV.fetch_photo(url, path) (it works for any file). Record the source and licence in the fact notes.
Cost: loading about 1 s per clip; about 15-25 ms per frame (uint8 + OpenCV).
"""
import subprocess, json
import numpy as np
import cv2
from PIL import Image, ImageDraw
import severity as SV
from severity import W, H, F, BLACK, MED, RED, ease, pop

BOX_W, BOX_H = 960, 1040          # the framed area (keeps clear of the title banner and the caption zone)
BOX_Y = 300


class Clip:
    def __init__(self, frames, fps, kind):
        self.frames, self.fps, self.kind = frames, fps, kind     # frames: list of uint8 BGR arrays sized to fit the box
        self._bg = {}

    def frame(self, t):
        i = min(len(self.frames) - 1, int(t * self.fps)) if self.kind == "video" else 0
        return i, self.frames[i]

    def background(self, i, fr):
        if i not in self._bg:                                    # dark blurred copy, done at quarter size and cached
            small = cv2.resize(fr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            small = cv2.GaussianBlur(small, (0, 0), 9)
            small = cv2.convertScaleAbs(small, alpha=0.32, beta=0)
            self._bg[i] = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
        return self._bg[i]


def _fit(img):
    h, w = img.shape[:2]
    s = min(BOX_W / w, BOX_H / h, 2.6)                           # never enlarge more than 2.6x (no mush)
    return cv2.resize(img, (int(w * s) // 2 * 2, int(h * s) // 2 * 2), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)


def load_clip(path, start=0.0, dur=2.0, fps=30):
    """Read dur seconds of a video from start, sized to fit the frame box."""
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                      "-of", "json", path], capture_output=True, text=True).stdout)["streams"][0]
    w, h = info["width"], info["height"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", path, "-t", f"{dur:.3f}", "-r", str(fps),
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    if n == 0: raise ValueError(f"no frames read from {path}")
    arr = np.frombuffer(raw[: n * w * h * 3], np.uint8).reshape(n, h, w, 3)
    return Clip([_fit(f) for f in arr], fps, "video")


def load_photo(path):
    img = cv2.imread(path, cv2.IMREAD_COLOR)
    if img is None: raise ValueError(f"cannot read {path}")
    return Clip([_fit(img)], 30, "photo")


def check_sheet(clip, out_png, cols=6):
    """Contact sheet of EVERY 5th frame of a clip, to check it by eye (no bodies, injured people or children)."""
    frames = clip.frames[::5] or clip.frames
    th = [cv2.resize(f, (240, int(240 * f.shape[0] / f.shape[1]))) for f in frames]
    hmax = max(t.shape[0] for t in th); rows = (len(th) + cols - 1) // cols
    sheet = np.zeros((rows * hmax, cols * 240, 3), np.uint8)
    for k, t in enumerate(th):
        r, c = divmod(k, cols); sheet[r * hmax: r * hmax + t.shape[0], c * 240: c * 240 + 240] = t
    cv2.imwrite(out_png, sheet)
    return out_png


def real_insert(t, D, clip, credit, label=None):
    """Full shot showing the real clip or photo. Returns an RGBA PIL image like every shot function."""
    i, fr = clip.frame(t)
    canvas = clip.background(i, fr).copy()
    h, w = fr.shape[:2]
    if clip.kind == "photo":                                     # 24 Dec 2026: real photos gain depth (livephoto.py)
        import livephoto
        if not hasattr(clip, "_pil"): clip._pil = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        crop = cv2.cvtColor(np.asarray(livephoto.frame(clip._pil, w, h, t, max(D, 2.5), strength=1.3)), cv2.COLOR_RGB2BGR)
    else:
        z = 1.0 + 0.06 * ease(t / max(D, 0.1))                   # slow push-in
        zw, zh = int(w * z), int(h * z)
        big = cv2.resize(fr, (zw, zh), interpolation=cv2.INTER_LINEAR)
        x0, y0 = (zw - w) // 2, (zh - h) // 2
        crop = big[y0:y0 + h, x0:x0 + w]
    px, py = (W - w) // 2, BOX_Y + (BOX_H - h) // 2
    cv2.rectangle(canvas, (px - 10, py - 10), (px + w + 10, py + h + 10), (222, 232, 236), -1)   # light frame
    canvas[py:py + h, px:px + w] = crop
    a = min(1.0, t / 0.12)                                       # quick white flash in
    if a < 1: canvas = cv2.addWeighted(canvas, a, np.full_like(canvas, 245), 1 - a, 0)
    img = Image.fromarray(cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)).convert("RGBA")
    d = ImageDraw.Draw(img)
    f = F(MED, 24); cw = d.textlength(credit, font=f)
    d.rectangle([px + w - cw - 24, py + h - 40, px + w, py + h], fill=(0, 0, 0))
    d.text((px + w - 12, py + h - 20), credit, font=f, fill=(235, 235, 235), anchor="rm")
    tag = label or ("REAL FOOTAGE" if clip.kind == "video" else "REAL PHOTO")
    SV._label(img, px + 150, py - 12, tag, size=36, bg=RED, p=pop(t, 0.08, 0.25), pad=(18, 10))
    if clip.kind == "video":                                     # blinking red dot, like a recording
        if int(t * 2) % 2 == 0: d.ellipse([px + w - 46, py + 18, px + w - 22, py + 42], fill=RED)
    return img
