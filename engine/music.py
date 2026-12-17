"""music.py v2: original, code-composed background music for Animated Tragedy (rewritten 17 Dec 2026).

What changed from v1 (user, 17 Dec: "I don't want it to stop half way ... more eerie music like horror that conveys
the severity of the situation and how brutal some of these are"):
  - The music NEVER stops. v1 cut to silence at the impact and then played a near-silent pad until the photo.
    Now the impact LANDS in the music (a braam, a sub hit and a bell), the aftermath is a full, heavy, mournful section
    at the same level as the build, and it flows straight into the memorial without a gap.
  - Three darker, horror-led styles built from eerie sounds: formant choir, a detuned music-box melody, tolling bells,
    braams, bowed-metal scrapes, an endless (Shepard) riser, a heartbeat and a distorted low pulse.
  - Every video gets its own key and melody from `seed` (vidkit passes one from the banner), so the videos don't
    all sound the same.

USE (vidkit does this for you):  music = MU.score(style, DUR, SR, impact=PEAK, coda=S["s_photo"], seed=N)
STYLES (pick by story; record it in the script's fact notes):
    "dread"  (old name "horror") - invisible or creeping killers and mysteries: gas, radiation, smog, cold, a hidden crack.
    "brutal" (old name "epic")   - violent forces: explosions, collapses, dam failures, fires, ships and rigs going over.
    "lament" (old name "piano")  - slow human tragedies: people trapped, long rescues, cover-ups, a ship sinking slowly.
Returns a mono float array, peak 1.0. Mix it with sfx.master() (it sets the level for phones). Render cost: about 3-5 s.
"""
import zlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

_rng = np.random.default_rng(7)
KEY = 0                                   # semitone shift applied by hz(); score() sets it per video
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
ALIASES = {"horror": "dread", "epic": "brutal", "piano": "lament"}


def hz(name):
    """'D3' -> frequency (shifted by the current KEY)."""
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[n] + 12 * (o + 1) - 69 + KEY) / 12)


def _lp(x, f, sr, o=2): return sosfilt(butter(o, min(f, sr * 0.45), "lowpass", fs=sr, output="sos"), x)
def _hp(x, f, sr, o=2): return sosfilt(butter(o, f, "highpass", fs=sr, output="sos"), x)
def _bp(x, lo, hi, sr, o=2): return sosfilt(butter(o, [lo, min(hi, sr * 0.45)], "bandpass", fs=sr, output="sos"), x)


def _add(buf, sig, t0, sr, g=1.0):
    i = int(t0 * sr)
    if i >= len(buf) or i + len(sig) <= 0: return
    if i < 0: sig, i = sig[-i:], 0
    j = min(len(buf), i + len(sig)); buf[i:j] += g * sig[: j - i]


def _reverb(x, sr, secs=2.6, wet=0.3):
    n = int(secs * sr); tt = np.arange(n) / sr
    ir = _rng.standard_normal(n) * np.exp(-tt * 2.8); ir = _lp(ir, 4500, sr); ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    return x * (1 - wet) + fftconvolve(x, ir)[: len(x)] * wet


def _env(tt, d, att, rel):
    return np.clip(np.minimum(tt / max(att, 1e-3), (d - tt) / max(rel, 1e-3)), 0, 1)


# ---------------- instruments ----------------
def piano_note(f, d, sr, vel=0.6, detune_cents=0.0):
    f = f * 2 ** (detune_cents / 1200)
    tt = np.arange(int(d * sr)) / sr
    B = 0.0004
    s = np.zeros_like(tt)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > sr * 0.45: break
        s += np.sin(2 * np.pi * fk * tt + _rng.uniform(0, 6.28)) * np.exp(-tt * (0.9 + 0.55 * k) * (f / 260) ** 0.3) / k ** 1.3
    hammer = _hp(_rng.standard_normal(len(tt)), 1500, sr) * np.exp(-tt * 90) * 0.06
    s = (s + hammer) * (1 - np.exp(-tt * 400))
    tail = int(min(len(tt), 0.08 * sr)); s[-tail:] *= np.linspace(1, 0, tail)
    return s * vel


