"""livephoto.py: bring a real photo to life (24 Dec 2026; the user's favourite idea from the backlog).

A small depth model (Depth Anything V2 small, Apache-2.0, ONNX, run ONCE per photo on the CPU in about 1.5 s) tells
how far away each part of the photo is. Each frame then moves a virtual camera slowly into the scene: near things
(the ship, the wreck, the people) drift and grow more than the far background, so the still photo gains real depth,
like a documentary "2.5D" shot. Faint drifting dust in front and a slow haze in the distance make the air feel real.
It only moves the real pixels: nothing is generated or invented, so the photo stays a genuine record.

USE: frame(photo_rgb_PIL, w, h, t, D, seed=0) -> PIL RGB image of w x h (the photo, alive at time t of a D-second shot).
     SV.photo_memorial uses it automatically (SV.LIVING_PHOTO = False turns it off). FT.real_insert photos can call it too.
Cost: about 6-10 ms per frame after the one-off depth pass. If the model is missing it falls back to a plain push-in.
"""
import os, hashlib
import numpy as np, cv2
from PIL import Image

_HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(_HERE, "models", "depth_anything_v2_small_q.onnx")
_sess = None
_cache = {}


def _session():
    global _sess
    if _sess is None:
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = 2
        _sess = ort.InferenceSession(MODEL, o, providers=["CPUExecutionProvider"])
    return _sess


def depth(rgb):
    """rgb: HxWx3 uint8. Returns HxW float32, 1 = nearest, 0 = farthest, smoothed for warping."""
    s = _session()
    x = cv2.resize(rgb, (518, 518), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    x = ((x - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)).transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {s.get_inputs()[0].name: x})[0][0]
    d = cv2.resize(d, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_CUBIC)
    lo, hi = np.percentile(d, 2), np.percentile(d, 99.5)
    d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
    # grow near objects a little over their background and soften, so edges move as one piece (no tearing)
    k = max(3, int(min(rgb.shape[:2]) * 0.012) | 1)
    d = cv2.dilate(d, np.ones((k, k), np.uint8))
    d = cv2.GaussianBlur(d, (0, 0), k * 0.8)
    return d.astype(np.float32)


def _prep(photo, w, h):
    fast = (id(photo), photo.size, w, h)
    if fast in _cache: return _cache[_cache[fast]]
    rgb = np.asarray(photo.convert("RGB"))
    key = (hashlib.md5(rgb.tobytes()).hexdigest(), w, h)
    _cache[fast] = key
    if key in _cache: return _cache[key]
    M = 1.16                                                       # margin so the camera move never shows an edge
    big = cv2.resize(rgb, (int(w * M), int(h * M)), interpolation=cv2.INTER_AREA if rgb.shape[1] > w * M else cv2.INTER_CUBIC)
    try:
        d = depth(rgb)
        d = cv2.resize(d, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR)
    except Exception as e:                                         # no model / no onnxruntime: plain push-in
        print("livephoto: depth unavailable, plain push-in:", e)
        d = np.full(big.shape[:2], 0.5, np.float32)
    # camera path: push toward the nearest big object (the subject), with a slight sideways drift
    hh, ww = d.shape
    sm = cv2.GaussianBlur(d, (0, 0), ww * 0.08)
    cy, cx = np.unravel_index(np.argmax(sm), sm.shape)
    fx = float(np.clip((cx / ww - 0.5) * 0.6, -0.15, 0.15)); fy = float(np.clip((cy / hh - 0.5) * 0.6, -0.12, 0.12))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    _cache[key] = (big, d, fx, fy, xx, yy)
    return _cache[key]


def _ease(x): x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def frame(photo, w, h, t, D, seed=0, strength=1.0):
    big, d, fx, fy, xx, yy = _prep(photo, w, h)
    BH, BW = d.shape
    p = _ease(t / max(D, 0.1)) * 0.85 + 0.15 * min(1.0, t / max(D, 0.1))   # starts moving at once, settles at the end
    # where each output pixel looks in the big photo: a gentle dolly in + sideways parallax by depth
    u = (xx - w / 2) / (w / 2); v = (yy - h / 2) / (h / 2)
    dd = cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR)       # depth seen at the output pixel (good for small moves)
    zoom = 1 + strength * p * (0.05 + 0.10 * dd)                     # near things grow more than far things
    side = strength * (p - 0.5) * 0.045 * (dd - 0.35)                # and slide sideways more
    lift = strength * (p - 0.5) * 0.018 * (dd - 0.35)
    sx = BW / 2 + (u / zoom + fx * p * 0.35 - side) * (w / 2)
    sy = BH / 2 + (v / zoom + fy * p * 0.35 - lift) * (h / 2)
    out = cv2.remap(big, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    out = _atmosphere(out, dd, t, seed)
    return Image.fromarray(out)


_dust = {}
def _atmosphere(img, dd, t, seed):
    """A slow haze drifting through the far part of the scene and a few dust motes drifting in front."""
    h, w = img.shape[:2]
    k = (w, h, seed)
    if k not in _dust:
        rng = np.random.default_rng(seed)
        n = rng.normal(0, 1, (h // 8 + 2, w // 4 + 2)).astype(np.float32)
        haze = cv2.resize(cv2.GaussianBlur(n, (0, 0), 3), (w * 2, h + 16), interpolation=cv2.INTER_CUBIC)
        haze = np.clip(haze * 0.5 + 0.5, 0, 1)
        motes = [(rng.uniform(0, w), rng.uniform(0, h), rng.uniform(1.2, 3.2), rng.uniform(-6, 6), rng.uniform(-14, -4), rng.uniform(0.25, 0.7)) for _ in range(28)]
        _dust[k] = (haze, motes)
    haze, motes = _dust[k]
    off = int(t * 14) % w
    hz = haze[8:8 + h, off:off + w] * (1 - dd) ** 1.5 * 0.10
    out = img.astype(np.float32)
    out = out * (1 - hz[..., None]) + 235 * hz[..., None]
    lay = np.zeros((h, w), np.float32)
    for x, y, r, vx, vy, a in motes:
        px = int((x + vx * t) % w); py = int((y + vy * t) % h)
        cv2.circle(lay, (px, py), int(r + 0.5), a * (0.6 + 0.4 * np.sin(t * 2 + x)), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.2)
    out = out * (1 - lay[..., None] * 0.6) + 245 * lay[..., None] * 0.6
    return np.clip(out, 0, 255).astype(np.uint8)
