"""sfx.py: original, code-synthesised sound effects for Animated Facts (built 10 Dec 2026). No samples, no copyright.

Every sound is built from several layers (a sharp transient, a body, a tail) and is DIFFERENT every time it is called
(pitch, timing, layer mix and texture vary with the seed), so a video with ten impacts never hears the same one twice.
Everything is placed in STEREO with distance (far sounds are quieter, duller and more reverberant) and can move
across the stereo field with the thing on screen.

    import sfx as FXA
    bus = FXA.Bus(DUR)                                      # stereo effects bus for the whole video
    bus.add(FXA.explosion(size=1.0), t=12.4, gain=1.0, pan=0.3, dist=0.2)
    bus.add(FXA.collapse(2.5), t=20.1, pan=-0.2)
    bus.add(FXA.whoosh("swish"), t=cut - 0.25, pan=FXA.sweep(-0.8, 0.8))   # a moving sound: pan glides
    bus.bed(FXA.ambience("wind", D), t=S["s_toll"])          # a continuous background bed (fades in and out)
    sfx = bus.mix()                                          # (N, 2) float array, reverb included

    In the sound file: bed = music[:, None] * 0.45 + sfx * 1.2 (music from MU.score is mono), then duck it under the voice
    and run SV.impact_audio on it exactly as before (it accepts stereo), and write the stereo mix.

THE CATALOGUE (all return mono float arrays at SR; size / intensity 0.3-2):
  Impacts:     explosion(size)  collapse(dur, size)  impact(kind="concrete"|"metal"|"wood"|"body_of_water")  sub_drop()  hit()
  Breaking:    glass(amount)  metal_snap()  metal_groan(dur)  creak(dur, material)  wood_crack()  rubble(dur)
  Water:       water_rush(dur)  wave_crash(size)  splash(size)  bubbles(dur)  drip()
  Fire & air:  fire(dur)  whoosh(kind="swish"|"deep"|"riser"|"reverse")  wind(dur, gust)  gas_hiss(dur)  steam(dur)
  Machines:    alarm(dur, kind="klaxon"|"siren"|"bell")  geiger(dur, rate)  engine(dur, rpm)  electric(dur)  radio(dur)
  People:      footsteps(dur, pace, surface)  crowd(dur, mood="murmur"|"gasp"|"cheer")  heartbeat(dur, bpm)  breath()
  Time & UI:   clock(dur, bpm)  tick(pitch)  pop()  stamp()  typewriter(n)  counter_ticks(dur, n)  camera_flash()
  Beds:        ambience(kind="wind"|"room"|"sea"|"city"|"fire"|"rain"|"night"|"underground", dur)
Use 2-4 effects per shot, sync them to what is on screen, and give every moving thing its own sound."""
import math
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
_rng = np.random.default_rng(1)


def seed(s):
    """Fix the random variation (same video -> same sounds when re-rendered)."""
    global _rng
    _rng = np.random.default_rng(s)


def _r(a, b): return float(_rng.uniform(a, b))
def _t(d): return np.arange(int(max(d, 0.001) * SR)) / SR
def _n(d): return _rng.standard_normal(int(max(d, 0.001) * SR))
def _bp(x, lo, hi, o=2): return sosfilt(butter(o, [max(20, lo), min(SR / 2 - 100, hi)], "bandpass", fs=SR, output="sos"), x)
def _lp(x, f, o=2): return sosfilt(butter(o, min(SR / 2 - 100, f), "lowpass", fs=SR, output="sos"), x)
def _hp(x, f, o=2): return sosfilt(butter(o, max(20, f), "highpass", fs=SR, output="sos"), x)


def _fade(x, a=0.01, b=0.05):
    n = len(x); e = np.ones(n); ia, ib = min(n, int(a * SR)), min(n, int(b * SR))
    if ia: e[:ia] = np.linspace(0, 1, ia)
    if ib: e[-ib:] *= np.linspace(1, 0, ib)
    return x * e


def _norm(x, g=1.0):
    m = np.max(np.abs(x)) + 1e-9
    return x / m * g