def strings(f, d, sr, bright=1800, vib=4.5, att=0.6, rel=0.8, voices=5, trem=0.0):
    tt = np.arange(int(d * sr)) / sr
    s = np.zeros_like(tt)
    for v in range(voices):
        det = 1 + (v - voices // 2) * 0.0035
        ph = 2 * np.pi * np.cumsum(f * det * (1 + 0.004 * np.sin(2 * np.pi * (vib + v * 0.3) * tt + v))) / sr
        s += 2 * ((ph / (2 * np.pi)) % 1) - 1
    s = _lp(s / voices, bright, sr)
    if trem: s *= 0.55 + 0.45 * np.sin(2 * np.pi * trem * tt) ** 2       # nervous string tremolo
    return s * _env(tt, d, att, rel)


def choir(freqs, d, sr, vowel="oo", att=1.8, rel=1.8):
    """A wordless choir: detuned saws through vowel formants. Eerie on 'oo', mournful on 'ah', hushed on 'mm'."""
    tt = np.arange(int(d * sr)) / sr
    s = np.zeros_like(tt)
    for f in freqs:
        for v in range(3):
            vib = 1 + 0.006 * np.sin(2 * np.pi * (4.8 + 0.4 * v) * tt + _rng.uniform(0, 6.28))
            ph = np.cumsum(f * (1 + (v - 1) * 0.005) * vib) / sr
            s += 2 * (ph % 1) - 1
    F = {"oo": ((330, .9), (870, .45), (2240, .12)), "ah": ((730, 1.), (1090, .6), (2440, .22)),
         "mm": ((280, 1.), (1100, .12), (2400, .04))}[vowel]
    out = sum(g * _bp(s, f * 0.82, f * 1.18, sr) for f, g in F)
    out += _bp(_rng.standard_normal(len(tt)), 900, 3200, sr) * 0.03 * np.std(out) / 0.3     # breath
    return out * _env(tt, d, att, rel) / (len(freqs) * 3)


def music_box(f, sr, d=2.6, vel=0.6, wobble=0.006):
    """A slightly broken music box: metal tines with tape wobble, so it sounds old and wrong."""
    tt = np.arange(int(d * sr)) / sr
    w = 1 + wobble * np.sin(2 * np.pi * 0.7 * tt + _rng.uniform(0, 6.28))
    ph = 2 * np.pi * np.cumsum(f * w) / sr
    s = np.sin(ph) * np.exp(-tt * 1.9) + 0.32 * np.sin(3.0 * ph) * np.exp(-tt * 5) + 0.12 * np.sin(5.4 * ph) * np.exp(-tt * 11)
    s += _hp(_rng.standard_normal(len(tt)), 3000, sr) * np.exp(-tt * 300) * 0.15
    return s * (1 - np.exp(-tt * 900)) * vel


def bell(f, sr, d=6.0, g=1.0):
    """A low tolling bell (church-bell partials: hum, prime, minor third, fifth, octave ...)."""
    tt = np.arange(int(d * sr)) / sr
    s = np.zeros_like(tt)
    for r, a, k in ((0.5, 1.0, 0.35), (1, .8, .6), (1.19, .65, .8), (1.5, .4, 1.0), (2, .5, 1.2), (2.5, .2, 1.6),
                    (2.66, .28, 1.8), (3.0, .18, 2.3), (4.0, .1, 3.0)):
        if f * r < sr * 0.45: s += a * np.sin(2 * np.pi * f * r * tt + _rng.uniform(0, 6.28)) * np.exp(-tt * k)
    s += _bp(_rng.standard_normal(len(tt)), 1500, 6000, sr) * np.exp(-tt * 60) * 0.3          # the strike
    return s * (1 - np.exp(-tt * 600)) * g / 2.5


def braam(f, sr, d=3.0, g=1.0):
    """The cinematic horror 'braam': low brass cluster (root, octave and a clashing semitone), growling and opening up."""
    tt = np.arange(int(d * sr)) / sr
    s = np.zeros_like(tt)
    for m, a in ((1, 1.0), (2, 0.7), (2 * 2 ** (1 / 12), 0.35), (1.5, 0.3)):
        for v in (-1, 1):
            ph = np.cumsum(f * m * (1 + v * 0.004) * (1 + 0.01 * np.sin(2 * np.pi * 7 * tt))) / sr
            s += a * (2 * (ph % 1) - 1)
    s = np.tanh(s * 0.9)
    open_ = np.clip(tt / 0.35, 0, 1) * np.exp(-tt * 0.7)                      # filter opens, then closes
    out = _lp(s, 350, sr) * (1 - open_) + _lp(s, 2600, sr) * open_
    return out * _env(tt, d, 0.06, 1.4) * g * 0.5


def scrape(sr, d=3.0, g=1.0):
    """Bowed metal: inharmonic, slowly swelling, a little detuned. Creepy under quiet narration."""
    tt = np.arange(int(d * sr)) / sr
    base = _rng.uniform(600, 1100)
    s = np.zeros_like(tt)
    for r in (1, 1.41, 1.93, 2.62, 3.37):
        glide = 1 + 0.02 * np.sin(2 * np.pi * _rng.uniform(0.2, 0.5) * tt)
        s += np.sin(2 * np.pi * np.cumsum(base * r * glide) / sr) * _rng.uniform(0.3, 1) / r
    s += _bp(_rng.standard_normal(len(tt)), base * 0.9, base * 1.3, sr, 1) * 0.5
    return s * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2 * g * 0.35


def shepard(d, sr, f0=55, g=1.0):
    """An endless rising tone that never peaks: the tension riser into the impact."""
    tt = np.arange(int(d * sr)) / sr; p = tt / d
    s = np.zeros_like(tt)
    for k in range(7):
        pos = (k + p * 2.0) % 7                                                     # two octaves of rise
        f = f0 * 2 ** pos
        a = np.exp(-((pos - 3.5) ** 2) / 2.2)
        s += a * np.sin(2 * np.pi * np.cumsum(f) / sr)
    return s * (0.2 + 0.8 * p) * np.minimum(1, (d - tt) / 0.05) * g * 0.5


def heartbeat(sr, g=1.0):
    d = 0.9; tt = np.arange(int(d * sr)) / sr
    def thump(t0, a):
        x = np.clip(tt - t0, 0, None)
        return (np.sin(2 * np.pi * 48 * x) + 0.4 * np.sin(2 * np.pi * 96 * x)) * np.exp(-x * 22) * (tt >= t0) * a
    return (thump(0.0, 1.0) + thump(0.28, 0.7)) * g


def taiko(sr, g=1.0, f0=62):
    d = 1.2; tt = np.arange(int(d * sr)) / sr
    f = f0 * (1 + 0.6 * np.exp(-tt * 18))
    body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 4.5)
    slap = _lp(_rng.standard_normal(len(tt)), 900, sr) * np.exp(-tt * 35) * 0.6
    return (body + slap) * g


