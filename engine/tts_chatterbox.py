"""Chatterbox voiceover (Resemble AI, MIT licence) for Animated Facts; same command line as tts_kokoro.py.

Usage:  python3 tts_chatterbox.py script.txt vo.mp3 <voice> [exaggeration]
        <voice> = default | ref_am_michael | ref_af_heart      exaggeration default 0.6
Needs:  pip install --break-system-packages chatterbox-tts kokoro-onnx soundfile ; ffmpeg ; tts_kokoro.py in the same folder
Network: model files (~3 GB, first run) come from huggingface.co and us.aws.cdn.hf.co; both must be allowed domains.
The reference clips are synthetic (read by Kokoro). Never clone a real person.
Chatterbox reads '...' as a comma and stops at ~40 s per call, so the script is split at line ends, at '...' and every ~45 words,
each part is rendered alone, and real silence is inserted (PAUSE after '...', GAP between lines).
If Chatterbox can't be installed, loaded or run, it prints a WARNING and makes the voiceover with Kokoro instead:
log the Kokoro voice name in that case.
"""
import os, re, subprocess, sys, time
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")   # plain downloads; the xet servers are not on the allowlist
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PAUSE, GAP, SEED, MAXW = 0.65, 0.40, 7, 45
KOKORO = {"default": "am_michael", "ref_am_michael": "am_michael", "ref_af_heart": "af_heart"}
REF_TEXT = ("The river runs south through the valley, past the old mill and the stone bridge. Every morning, the workers "
            "crossed it on their way to the factory. Nobody thought much about the weather that day. The sky was grey, "
            "and the wind was calm.")


def parts(text):
    """[(text, silence after it)]"""
    out = []
    for line in filter(None, (l.strip() for l in text.replace("…", "...").splitlines())):
        bits = re.split(r"(\.{3,})", line)
        for i in range(0, len(bits), 2):
            s = bits[i].strip()
            if not re.search(r"\w", s):
                continue
            dots = i + 1 < len(bits)
            s = s if s[-1] in ".?!" else s + "."
            chunk = ""                       # long lines are also split at sentence ends (MAXW words)
            for sent in re.split(r"(?<=[.?!])\s+", s):
                if chunk and len((chunk + " " + sent).split()) > MAXW:
                    out.append((chunk, GAP)); chunk = ""
                chunk = (chunk + " " + sent).strip()
            out.append((chunk, PAUSE if dots else GAP))
    return out


def reference(voice):
    wav = voice + ".wav"
    if not os.path.exists(wav):
        import tts_kokoro
        with open(voice + ".txt", "w") as f:
            f.write(REF_TEXT)
        tts_kokoro.main(voice + ".txt", voice + ".mp3", KOKORO[voice])   # also writes the .wav
    return wav


def trim(a, sr, db=-42):
    import numpy as np
    n = int(sr * 0.01)
    rms = np.sqrt(np.array([np.mean(a[i:i + n] ** 2) for i in range(0, len(a) - n, n)]) + 1e-12)
    on = np.where(20 * np.log10(rms) > db)[0]
    if not len(on):
        raise RuntimeError("silent render")
    a = a[max(0, on[0] * n - int(.03 * sr)): on[-1] * n + int(.08 * sr)].copy()
    f = int(.01 * sr)
    a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a


def chatterbox(src, out, voice, ex):
    import numpy as np, soundfile as sf, torch
    from chatterbox.tts import ChatterboxTTS
    t0 = time.time()
    m = ChatterboxTTS.from_pretrained("cpu")
    if voice != "default":
        m.prepare_conditionals(reference(voice), exaggeration=ex)
    audio = []
    for k, (text, gap) in enumerate(parts(open(src, encoding="utf-8").read())):
        words = len(re.findall(r"[\w'-]+", text))
        for attempt in range(3):            # re-roll a part that is cut short or rambles on
            torch.manual_seed(SEED + k + 100 * attempt)
            a = trim(m.generate(text, exaggeration=ex).squeeze(0).numpy(), m.sr)
            rate = words / (len(a) / m.sr)
            print(f"part {k}: {words} words, {len(a)/m.sr:.1f}s, {rate:.1f} words/s, at {time.time()-t0:.0f}s", flush=True)
            if 1.2 <= rate <= 5.0 or (words < 5 and 0.2 < len(a) / m.sr < 4):
                break
        else:
            raise RuntimeError(f"part {k} never came out at a normal pace")
        audio += [a, np.zeros(int(gap * m.sr), dtype=a.dtype)]
    audio = np.concatenate(audio)
    wav = os.path.splitext(out)[0] + ".wav"
    sf.write(wav, audio, m.sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", out], check=True)
    print(f"{out}: {len(audio)/m.sr:.1f}s with Chatterbox {voice}, exaggeration {ex}, made in {time.time()-t0:.0f}s")


def main(src, out, voice="ref_am_michael", ex=0.6):
    if voice not in KOKORO:
        sys.exit(f"unknown voice {voice!r}; use one of {', '.join(KOKORO)}")
    ex = float(ex)
    try:
        chatterbox(src, out, voice, ex)
    except Exception as e:
        print(f"WARNING: Chatterbox failed ({type(e).__name__}: {str(e)[:200]}). FALLING BACK to Kokoro {KOKORO[voice]}; log that voice.")
        import tts_kokoro
        tts_kokoro.main(src, out, KOKORO[voice])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *sys.argv[3:5])