def _place(out, sig, i):
    if i >= len(out) or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    j = min(len(out), i + len(sig)); out[i:j] += sig[: j - i]


def _chirp(f0, f1, d, curve=3.0):
    x = _t(d); f = f1 + (f0 - f1) * np.exp(-x * curve)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def _modal(d, freqs, decays, amps):
    """Ringing object: a sum of decaying partials (metal, glass, bells)."""
    x = _t(d); out = np.zeros(len(x))
    for f, k, a in zip(freqs, decays, amps): out += a * np.sin(2 * np.pi * f * x + _r(0, 6.28)) * np.exp(-x * k)
    return out


def _grains(d, rate, make, spread=1.0, decay=0.0):
    """Scatter short sounds (debris, crackles, drops) randomly over d seconds; rate per second, thinning with decay."""
    out = np.zeros(int(d * SR) + SR)
    n = int(d * rate)
    for _ in range(n):
        u = _rng.random() ** (1 + decay * 2)
        g = make(); i = int(u * d * spread * SR)
        _place(out, g * (1 - u * decay * 0.8), i)
    return out[: int(d * SR)]


# ---------------- impacts ----------------
def explosion(size=1.0):
    """Crack, a deep pitch-dropping boom, a rolling roar, debris raining down and a distant echo. ~3-5 s."""
    d = 3.0 + 1.5 * size
    x = _t(d)
    crack = _hp(_n(0.08), 1500) * np.exp(-_t(0.08) * 60) * 1.4
    boom = _chirp(_r(70, 95) * (1.2 - 0.2 * size), _r(24, 32), d, _r(2.5, 4)) * np.exp(-x * _r(1.2, 1.8) / size)
    roar = _lp(_n(d), _r(500, 900)) * np.exp(-x * 1.4 / size) * np.minimum(1, x / 0.03) * 1.3
    roar *= 1 + 0.35 * np.sin(2 * np.pi * _r(3, 6) * x)                       # it rolls, not a flat hiss
    debris = _grains(d * 0.8, 40 * size, lambda: _bp(_n(0.05), _r(800, 4000), _r(4500, 9000)) * np.exp(-_t(0.05) * _r(60, 140)) * _r(0.1, 0.5), 1.0, 1.0)
    out = boom * 1.6 + roar
    _place(out, crack, 0)
    _place(out, debris * 0.7, int(0.25 * SR))
    echo = _lp(out, 400) * 0.25                                                 # a slap back off far buildings / hills
    _place(out, echo, int(_r(0.35, 0.6) * SR))
    return _norm(_fade(out, 0.0, 0.6), 1.0)


def collapse(dur=2.5, size=1.0):
    """A structure coming down: a series of heavy crashes at uneven times, steel snapping, rubble pouring, dust settling."""
    out = np.zeros(int((dur + 2.5) * SR))
    t0 = 0.0
    while t0 < dur:
        s = impact("concrete", _r(0.6, 1.2) * size)
        _place(out, s * _r(0.5, 1.0) * (1 - 0.4 * t0 / dur), int(t0 * SR))
        if _rng.random() < 0.4: _place(out, metal_snap() * _r(0.3, 0.6), int((t0 + _r(0, 0.1)) * SR))
        t0 += _r(0.12, 0.45)
    _place(out, rubble(dur + 1.5) * 0.6, int(0.1 * SR))
    _place(out, _lp(_n(dur + 2), 140) * np.exp(-_t(dur + 2) * 0.9) * 0.9, 0)     # the floor shaking
    return _norm(_fade(out, 0.0, 0.8), 1.0)


def impact(kind="concrete", size=1.0):
    """One heavy hit: concrete, metal, wood or body_of_water."""
    d = 1.2 + 0.6 * size; x = _t(d)
    thump = _chirp(_r(90, 130), _r(40, 55), d, 8) * np.exp(-x * 9 / size)
    if kind == "metal":
        ring = _modal(d, [f * _r(0.95, 1.05) for f in (_r(180, 320) * k for k in (1, 2.76, 5.4, 8.9))], (3, 4, 6, 9), (1, 0.6, 0.4, 0.2))
        body = ring * 0.6 + _bp(_n(d), 800, 5000) * np.exp(-x * 40)
    elif kind == "wood":
        body = _modal(d, [_r(140, 260), _r(400, 700)], (14, 22), (1, 0.5)) + _bp(_n(d), 300, 3000) * np.exp(-x * 35)
    elif kind == "body_of_water":
        return splash(size)
    else:
        body = _bp(_n(d), 120, 2500) * np.exp(-x * 14) * 1.2 + _lp(_n(d), 300) * np.exp(-x * 5)
    return _norm(_fade(thump * 1.3 + body, 0.0, 0.2), 1.0)