def clang(sr, g=1.0):
    """A distant metal hit (industrial)."""
    tt = np.arange(int(1.6 * sr)) / sr
    f = _rng.uniform(180, 260)
    s = sum(np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * k) for r, k in ((1, 3), (2.76, 4), (5.4, 6), (8.9, 9)))
    return (s + _bp(_rng.standard_normal(len(tt)), 2000, 7000, sr) * np.exp(-tt * 40)) * g * 0.3


def sub_hit(sr, g=1.0):
    tt = np.arange(int(2.5 * sr)) / sr
    f = 30 + 40 * np.exp(-tt * 6)
    return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / sr)) * np.exp(-tt * 1.6) * g


def pulse_note(f, d, sr, bright=900):
    """One note of the low, distorted pulse (its harmonics carry it on phone speakers)."""
    tt = np.arange(int(d * sr)) / sr
    s = sum(2 * ((np.cumsum(np.full(len(tt), f * m)) / sr) % 1) - 1 for m in (1, 1.003))
    s = np.tanh(_lp(s, bright, sr) * 2.5)
    return s * np.exp(-tt * 6) * (1 - np.exp(-tt * 300))


# kept for older sound files that import them
def riser(d, sr, g=1.0): return shepard(d, sr, g=g)
def glass(f, d, sr):
    tt = np.arange(int(d * sr)) / sr
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 0.8) * (1 - np.exp(-tt * 30)) * 0.25
def brass(f, d, sr, att=0.35): return braam(f, sr, d)


