"""Free voiceover for Animated Facts (used by the daily automated runs).

Voice: chosen per run from claude/growth-playbook.md ("Voice" section). Default am_michael (Kokoro grade C+, the best-graded
male voice). History: bm_lewis (grade D+) from 1 Dec to 9 Dec 2026; replaced on 9 Dec 2026 because it is one of the
lowest-graded Kokoro voices (grades: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md).
Usage:  python3 tts_kokoro.py script.txt vo.mp3 [voice] [speed]
        e.g. python3 tts_kokoro.py script.txt vo.mp3 af_heart 1.0
The language is taken from the voice name (b* = British English, a* = American English).
Needs:  pip install --break-system-packages kokoro-onnx soundfile ; ffmpeg
Model files are downloaded automatically into ./kmodel on first run (~350 MB, from GitHub).
Write numbers as words in the script; '...' gives a dramatic pause that silencedetect picks up.
"""
import os, subprocess, sys, urllib.request

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = ["kokoro-v1.0.onnx", "voices-v1.0.bin"]
VOICE, SPEED = "am_michael", 1.0


def ensure_models(d="kmodel"):
    os.makedirs(d, exist_ok=True)
    for f in FILES:
        p = os.path.join(d, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            print("downloading", f)
            urllib.request.urlretrieve(BASE + f, p)
    return [os.path.join(d, f) for f in FILES]


def main(src, out, voice=VOICE, speed=SPEED):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    lang = "en-gb" if voice.startswith("b") else "en-us"
    model, voices = ensure_models()
    text = open(src, encoding="utf-8").read().strip()
    audio, sr = Kokoro(model, voices).create(text, voice=voice, speed=float(speed), lang=lang)
    wav = os.path.splitext(out)[0] + ".wav"
    sf.write(wav, audio, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", out], check=True)
    print(f"{out}: {len(audio)/sr:.1f}s with {voice} at speed {speed}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(sys.argv[3:5]))