def sub_drop(d=2.2):
    """A cinematic low 'hit' that drops in pitch: for the moment the twist lands or a title slams in."""
    x = _t(d)
    return _norm(_chirp(_r(95, 115), 32, d, 2.2) * np.exp(-x * 1.6) + _lp(_n(d), 200) * np.exp(-x * 6) * 0.5, 1.0)


def hit():
    """A short punchy hit for text slamming in, stamps and freeze-frames."""
    d = 0.7; x = _t(d)
    return _norm(_chirp(160, 50, d, 14) * np.exp(-x * 8) + _bp(_n(d), 1000, 6000) * np.exp(-x * 45) * 0.7, 1.0)


# ---------------- breaking ----------------
def glass(amount=1.0):
    """Glass shattering: a bright smash, dozens of ringing shards at random pitches, then tinkling bits settling."""
    d = 1.6 + amount * 0.8
    out = _hp(_n(0.25), 2500) * np.exp(-_t(0.25) * 18) * 1.2
    out = np.concatenate([out, np.zeros(int(d * SR) - len(out))])
    shard = lambda: _modal(0.3, [_r(2200, 7500)], [_r(18, 40)], [1]) * _r(0.2, 0.8)
    out += _grains(d, 45 * amount, shard, 0.9, 1.2) * 0.6
    return _norm(_fade(out, 0, 0.3), 1.0)


def metal_snap():
    """A steel member snapping: a sharp crack and a short, bright ring."""
    d = 1.0; x = _t(d)
    crack = _hp(_n(d), 2000) * np.exp(-x * 90) * 1.5
    ring = _modal(d, [_r(600, 1400) * k for k in (1, 2.4, 3.9)], (8, 12, 18), (1, 0.5, 0.3))
    return _norm(crack + ring * 0.5, 1.0)


def metal_groan(dur=2.0, pitch=1.0):
    """Steel under stress: a low, uneven groan with stick-slip creaks (rivets, beams, a hull)."""
    x = _t(dur)
    f = 55 * pitch * (1 + 0.3 * np.sin(2 * np.pi * _r(0.3, 0.7) * x) + 0.08 * np.sin(2 * np.pi * _r(5, 9) * x))
    ph = np.cumsum(f) / SR
    tone = _bp(2 * (ph % 1) - 1, 80, 1200) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * _r(1.5, 3) * x)))
    out = tone * 0.8 + _grains(dur, 6, lambda: creak(_r(0.08, 0.2), "metal") * _r(0.3, 0.8), 1.0) * 0.6
    return _norm(_fade(out, 0.1, 0.2), 1.0)


def creak(dur=0.6, material="wood"):
    """A creak: a rapid train of tiny slips (wood: warm, metal: bright)."""
    lo, hi = (250, 1800) if material == "wood" else (700, 4000)
    out = np.zeros(int(dur * SR)); i = 0
    rate = _r(120, 260)
    while i < len(out):
        p = _bp(_n(0.012), lo, hi) * np.exp(-_t(0.012) * 300)
        _place(out, p * (0.5 + 0.5 * math.sin(math.pi * i / len(out))), i)
        i += int(SR / (rate * (0.7 + 0.6 * _rng.random())))
    return _norm(out, 1.0)


def wood_crack():
    d = 0.8; x = _t(d)
    return _norm(_bp(_n(d), 200, 4000) * np.exp(-x * 30) + _modal(d, [_r(120, 220)], [12], [1]) * 0.6, 1.0)