# ---------------- harmony and melody ----------------
# Minor with a flattened second (Phrygian colour): the darkest common sound in film horror.
DREAD = [["A2", "E3", "A3", "C4"], ["A#2", "F3", "A#3", "D4"], ["A2", "E3", "A3", "C4"], ["E2", "B2", "E3", "G3"]]
PROG = [["A2", "E3", "A3", "C4"], ["F2", "C3", "F3", "A3"], ["C3", "G3", "C4", "E4"], ["G2", "D3", "G3", "B3"]]
AFTER = [["D3", "A3", "D4", "F4"], ["A2", "E3", "A3", "C4"], ["A#2", "F3", "A#3", "D4"], ["E2", "B2", "E3", "G#3"]]
CODA = [["D3", "A3", "D4", "F4"], ["A2", "E3", "A3", "C4"], ["F2", "C3", "A3", "E4"], ["A2", "E3", "A3", "C4"]]
# melodies as (semitones above A4, beats): music box / high voice
MOTIFS = [[(7, 1), (8, 1), (7, 1), (3, 1), (2, 2), (0, 2)],
          [(0, 1), (3, 1), (7, 1), (8, 2), (7, 1), (3, 2)],
          [(12, 1.5), (11, .5), (8, 1), (7, 2), (3, 1), (7, 2)],
          [(3, 1), (2, 1), (3, 1), (7, 1), (8, 2), (-1, 2)],
          [(8, 2), (7, 1), (3, 1), (5, 1), (3, 1), (2, 2)]]


def _melody(buf, motif, t0, t1, sr, beat, g, octave=0, gap=2.0, wobble=0.006):
    """Repeat a motif on the music box from t0 to t1, each repeat a little more out of tune."""
    t, rep = t0, 0
    while t < t1 - 0.5:
        for semi, beats in motif:
            if t >= t1 - 0.3: break
            f = 440 * 2 ** ((semi + 12 * octave + KEY) / 12) * 2 ** (_rng.uniform(-8, 8) * (1 + rep) / 1200)
            _add(buf, music_box(f, sr, vel=0.6, wobble=wobble * (1 + 0.5 * rep)), t, sr, g)
            t += beats * beat
        t += gap; rep += 1


def _chords(prog, t0, t1, bar):
    i, t = 0, t0
    while t < t1:
        yield t, min(bar, t1 - t), prog[i % len(prog)]
        t += bar; i += 1


def _unit(x):
    r = np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)) if np.any(np.abs(x) > 1e-4) else 1.0
    return x / (r + 1e-9)


