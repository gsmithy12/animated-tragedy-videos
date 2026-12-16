"""music.py: original, code-generated background music for Animated Facts (built 9 Dec 2026).

Three styles that lead storytelling videos on TikTok (piano, horror, epic instrumental), all composed by code, so there
is no copyright risk. Every score follows the story's shape: tension builds to the impact, cuts to silence for the
blackout, then a soft piano coda plays under the real-photo memorial.

USE (in the video's sound file, in place of the old drone/pad/sad/piano music block):
    import music as MU
    music = MU.score("horror", DUR, SR, impact=IMP, hold=HOLD, coda=S["s_photo"])
    # then mix as before: music is normalised to peak 1.0; keep it ~12-15 dB under the voice (the old mix's 0.45 * duck works)

STYLES (choose the one that fits the story; record the choice in the script's fact notes):
    "horror" - invisible or creeping danger, a slow build (radiation, gas, smog, a hidden crack, a mystery).
    "epic"   - big, violent forces (explosions, dam failures, storms, ships and rigs going over).
    "piano"  - human, slow-burn tragedies (trapped people, a long wait for rescue, a quiet cover-up).
Render cost: about 2-4 s of CPU for a 40 s video.
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

_rng = np.random.default_rng(7)
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name):
    """'D3' -> frequency."""
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((NOTE[n] + 12 * (o + 1) - 69) / 12)


def _lp(x, f, sr, o=2): return sosfilt(butter(o, min(f, sr * 0.45), "lowpass", fs=sr, output="sos"), x)
def _hp(x, f, sr, o=2): return sosfilt(butter(o, f, "highpass", fs=sr, output="sos"), x)


def _add(buf, sig, t0, sr, g=1.0):
    i = int(t0 * sr)
    if i >= len(buf) or i + len(sig) <= 0: return
    if i < 0: sig, i = sig[-i:], 0
    j = min(len(buf), i + len(sig)); buf[i:j] += g * sig[: j - i]


def _reverb(x, sr, secs=2.2, wet=0.28):
    n = int(secs * sr); tt = np.arange(n) / sr
    ir = _rng.standard_normal(n) * np.exp(-tt * 3.2); ir = _lp(ir, 5000, sr); ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    return x * (1 - wet) + fftconvolve(x, ir)[: len(x)] * wet


# ---------------- instruments ----------------
def piano_note(f, d, sr, vel=0.6):
    tt = np.arange(int(d * sr)) / sr
    B = 0.0004  # slight inharmonicity, like real strings
    s = np.zeros_like(tt)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > sr * 0.45: break
        s += np.sin(2 * np.pi * fk * tt + _rng.uniform(0, 6.28)) * np.exp(-tt * (0.9 + 0.55 * k) * (f / 260) ** 0.3) / k ** 1.3
    hammer = _hp(_rng.standard_normal(len(tt)), 1500, sr) * np.exp(-tt * 90) * 0.06
    s = (s + hammer) * (1 - np.exp(-tt * 400))
    tail = int(min(len(tt), 0.08 * sr)); s[-tail:] *= np.linspace(1, 0, tail)
    return s * vel


def strings(f, d, sr, bright=1800, vib=4.5, att=0.6, rel=0.8, voices=5):
    tt = np.arange(int(d * sr)) / sr
    s = np.zeros_like(tt)
    for v in range(voices):
        det = 1 + (v - voices // 2) * 0.0035
        ph = 2 * np.pi * np.cumsum(f * det * (1 + 0.004 * np.sin(2 * np.pi * (vib + v * 0.3) * tt + v))) / sr
        s += 2 * ((ph / (2 * np.pi)) % 1) - 1
    s = _lp(s / voices, bright, sr)
    env = np.minimum(1, tt / att) * np.minimum(1, (d - tt) / rel)
    return s * np.clip(env, 0, 1)


def brass(f, d, sr, att=0.35):
    tt = np.arange(int(d * sr)) / sr
    ph = 2 * np.pi * f * tt
    s = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 12) if f * k < sr * 0.45)
    env = np.minimum(1, tt / att) * np.minimum(1, (d - tt) / 0.5)
    bright = _lp(s, 700 + 1400 * np.clip(tt.mean() / d, 0, 1), sr)
    return bright * np.clip(env, 0, 1) * 0.5


def taiko(sr, g=1.0, f0=62):
    d = 1.2; tt = np.arange(int(d * sr)) / sr
    f = f0 * (1 + 0.6 * np.exp(-tt * 18))
    body = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 4.5)
    slap = _lp(_rng.standard_normal(len(tt)), 900, sr) * np.exp(-tt * 35) * 0.6
    return (body + slap) * g


def heartbeat(sr, g=1.0):
    d = 0.9; tt = np.arange(int(d * sr)) / sr
    def thump(t0, a):
        x = np.clip(tt - t0, 0, None)
        return np.sin(2 * np.pi * 48 * x) * np.exp(-x * 22) * (tt >= t0) * a
    return (thump(0.0, 1.0) + thump(0.28, 0.7)) * g


def riser(d, sr, g=1.0):
    tt = np.arange(int(d * sr)) / sr; p = tt / d
    n = _rng.standard_normal(len(tt))
    s = sosfilt(butter(2, [300, 6000], "bandpass", fs=sr, output="sos"), n) * p ** 2
    tone = np.sin(2 * np.pi * np.cumsum(80 + 900 * p ** 2) / sr) * p ** 3 * 0.4
    return (s * 0.6 + tone) * g


def glass(f, d, sr):
    tt = np.arange(int(d * sr)) / sr
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 0.8) * (1 - np.exp(-tt * 30)) * 0.25


# ---------------- harmony ----------------
# A minor family: i - VI - III - VII (the classic dark-cinematic loop), then iv - i for the coda.
PROG = [["A2", "E3", "A3", "C4"], ["F2", "C3", "F3", "A3"], ["C3", "G3", "C4", "E4"], ["G2", "D3", "G3", "B3"]]
CODA = [["D3", "A3", "D4", "F4"], ["A2", "E3", "A3", "C4"], ["F2", "C3", "A3", "E4"], ["A2", "E3", "A3", "C4"]]


def _coda(buf, t0, t1, sr, gain=0.7):
    """Soft piano under the memorial: slow broken chords, iv - i - VI - i."""
    beat = 0.62; t = t0; k = 0
    while t < t1 - 0.4:
        ch = CODA[(k // 4) % len(CODA)]
        n = ch[[0, 2, 3, 2][k % 4]] if k % 4 else ch[0]
        _add(buf, piano_note(hz(n), 3.2, sr, 0.5 if k % 4 else 0.7), t, sr, gain)
        if k % 4 == 0: _add(buf, piano_note(hz(ch[1]) / 2, 3.5, sr, 0.35), t, sr, gain)
        t += beat; k += 1


def score(style, dur, sr=44100, impact=None, hold=0.6, coda=None, seed=7):
    """Return a mono float array (peak 1.0). impact: time of the main impact (music cuts to silence for the blackout);
    coda: when the real-photo memorial starts (soft piano from there to the end). Tension builds from 0 to the impact."""
    global _rng
    _rng = np.random.default_rng(seed)
    N = int(dur * sr); buf = np.zeros(N); t = np.arange(N) / sr
    imp = impact if impact is not None else dur * 0.55
    cod = coda if coda is not None else dur - 4.0
    cut0, cut1 = imp - 0.35, imp + 0.12 + hold + 0.6          # silence window around the blackout
    build = np.clip(t / max(imp, 0.1), 0, 1)                    # 0 -> 1 up to the impact

    if style == "piano":
        beat = 0.5; k = 0; tt0 = 0.0
        while tt0 < cod:
            if not (cut0 - 0.2 < tt0 < cut1):
                ch = PROG[(int(tt0 / (beat * 8))) % 4]
                n = ch[[1, 2, 3, 2, 1, 2, 3, 2][k % 8]]
                vel = 0.35 + 0.35 * min(1, tt0 / max(imp, 0.1)) if tt0 < imp else 0.32
                _add(buf, piano_note(hz(n), 2.4, sr, vel), tt0, sr)
                if k % 8 == 0: _add(buf, piano_note(hz(ch[0]), 3.5, sr, vel * 0.9), tt0, sr)
            tt0 += beat; k += 1
        pad = np.zeros(N)
        for i, ch in enumerate(PROG * 8):
            s0 = i * beat * 8
            if s0 > cod: break
            for n in ch[1:]: _add(pad, strings(hz(n), beat * 8 + 0.8, sr, 1200, att=1.2, rel=1.0, voices=3), s0, sr, 0.05)
        buf += pad * (0.4 + 0.6 * build)
    elif style == "horror":
        drone = (np.sin(2 * np.pi * hz("A1") * t) + 0.7 * np.sin(2 * np.pi * hz("A1") * 1.006 * t) + 0.5 * np.sin(2 * np.pi * hz("D#2") * t))
        saw2 = lambda f: 2 * ((t * f) % 1) - 1
        upper = _lp(saw2(hz("A2")) + saw2(hz("A2") * 1.004) + 0.6 * saw2(hz("D#3")), 600, sr) * 0.25   # audible on phone speakers
        buf += (drone * 0.12 + upper * 1.8) * (0.5 + 0.5 * build)
        for i, ch in enumerate([["A3", "A#3", "E4"], ["G#3", "A3", "D#4"]] * 10):   # dissonant string clusters
            s0 = i * 4.0
            if s0 > imp: break
            for n in ch: _add(buf, strings(hz(n), 4.6, sr, 900 + 1400 * min(1, s0 / max(imp, 0.1)), vib=5.5, att=1.5, rel=1.2), s0, sr, 0.22)
        hb = 0.0; period = 1.4
        while hb < cut0:                                         # heartbeat speeds up towards the impact
            _add(buf, heartbeat(sr, 0.45), hb, sr); p = hb / max(imp, 0.1); period = 1.4 - 0.75 * min(1, p); hb += period
        for k, f in enumerate((hz("E6"), hz("A#5"), hz("D#6"))):
            _add(buf, glass(f, 4.0, sr), 2.0 + k * 5.5, sr, 0.5)
        rd = min(3.0, max(0.5, cut0 - 0.5)); _add(buf, riser(rd, sr, 0.8), cut0 - rd, sr)
    elif style == "epic":
        sixteenth = 60 / 120 / 4
        k = 0; tt0 = 0.0
        while tt0 < cut0:                                        # string ostinato, gets denser and brighter
            ch = PROG[int(tt0 / 2.0) % 4]
            n = ch[[0, 2, 1, 2][k % 4]]
            if tt0 > imp * 0.25 or k % 2 == 0:
                _add(buf, strings(hz(n) * 2, sixteenth * 1.6, sr, 1500 + 2500 * min(1, tt0 / max(imp, 0.1)), att=0.01, rel=0.05, voices=3), tt0, sr, 0.42)
            tt0 += sixteenth; k += 1
        for i, ch in enumerate(PROG * 10):                       # low brass pads
            s0 = i * 2.0
            if s0 > cut0: break
            for n in ch[1:3]: _add(buf, brass(hz(n), 2.2, sr), s0, sr, 0.16 * (0.4 + 0.6 * min(1, s0 / max(imp, 0.1))))
        tt0 = 0.0; k = 0
        while tt0 < cut0:                                        # taiko pattern from a third of the way in
            if tt0 > imp * 0.33 and k % 4 in (0, 3):
                _add(buf, taiko(sr, 0.45 if k % 4 == 0 else 0.28, f0=85), tt0, sr)
            tt0 += 0.25; k += 1
        rd = min(2.5, max(0.5, cut0 - 0.5)); _add(buf, riser(rd, sr, 0.9), cut0 - rd, sr)
    else:
        raise ValueError("style must be piano, horror or epic")

    # after the impact: a quiet low bed until the coda
    after = np.zeros(N)
    if cut1 < cod:
        for i in range(int((cod - cut1) / 4) + 1):
            for n in ("A2", "E3"): _add(after, strings(hz(n), 4.8, sr, 700, att=1.5, rel=1.5, voices=3), cut1 + i * 4.0, sr, 0.07)
    buf += after
    # coda: everything else fades out, soft piano under the memorial
    fade = np.clip((cod + 0.6 - t) / 0.6, 0, 1); buf *= np.where(t > cod, fade, 1)
    buf = _reverb(buf, sr, 2.4 if style != "epic" else 2.0, 0.3 if style != "epic" else 0.22)
    # silence window (after the reverb, so no echo leaks into it) for the blackout (fast fade in and out so there are no clicks)
    gate = np.ones(N)
    a, b = int(cut0 * sr), int(cut1 * sr)
    if 0 < a < N:
        f = int(0.04 * sr); gate[max(0, a - f):a] = np.linspace(1, 0, min(f, a))
        gate[a:min(N, b)] = 0
        if b < N: r = int(0.8 * sr); gate[b:min(N, b + r)] = np.linspace(0, 1, min(r, N - b))
    buf *= gate
    co = np.zeros(N); _coda(co, cod, dur, sr, 0.8); buf += _reverb(co, sr, 2.4, 0.3)
    buf = _hp(buf, 30, sr)
    end = np.clip((dur - t) / 0.8, 0, 1); buf *= end
    return buf / (np.max(np.abs(buf)) + 1e-9)


if __name__ == "__main__":
    import sys, subprocess, time
    sr = 44100
    for st in ("piano", "horror", "epic"):
        t0 = time.time()
        m = score(st, 36.0, sr, impact=20.0, hold=0.6, coda=31.0)
        print(st, f"{time.time() - t0:.1f}s", "peak", round(float(np.max(np.abs(m))), 3), "rms", round(float(np.sqrt(np.mean(m ** 2))), 3))
        (np.stack([m, m], 1) * 0.8).astype(np.float32).tofile(f"/tmp/music_{st}.f32")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", f"/tmp/music_{st}.f32",
                        "-b:a", "192k", f"/tmp/music_{st}.mp3"], check=True)