def rubble(dur=2.0):
    """Stones, plaster and dust trickling and settling (tapers off)."""
    stone = lambda: _bp(_n(0.06), _r(300, 1500), _r(2000, 7000)) * np.exp(-_t(0.06) * _r(50, 120)) * _r(0.2, 1)
    out = _grains(dur, 70, stone, 1.0, 1.2) + _hp(_n(dur), 1500) * np.exp(-_t(dur) * 1.5) * 0.15
    return _norm(_fade(out, 0.02, 0.3), 1.0)


# ---------------- water ----------------
def water_rush(dur=3.0, size=1.0):
    """A flood or a burst dam: a deep, churning roar with surging waves inside it."""
    x = _t(dur)
    low = _lp(_n(dur), 220) * (1 + 0.5 * np.sin(2 * np.pi * _r(0.4, 0.8) * x)) * 1.4
    mid = _bp(_n(dur), 400, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * _r(1.5, 3) * x + 1))
    spray = _hp(_n(dur), 4000) * 0.25
    return _norm(_fade(low * size + mid + spray, 0.3, 0.6), 1.0)


def wave_crash(size=1.0):
    d = 2.5 + size; x = _t(d)
    env = np.minimum(1, x / 0.15) * np.exp(-x * 1.3 / size)
    return _norm(_fade((_lp(_n(d), 600) * 1.2 + _bp(_n(d), 1500, 7000) * 0.6) * env, 0, 0.5), 1.0)


def splash(size=1.0):
    d = 1.3 + 0.5 * size; x = _t(d)
    plop = _chirp(_r(300, 500), _r(80, 140), d, 25) * np.exp(-x * 20)
    wash = _bp(_n(d), 500, 6000) * np.minimum(1, x / 0.02) * np.exp(-x * 3.5 / size)
    drops = _grains(d, 25 * size, lambda: drip() * _r(0.1, 0.4), 0.8, 1.0)
    return _norm(plop * 0.7 + wash + drops * 0.5, 1.0)


def bubbles(dur=2.0):
    bub = lambda: _chirp(_r(300, 900), _r(900, 1800), 0.06, -20) * np.exp(-_t(0.06) * 50) * _r(0.2, 0.8)
    return _norm(_grains(dur, 30, bub), 1.0)


def drip():
    d = 0.15; x = _t(d)
    return _chirp(_r(900, 1400), _r(1800, 2600), d, -25) * np.exp(-x * 40)


# ---------------- fire & air ----------------
def fire(dur=3.0, size=1.0):
    """A fire: a breathing low roar plus random crackles and pops."""
    x = _t(dur)
    roar = _lp(_n(dur), 350) * (0.7 + 0.3 * np.sin(2 * np.pi * _r(0.5, 1.2) * x)) * size
    crack = lambda: _hp(_n(0.02), 1500) * np.exp(-_t(0.02) * 250) * _r(0.2, 1)
    pops = _grains(dur, 25 * size, crack)
    return _norm(_fade(roar + pops * 0.8, 0.2, 0.4), 1.0)


def whoosh(kind="swish", d=None):
    """Transitions and fast movement. swish: quick and bright; deep: big and low; riser: a rising swell into a
    moment; reverse: sucks in to a hit."""
    if kind == "riser":
        d = d or 2.0; x = _t(d); m = x / d
        tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * m ** 2) / SR) * 0.3
        return _norm((_bp(_n(d), 300, 6000) * m ** 2 + tone * m ** 3), 1.0)
    if kind == "reverse":
        d = d or 1.0; x = _t(d); m = x / d
        return _norm(_bp(_n(d), 200, 5000) * m ** 3, 1.0)
    d = d or (0.4 if kind == "swish" else 0.9); x = _t(d); m = x / d
    lo, hi = (900, 7000) if kind == "swish" else (120, 1800)
    a = _bp(_n(d), lo, (lo + hi) / 2); b = _bp(_n(d), (lo + hi) / 2, hi)
    out = (a * (1 - m) + b * m) * np.sin(np.pi * m) ** 1.5
    return _norm(out, 1.0)