def score(style, dur, sr=44100, impact=None, hold=None, coda=None, seed=7):
    """Return mono music (peak 1.0) for a video of `dur` s. impact: when the disaster strikes (the music builds to it
    and the hit lands on it); coda: when the real-photo memorial starts. `hold` is accepted for old calls and ignored:
    the music no longer stops at the impact."""
    global _rng, KEY
    style = ALIASES.get(style, style)
    if style not in ("dread", "brutal", "lament"): raise ValueError("style must be dread, brutal or lament")
    seed = seed if isinstance(seed, int) else zlib.crc32(str(seed).encode())
    _rng = np.random.default_rng(seed)
    KEY = int(_rng.choice([-3, -2, 0, 1, 2, 3]))                 # each video in its own key ...
    motif = MOTIFS[int(_rng.integers(len(MOTIFS)))]              # ... with its own melody
    N = int(dur * sr); t = np.arange(N) / sr
    imp = impact if impact is not None else dur * 0.55
    imp = float(np.clip(imp, 1.5, dur - 2.0))
    cod = coda if coda is not None else dur - 4.0
    cod = float(np.clip(cod, imp + 1.0, dur - 0.5))
    build = np.clip(t / imp, 0, 1)
    L = {k: np.zeros(N) for k in ("bed", "pad", "mel", "perc", "hit", "fx")}

    # ---- shared: the choir pad runs the WHOLE video (this is what keeps the music continuous) ----
    pre = DREAD if style != "lament" else PROG
    for s0, d, ch in _chords(pre, 0, imp, 4.0):
        _add(L["pad"], choir([hz(n) for n in ch[1:]], d + 1.6, sr, "oo", att=1.2 if s0 else 0.4, rel=1.6), s0, sr)
    for s0, d, ch in _chords(AFTER, imp, cod, 4.0):
        _add(L["pad"], choir([hz(n) for n in ch[1:]], d + 1.6, sr, "ah", att=0.3 if s0 == imp else 1.2, rel=1.6), s0, sr)
    for s0, d, ch in _chords(CODA, cod, dur, 3.2):
        _add(L["pad"], choir([hz(n) for n in ch[1:]], d + 1.6, sr, "mm", att=1.0, rel=1.6), s0, sr)
    # ---- shared: the impact lands IN the music ----
    _add(L["hit"], braam(hz("A1"), sr, 3.5, 1.0), imp, sr)
    _add(L["hit"], sub_hit(sr, 0.8), imp, sr)
    _add(L["hit"], bell(hz("A3"), sr, 7.0, 0.9), imp, sr)
    rd = min(6.0, imp * 0.6)
    _add(L["fx"], shepard(rd, sr, f0=hz("A1") / 2), imp - rd, sr)
    # ---- shared: aftermath bells toll until the memorial, and a last soft bell opens it ----
    tb = imp + 3.2
    while tb < cod - 1.0:
        _add(L["perc"], bell(hz("A3") if style != "lament" else hz("E3"), sr, 6.0, 0.55), tb, sr); tb += 3.2
    _add(L["perc"], bell(hz("A4"), sr, 6.0, 0.35), cod, sr)

    if style == "dread":
        drone = sum(2 * ((t * hz(n) * m) % 1) - 1 for n, m in (("A1", 1), ("A1", 1.006), ("A#1", 1), ("E2", 0.998)))
        L["bed"] = np.tanh(_lp(drone, 380, sr) * 2.0) * (0.45 + 0.55 * build) * (1 + 0.25 * np.sin(2 * np.pi * 0.11 * t))
        _melody(L["mel"], motif, 0.4, imp - rd - 0.3, sr, 0.55, 1.0, octave=1)
        _melody(L["mel"], motif, imp + 1.6, cod, sr, 0.75, 0.9, octave=1, gap=2.5)
        ts = 2.5
        while ts < imp - 1.5:
            _add(L["fx"], scrape(sr, 3.2, 0.9), ts, sr); ts += _rng.uniform(5.0, 7.5)
        hb = imp * 0.35
        while hb < imp - 0.3:
            _add(L["perc"], heartbeat(sr, 0.9), hb, sr); hb += 1.3 - 0.6 * (hb / imp)
        hb = imp + 1.0                                             # a slow, heavy heartbeat carries the aftermath
        while hb < cod - 0.5:
            _add(L["perc"], heartbeat(sr, 0.6), hb, sr); hb += 1.6
        for k in range(int((cod - imp) / 6.4)):
            _add(L["hit"], braam(hz("A1"), sr, 3.0, 0.45), imp + 6.4 * (k + 1), sr)
    elif style == "brutal":
        p8, k, tp = 0.25, 0, 0.0
        while tp < dur:                                            # distorted low pulse: 8ths, then half-time after the impact
            if tp < cod:
                ch = (DREAD if tp < imp else AFTER)[int(tp / 2.0) % 4]
                if tp < imp or k % 2 == 0:
                    g = (0.55 + 0.45 * min(1, tp / imp)) if tp < imp else 0.75
                    _add(L["bed"], pulse_note(hz(ch[0]) / 2, 0.5, sr, 1100 + 1300 * min(1, tp / imp)), tp, sr, g * (1 if k % 4 == 0 else 0.7))
            tp += p8; k += 1
        for s0, d, ch in _chords(DREAD, 0.8, imp - 0.3, 2.0):   # nervous string tremolo clusters
            for n in ch[1:]:
                _add(L["pad"], strings(hz(n) * 2, d + 0.4, sr, 1400 + 2400 * s0 / imp, att=0.3, rel=0.3, voices=3, trem=7), s0, sr, 0.25)
        tt0, k = 0.0, 0
        while tt0 < cod:
            if (tt0 > imp * 0.33 and tt0 < imp and k % 4 in (0, 3)) or (tt0 > imp + 1 and k % 8 == 0):
                _add(L["perc"], taiko(sr, 1.0 if k % 4 == 0 else 0.6, f0=80), tt0, sr)
            if tt0 < imp and k % 16 == 8 and tt0 > 2: _add(L["perc"], clang(sr, 0.9), tt0, sr)
            tt0 += 0.25; k += 1
        for tb in np.arange(0.0, imp - 2.5, 8.0):                 # a braam on the hook, then every 8 s
            _add(L["hit"], braam(hz("A1"), sr, 3.0, 0.55 if tb else 0.75), tb, sr)
        for k in range(int((cod - imp) / 4.0)):                   # aftermath: braams like aftershocks
            _add(L["hit"], braam(hz("A1"), sr, 3.0, 0.5), imp + 4.0 * (k + 1), sr)
        _melody(L["mel"], motif, imp + 1.8, cod, sr, 0.7, 0.8, octave=1, gap=2.2)
    else:  # lament
        beat, k, tt0 = 0.5, 0, 0.0
        while tt0 < cod:                                           # an old, slightly out-of-tune piano
            pr = PROG if tt0 < imp else AFTER
            ch = pr[int(tt0 / (beat * 8)) % 4]
            sparse = tt0 > imp and k % 2 == 1
            if not sparse:
                n = ch[[1, 2, 3, 2, 1, 2, 3, 2][k % 8]]
                vel = (0.4 + 0.3 * min(1, tt0 / imp)) if tt0 < imp else 0.45
                _add(L["mel"], piano_note(hz(n), 2.4, sr, vel, _rng.uniform(-12, 12)), tt0, sr)
                if k % 8 == 0: _add(L["mel"], piano_note(hz(ch[0]) / 2, 3.5, sr, vel, _rng.uniform(-8, 8)), tt0, sr)
            tt0 += beat; k += 1
        for f in ("A0", "A#0", "E1"):                              # low piano cluster on the impact
            _add(L["hit"], piano_note(hz(f), 4.0, sr, 0.9), imp, sr)
        _melody(L["fx"], motif, imp * 0.15, imp - rd, sr, 0.8, 0.6, octave=2, gap=3.0)
        L["bed"] = np.tanh(_lp(sum(2 * ((t * hz(n) * m) % 1) - 1 for n, m in (("A1", 1), ("A1", 1.005))), 300, sr) * 1.5)
        hb = imp * 0.5
        while hb < imp - 0.3:
            _add(L["perc"], heartbeat(sr, 0.7), hb, sr); hb += 1.2 - 0.4 * (hb / imp)

    # ---- mix the layers at set loudness, with a gentle swell into the impact; no section drops out ----
    sec = np.where(t < imp, 0.7 + 0.3 * build, np.where(t < cod, 0.95, 0.8))
    G = {"dread":  dict(bed=0.55, pad=0.8, mel=0.55, perc=0.6, hit=1.0, fx=0.45),
         "brutal": dict(bed=0.8, pad=0.7, mel=0.45, perc=0.8, hit=1.0, fx=0.4),
         "lament": dict(bed=0.25, pad=0.65, mel=0.9, perc=0.5, hit=0.8, fx=0.35)}[style]
    buf = np.zeros(N)
    for k, x in L.items():
        if not np.any(x): continue
        x = _unit(x)
        if k in ("bed", "perc", "mel") and style != "lament":
            x = x * np.where(t > cod, np.clip((cod + 1.5 - t) / 1.5, 0, 1), 1)  # these hand over to the coda piano
        buf += G[k] * x * (sec if k not in ("hit",) else 1)
    co = np.zeros(N); _coda(co, cod, dur, sr, 1.0)
    buf += 0.7 * _unit(co) * (t >= cod) * np.clip((t - cod) / 0.3, 0, 1)
    buf = _reverb(buf, sr, 2.6 if style != "brutal" else 2.0, 0.32 if style != "brutal" else 0.24)
    buf = _hp(buf, 30, sr)
    buf *= np.clip((dur - t) / 1.0, 0, 1) * np.clip(t / 0.03, 0, 1)
    return buf / (np.max(np.abs(buf)) + 1e-9)