def wind(dur=4.0, gust=0.5):
    x = _t(dur)
    g = 0.6 + gust * (0.5 * np.sin(2 * np.pi * _r(0.1, 0.25) * x) + 0.3 * np.sin(2 * np.pi * _r(0.4, 0.8) * x + 2))
    howl = np.sin(2 * np.pi * np.cumsum(_r(300, 500) * (1 + 0.2 * np.sin(2 * np.pi * 0.2 * x))) / SR) * 0.05 * gust
    return _norm(_fade(_bp(_n(dur), 150, 1200) * g + howl, 0.5, 0.5), 1.0)


def gas_hiss(dur=3.0):
    x = _t(dur)
    return _norm(_fade(_hp(_n(dur), 3000) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * x)), 0.2, 0.3), 1.0)


def steam(dur=2.0):
    return _norm(_fade(_bp(_n(dur), 1500, 9000) * (0.7 + 0.3 * _lp(np.abs(_n(dur)), 6)), 0.02, 0.4), 1.0)


# ---------------- machines ----------------
def alarm(dur=3.0, kind="klaxon"):
    x = _t(dur)
    if kind == "siren":
        f = 650 + 350 * np.sin(2 * np.pi * 0.35 * x)
    elif kind == "bell":
        out = np.zeros(len(x)); per = 0.06
        for k in range(int(dur / per)):
            _place(out, _modal(0.3, [2400, 2400 * 2.7], [12, 20], [1, 0.4]) * 0.6, int(k * per * SR))
        return _norm(_fade(out, 0, 0.1), 1.0)
    else:
        f = np.where((x * 1.6) % 1 < 0.6, 440, 0.0)
    ph = np.cumsum(f) / SR
    sq = np.sign(np.sin(2 * np.pi * ph)) * (f > 0)
    return _norm(_fade(_lp(sq, 2500) * 0.8, 0.01, 0.1), 1.0)


def geiger(dur=3.0, rate=8.0, rate_end=None):
    """Radiation counter clicks; rate (clicks/s) can climb to rate_end over the duration."""
    rate_end = rate_end or rate
    out = np.zeros(int(dur * SR)); t0 = 0.0
    while t0 < dur:
        r = rate + (rate_end - rate) * t0 / dur
        _place(out, _bp(_n(0.004), 2000, 8000) * _r(0.6, 1.0), int(t0 * SR))
        t0 += _rng.exponential(1 / max(r, 0.1))
    return _norm(out, 1.0)


def engine(dur=3.0, rpm=1.0):
    x = _t(dur); f = 30 * rpm * (1 + 0.03 * np.sin(2 * np.pi * 0.7 * x))
    ph = np.cumsum(f) / SR
    return _norm(_fade(_lp(np.sign(np.sin(2 * np.pi * ph)) * 0.4 + _n(dur) * 0.4, 400 * rpm), 0.2, 0.3), 1.0)


def electric(dur=1.0):
    x = _t(dur)
    buzz = np.sign(np.sin(2 * np.pi * 100 * x)) * 0.3
    zaps = _grains(dur, 12, lambda: _hp(_n(0.03), 2500) * _r(0.3, 1))
    return _norm(_fade(_bp(buzz, 100, 3000) + zaps, 0.01, 0.1), 1.0)


def radio(dur=2.0):
    x = _t(dur)
    return _norm(_fade(_bp(_n(dur), 800, 3500) * (0.5 + 0.5 * (np.sin(2 * np.pi * 3 * x) > 0)), 0.02, 0.1), 1.0)


# ---------------- people ----------------
def footsteps(dur=2.0, pace=2.0, surface="hard"):
    """Steps at `pace` per second (walking ~2, running ~3.4). surface: hard, gravel, wood, metal, water."""
    lo, hi = {"hard": (200, 3000), "gravel": (800, 7000), "wood": (150, 1500), "metal": (500, 5000), "water": (400, 6000)}[surface]
    out = np.zeros(int(dur * SR)); t0 = _r(0, 0.1)
    while t0 < dur:
        st = _bp(_n(0.09), lo, hi) * np.exp(-_t(0.09) * _r(40, 70)) * _r(0.6, 1)
        if surface == "metal": st = st + _modal(0.09, [_r(800, 1500)], [25], [0.4])[: len(st)]
        _place(out, st, int(t0 * SR)); t0 += (1 / pace) * _r(0.92, 1.08)
    return _norm(out, 1.0)


def crowd(dur=3.0, mood="murmur"):
    """Many voices, no words: murmur (talking), gasp (a shocked intake together), cheer."""
    x = _t(dur)
    if mood == "gasp":
        d = 1.2; x = _t(d)
        env = np.minimum(1, x / 0.08) * np.exp(-x * 3)
        out = sum(_bp(_n(d), f * 0.8, f * 1.25) * _r(0.5, 1) for f in (700, 1200, 2400)) * env
        return _norm(out, 1.0)
    out = np.zeros(len(x))
    for f in (350, 600, 900, 1400, 2400):                                   # formant bands of speech
        lfo = 0.5 + 0.5 * np.sin(2 * np.pi * _r(2, 5) * x + _r(0, 6.28))
        out += _bp(_n(dur), f * 0.8, f * 1.2) * lfo * _r(0.5, 1)
    if mood == "cheer": out *= 1.5 + np.sin(2 * np.pi * 0.3 * x)
    return _norm(_fade(out, 0.3, 0.4), 1.0)


def heartbeat(dur=4.0, bpm=70, bpm_end=None):
    """Lub-dub; can speed up to bpm_end (tension)."""
    bpm_end = bpm_end or bpm
    out = np.zeros(int(dur * SR)); t0 = 0.0
    while t0 < dur:
        b = bpm + (bpm_end - bpm) * t0 / dur
        for off, g in ((0.0, 1.0), (0.16, 0.7)):
            _place(out, _chirp(70, 40, 0.18, 20) * np.exp(-_t(0.18) * 25) * g, int((t0 + off) * SR))
        t0 += 60 / b
    return _norm(out, 1.0)


def breath():
    d = 1.0; x = _t(d)
    return _norm(_bp(_n(d), 500, 3000) * np.sin(np.pi * x / d) ** 2, 1.0)


# ---------------- time & UI ----------------
def tick(pitch=1.0):
    d = 0.05; x = _t(d)
    return _bp(_n(d), 2500 * pitch, 6500 * pitch) * np.exp(-x * 120)


def clock(dur=4.0, bpm=60):
    out = np.zeros(int(dur * SR)); t0 = 0.0; k = 0
    while t0 < dur:
        _place(out, _modal(0.12, [_r(2000, 2200) if k % 2 == 0 else _r(1600, 1750)], [60], [1]), int(t0 * SR)); t0 += 60 / bpm; k += 1
    return _norm(out, 1.0)


def pop():
    d = 0.12; x = _t(d)
    return _norm(_chirp(_r(500, 800), _r(1200, 1800), d, -30) * np.exp(-x * 40), 1.0)


def stamp():
    d = 0.6; x = _t(d)
    return _norm(_chirp(120, 60, d, 20) * np.exp(-x * 25) + _bp(_n(d), 300, 3000) * np.exp(-x * 30) * 0.8, 1.0)


def typewriter(n=8, rate=12):
    out = np.zeros(int((n / rate + 0.3) * SR))
    for k in range(n):
        key = _bp(_n(0.05), 1500, 6000) * np.exp(-_t(0.05) * 90) + _modal(0.05, [_r(700, 900)], [80], [0.3])
        _place(out, key * _r(0.6, 1), int(k / rate * _r(0.9, 1.1) * SR))
    return _norm(out, 1.0)


def counter_ticks(dur=1.0, n=20):
    """A counter rolling up: ticks that speed up and rise in pitch, ending on a firm final tick."""
    out = np.zeros(int((dur + 0.3) * SR))
    for k in range(n):
        u = k / max(1, n - 1); tk = dur * (1 - (1 - u) ** 2)
        _place(out, tick(0.8 + 0.6 * u) * (0.5 + 0.5 * u), int(tk * SR))
    _place(out, hit() * 0.5, int(dur * SR))
    return _norm(out, 1.0)