def _coda(buf, t0, t1, sr, gain=0.7):
    """Soft piano under the memorial: slow broken chords, iv - i - VI - i."""
    beat = 0.62; t = t0; k = 0
    while t < t1 - 0.4:
        ch = CODA[(k // 4) % len(CODA)]
        n = ch[[0, 2, 3, 2][k % 4]] if k % 4 else ch[0]
        _add(buf, piano_note(hz(n), 3.2, sr, 0.5 if k % 4 else 0.7), t, sr, gain)
        if k % 4 == 0: _add(buf, piano_note(hz(ch[1]) / 2, 3.5, sr, 0.35), t, sr, gain)
        t += beat; k += 1


if __name__ == "__main__":
    import subprocess, time
    sr = 44100
    for st in ("dread", "brutal", "lament"):
        t0 = time.time()
        m = score(st, 36.0, sr, impact=20.0, coda=31.0, seed=st)
        ph = _bp(m, 350, 8000, sr, 4)
        sec = [round(20 * np.log10(np.sqrt(np.mean(ph[i * sr:(i + 1) * sr] ** 2)) + 1e-9), 1) for i in range(36)]
        print(st, f"{time.time() - t0:.1f}s", "phone-band dB per second:", sec, flush=True)
        (np.stack([m, m], 1) * 0.8).astype(np.float32).tofile(f"/tmp/music_{st}.f32")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", f"/tmp/music_{st}.f32",
                        "-b:a", "192k", f"/tmp/music_{st}.mp3"], check=True)