def camera_flash():
    d = 0.5; x = _t(d)
    return _norm(_hp(_n(d), 3000) * np.exp(-x * 30) + np.sin(2 * np.pi * np.cumsum(3000 + 4000 * x) / SR) * np.exp(-x * 8) * 0.2, 1.0)


# ---------------- ambience beds ----------------
def ambience(kind="wind", dur=4.0):
    """A quiet, continuous background so no shot is ever dead silent: wind, room, sea, city, fire, rain, night,
    underground."""
    x = _t(dur)
    if kind == "wind": out = wind(dur, 0.4)
    elif kind == "room": out = _lp(_n(dur), 300) * 0.5 + _bp(_n(dur), 100, 140) * 0.3
    elif kind == "sea": out = _lp(_n(dur), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.12 * x) ** 2)
    elif kind == "city": out = _lp(_n(dur), 500) * 0.6 + crowd(dur) * 0.15 + engine(dur, 0.8) * 0.1
    elif kind == "fire": out = fire(dur, 0.6)
    elif kind == "rain": out = _hp(_n(dur), 1500) * 0.4 + _grains(dur, 120, lambda: drip() * _r(0.05, 0.2))
    elif kind == "night": out = _lp(_n(dur), 300) * 0.3 + _grains(dur, 3, lambda: _modal(0.15, [_r(3500, 4500)], [30], [0.15]))
    elif kind == "underground": out = _lp(_n(dur), 150) * 0.6 + _grains(dur, 1.5, lambda: drip() * 0.4)
    else: raise ValueError(kind)
    return _norm(_fade(out, 0.6, 0.6), 1.0)


# ---------------- stereo bus ----------------
def sweep(p0, p1):
    """A pan that glides from p0 to p1 over the sound (-1 = left, 1 = right): for things moving across the screen."""
    return ("sweep", p0, p1)


def _reverb_ir(d=1.4):
    x = _t(d)
    ir = _n(d) * np.exp(-x * 4.5)
    ir = _lp(ir, 5000)
    ir[0] = 0
    return ir / np.sqrt(np.sum(ir ** 2)) * 0.6


class Bus:
    """A stereo effects bus for one video. add() places a sound at time t with gain, pan (-1..1 or sweep()) and dist
    (0 = right in front, 1 = far away: quieter, duller, wetter). bed() adds a quiet continuous background. mix()
    returns the (N, 2) result with a shared reverb, levelled so the loudest moment peaks at 1."""

    def __init__(self, dur, sr=SR):
        self.N = int(dur * sr)
        self.dry = np.zeros((self.N, 2)); self.wet = np.zeros(self.N)

    def add(self, sig, t, gain=1.0, pan=0.0, dist=0.0):
        sig = sig * gain * (1 - 0.65 * dist)
        if dist > 0.05: sig = _lp(sig, 12000 - 10000 * dist)
        n = len(sig)
        if isinstance(pan, tuple):
            p = np.linspace(pan[1], pan[2], n)
        else:
            p = np.full(n, float(pan))
        a = (p + 1) * math.pi / 4
        st = np.stack([sig * np.cos(a), sig * np.sin(a)], 1) * math.sqrt(2)
        i = int(t * SR)
        if i >= self.N or i + n <= 0: return
        if i < 0: st = st[-i:]; sig = sig[-i:]; i = 0
        j = min(self.N, i + len(st))
        self.dry[i:j] += st[: j - i] * (1 - 0.5 * dist)
        self.wet[i:j] += sig[: j - i] * (0.15 + 0.6 * dist)

    def bed(self, sig, t, gain=0.12):
        """A background bed: quiet, wide (slightly different left and right), faded in and out."""
        n = len(sig)
        d2 = np.roll(sig, int(0.013 * SR))
        st = np.stack([sig, d2], 1) * gain
        i = int(t * SR)
        if i >= self.N: return
        j = min(self.N, i + n); self.dry[i:j] += st[: j - i]

    def mix(self):
        ir = _reverb_ir()
        wl = fftconvolve(self.wet, ir)[: self.N]; wr = fftconvolve(self.wet, np.roll(ir, 211))[: self.N]
        out = self.dry + np.stack([wl, wr], 1)
        return out / (np.max(np.abs(out)) + 1e-9)


# ---------------- the final mix (added 10 Dec 2026: the music was too quiet in the posted videos) ----------------
def master(voice, music, sfx=None, impacts=(), music_db=-10.0, pause_lift_db=5.0, sfx_db=-2.0, fade_out=0.8):
    """Mix voice + music + effects at FIXED, measured levels, so the music is always clearly audible on a phone.
    voice: mono float array (the voiceover); music: mono (MU.score); sfx: (N, 2) from Bus.mix() or None;
    impacts: [(t0, hold), ...] for SV.impact_audio. Levels are set from loudness (RMS), not peaks, so every
    music style sits at the same level:
      - music_db: the music's level under the voice AS HEARD ON A PHONE speaker (-10 setting = about -7 to -9 dB: clearly there, words on top;
        before 10 Dec it was about -20 dB on a phone, close to inaudible). The music is EQ'd for phones first.
      - pause_lift_db: how much the music swells back up in the pauses between phrases (+5 dB)
      - sfx_db: the loudest effect peaks relative to the voice's peaks (-2 dB)
    Returns an (N, 2) float32 array to write as the stereo mix (then loudnorm to -14 LUFS as before)."""
    import severity as SV
    N = len(voice)
    v = voice / (np.max(np.abs(voice)) + 1e-9) * 0.9
    blk = 441
    bl = np.abs(v)[: N - N % blk].reshape(-1, blk).max(axis=1)
    eb = np.zeros_like(bl); cur = 0.0
    for i, x in enumerate(bl):
        cur = x if x > cur else cur * 0.965; eb[i] = cur
    e = np.concatenate([np.repeat(eb, blk), np.zeros(N - len(bl) * blk)])
    speech = e > 0.3
    v_rms = np.sqrt(np.mean(v[speech] ** 2)) if speech.any() else 0.1
    m = np.zeros(N); m[: min(N, len(music))] = music[:N]
    if np.max(np.abs(m)) > 0:
        # Phone speakers can't play below ~350 Hz, where most of the scores' energy is. So: trim the deep sub-bass,
        # lift the mids, and add the harmonics of the bass line (so the low notes are heard on a phone as well) ...
        low = _lp(m, 220)
        m = _hp(m, 70) + 0.9 * _bp(m, 400, 5000) + 0.35 * _bp(np.tanh(low / (np.max(np.abs(low)) + 1e-9) * 3), 300, 1800) * np.max(np.abs(low))
    phone = lambda x: _bp(x, 350, 8000, 4)
    pm = phone(m)
    loud = np.abs(m) > np.max(np.abs(m)) * 0.02 if np.max(np.abs(m)) > 0 else np.zeros(N, bool)
    m_rms = (np.sqrt(np.mean(pm[loud] ** 2)) if loud.any() else 1.0) + 1e-9
    pv = phone(v); pv_rms = np.sqrt(np.mean(pv[speech] ** 2)) if speech.any() else 0.1
    # ... and set the level from what a PHONE plays (350 Hz - 8 kHz), not from the full range
    m = m / m_rms * pv_rms * 10 ** ((music_db + pause_lift_db) / 20)        # level in the pauses ...
    duck = 1 - (1 - 10 ** (-pause_lift_db / 20)) * np.clip(e / 0.5, 0, 1)    # ... dipping by pause_lift_db under words
    bed = np.stack([m * duck, m * duck], 1)
    if sfx is not None:
        s = np.zeros((N, 2)); s[: min(N, len(sfx))] = sfx[:N]
        s = s / (np.max(np.abs(s)) + 1e-9) * 0.9 * 10 ** (sfx_db / 20)
        s *= (1 - 0.35 * np.clip(e / 0.5, 0, 1))[:, None]                    # effects step back a little under words
        bed = bed + s
    for t0, hold in impacts:
        bed = SV.impact_audio(bed, SR, t0, hold)
    mix = v[:, None] + bed
    tt = np.arange(N) / SR
    mix *= np.minimum(1, (N / SR - tt) / fade_out)[:, None]
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    return mix.astype(np.float32)
