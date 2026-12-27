"""vidkit.py: the standard pipeline for every Animated Tragedy video (built 16 Dec 2026 to cut each run's work).

A run writes ONLY the parts that are unique to its story:
    shots.py   the scene functions s_xxx(t, D) -> RGBA frame (sets, subject, people, effects), as before
    story.py   a short settings file (timing, captions, look, music, sound events, cover): see story_template.py
and then runs ONE command. vidkit does everything else the same way every time: frame assembly (look, camera with
handheld drift and impact shake, whips, captions with highlighted words, title banner, first-second hook text,
flash-to-black for an explosion), rendering on both CPU cores, the photo memorial, the profile-grid cover held for
0.6 s with a keyframe at its start, the soundtrack (music.py score + sfx.py stereo bus + sfx.master levels), the
mux with loudnorm to -14 LUFS, the cover check frame and qa.py.

    python3 vidkit.py pauses vo.mp3       # silences in the voiceover -> pick BOUNDS and CAPS from this
    python3 vidkit.py preview [0.8]       # contact sheet of every shot at 80% of its length (qsheet.png)
    python3 vidkit.py frame 12.4 [out.png]
    python3 vidkit.py time                # seconds per frame for each shot (keep 0.1-0.2)
    python3 vidkit.py build               # render + sound + mux + cover + qa -> final.mp4 and build.json
    python3 vidkit.py sound               # only the soundtrack (mix.wav)
Use STORY=<module> to point at a settings file other than story.py. Run with PYTHONHASHSEED=0.
"""
import os, sys, re, json, math, subprocess, importlib, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import atmos as AT
import severity as SV
import studio as ST
from severity import F, ease, lerp, W, H, INK, YEL, BLACK

FPS = 30
COVER_FRAMES = 18
CORES = max(1, min(4, os.cpu_count() or 2))
Sm = None                      # the story module
SHOTS, NAMES, BOUNDS, S, DD, CAM_IMP = [], [], [], {}, {}, []


# ---------------------------------------------------------------- loading the story
def load(name=None):
    global Sm, SHOTS, NAMES, BOUNDS, S, DD, CAM_IMP
    sys.path.insert(0, os.getcwd())
    Sm = importlib.import_module(name or os.environ.get("STORY", "story"))
    SHOTS = list(Sm.SHOTS)
    photo = getattr(Sm, "PHOTO", None)
    if photo and not os.environ.get("NOPHOTO"):
        SHOTS.append(_photo_shot(photo))
    elif getattr(Sm, "END_SHOT", None):
        SHOTS.append(Sm.END_SHOT)
    NAMES = [("s_photo" if (photo and i == len(SHOTS) - 1 and not os.environ.get("NOPHOTO")) else fn.__name__) for i, fn in enumerate(SHOTS)]
    BOUNDS = list(Sm.BOUNDS)
    if len(BOUNDS) != len(SHOTS) + 1:
        sys.exit(f"BOUNDS has {len(BOUNDS)} entries but there are {len(SHOTS)} shots (need shots + 1, the photo/end shot included)")
    S = {n: BOUNDS[i] for i, n in enumerate(NAMES)}
    DD = {n: BOUNDS[i + 1] - BOUNDS[i] for i, n in enumerate(NAMES)}
    ci = getattr(Sm, "CAM_IMPACTS", [])
    CAM_IMP = list(ci(S) if callable(ci) else ci)
    return Sm


def _photo_shot(p):
    def s_photo(t, D):
        return SV.photo_memorial(t + 0.3, D + 0.3, p["path"], p["caption"], p["credit"],
                                 lines=tuple(p.get("lines", ("In memory of", "the people", "who lost their lives"))),
                                 date_line=p.get("date_line"), tag=p.get("tag", "REAL PHOTO"))
    return s_photo


def opt(name, default):
    return getattr(Sm, name, default)


# ---------------------------------------------------------------- frame assembly
def big_text(img, lines, y, size=112, p=1.0):
    d = ImageDraw.Draw(img); s = int(size * p); f = F(BLACK, s)
    for i, ln in enumerate(lines):
        yy = y + i * s * 1.02
        d.text((545, yy + 9), ln, font=f, fill=(0, 0, 0), anchor="mm", stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((540, yy), ln, font=f, fill=["white", YEL][i % 2], anchor="mm", stroke_width=13, stroke_fill=INK)
    SV.keep_box([60, y - s, 1020, y + s * len(lines)], 10)


def caption(img, text, age, y=1340):
    hil = opt("HILITE", set())
    p = ease(age / 0.12); s = 0.8 + 0.2 * p
    font = F(BLACK, int(80 * s))
    d = ImageDraw.Draw(img)
    words = text.split(); sp = d.textlength(" ", font=font)
    lines, cur, cw = [], [], 0
    for w_ in words:
        wl = d.textlength(w_, font=font)
        if cur and cw + sp + wl > 860 * int(80 * s) / 80: lines.append(cur); cur, cw = [], 0
        cw = cw + (sp if cur else 0) + wl; cur.append(w_)
    lines.append(cur)
    lh = int(98 * s); y = y - (len(lines) - 1) * lh / 2
    sh = Image.new("RGBA", (W, 420), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    oy = y - 210; yy = 210
    for ln in lines:
        tw = sum(d.textlength(w_, font=font) for w_ in ln) + sp * (len(ln) - 1)
        sd.text((540 - tw / 2 + 4, yy + 8), " ".join(ln), font=font, fill=(0, 0, 0, 150), anchor="lm", stroke_width=int(12 * s), stroke_fill=(0, 0, 0, 150))
        yy += lh
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), (0, int(oy)))
    d = ImageDraw.Draw(img)
    for ln in lines:
        tw = sum(d.textlength(w_, font=font) for w_ in ln) + sp * (len(ln) - 1)
        x = 540 - tw / 2
        for w_ in ln:
            key = re.sub(r"[^\w,'\-]", "", w_).lower().strip(",")
            d.text((x, y), w_, font=font, fill=(255, 214, 60) if key in hil else (255, 255, 255), anchor="lm",
                   stroke_width=int(10 * s), stroke_fill=(10, 8, 8))
            x += d.textlength(w_, font=font) + sp
        y += lh


def banner(img, txt=None):
    d = ImageDraw.Draw(img)
    f2 = F(BLACK, 40); txt = txt or opt("BANNER", "")
    if not txt: return
    tw = d.textlength(txt, font=f2)
    d.rounded_rectangle([540 - tw / 2 - 20, 196, 540 + tw / 2 + 28, 266], radius=16, fill=(0, 0, 0))
    d.rounded_rectangle([540 - tw / 2 - 24, 190, 540 + tw / 2 + 24, 258], radius=16, fill=(200, 60, 20), outline=(10, 8, 8), width=5)
    d.text((540, 224), txt, font=f2, fill="white", anchor="mm")


def shot_index(ta):
    return min(max(i for i in range(len(SHOTS)) if BOUNDS[i] <= ta + 1e-9), len(SHOTS) - 1)


def _skip_look(k):
    return k in opt("LOOK_SKIP", set()) or NAMES[k] in ("s_map", "s_photo") or NAMES[k] in opt("LOOK_SKIP", set())


def _atmos_spec(k):
    """ATMOS in story.py: one spec for every story shot, or a dict by shot index or name (see atmos.py)."""
    a = opt("ATMOS", None)
    if not a or NAMES[k] in ("s_map", "s_photo"): return None
    if isinstance(a, dict): return a.get(k, a.get(NAMES[k], a.get("default")))
    return a


def raw_frame(k, rel, ta):
    D = BOUNDS[k + 1] - BOUNDS[k]
    img = SHOTS[k](rel, D)
    if NAMES[k] == "s_photo": return img.convert("RGBA")
    at = _atmos_spec(k)
    if at: img = AT.apply(img, at, ta, seed=k + 1)                            # weather/particles, before look and camera
    look = opt("LOOK", "clean")
    if look == "ink" and not _skip_look(k): img = ST.style(img, "ink", ta)        # ink BEFORE the camera (glow mask)
    punch = 0.12 * (1 - ease(rel / 0.35)) if k > 0 else 0
    img = ST.camera(img.convert("RGB"), ta, zoom=1.03 + 0.06 * (rel / D) + punch, impacts=CAM_IMP)
    if look == "noir" and not _skip_look(k): img = ST.style(img, "noir", ta)      # noir AFTER the camera
    return img.convert("RGBA")


def caption_now(ta, k):
    """The caption text on screen at ta (None if none)."""
    last = k == len(SHOTS) - 1 and not opt("CAP_LAST", False)
    caps = opt("CAPS", [])
    if SV.in_blackout(ta, opt("IMPACTS", [])): return None
    ci = max([i for i in range(len(caps)) if caps[i][0] <= ta + 1e-9], default=None)
    if ci is not None and not last and ta < opt("CAP_END", BOUNDS[-2]) and ta - caps[ci][0] < 4.0 and caps[ci][0] >= BOUNDS[k] - 0.3:
        return caps[ci][1]
    return None


def frame_at(fi):
    ta = fi / FPS
    k = shot_index(ta)
    rel = ta - BOUNDS[k]
    SV.CAPTION_NOW = None if opt("KEEP_ECHO_LABELS", False) else caption_now(ta, k)   # labels that only repeat it hide
    img = raw_frame(k, rel, ta)
    for kk, dirn in opt("WHIPS", {}).items():
        c = BOUNDS[kk]
        if c - 0.125 <= ta < c + 0.125:
            p = (ta - (c - 0.125)) / 0.25
            a = raw_frame(kk - 1, min(ta - BOUNDS[kk - 1], BOUNDS[kk] - BOUNDS[kk - 1] - 0.01), ta)
            b = raw_frame(kk, max(0.0, ta - c), ta)
            img = ST.whip(a, b, p, dirn)
    imp = opt("IMPACTS", [])
    img = SV.impact_overlay(img, ta, imp)
    last = k == len(SHOTS) - 1 and not opt("CAP_LAST", False)   # CAP_LAST = True: captions on a drawn last shot too (Part 1 endings)
    caps = opt("CAPS", [])
    cap_end = opt("CAP_END", BOUNDS[-2])
    if not SV.in_blackout(ta, imp):
        ci = max([i for i in range(len(caps)) if caps[i][0] <= ta + 1e-9], default=None)
        hook_on = opt("HOOK", None) and not opt("HOOK_CAPTION", False) and ta < 1.6   # the hook text IS line one: no caption under it
        rh = opt("REHOOK", None)                                                       # the re-hook stamp replaces the caption while it shows
        if rh and 0 <= ta - rh[0] < 1.6: hook_on = True
        if ci is not None and not last and not hook_on and ta < cap_end and ta - caps[ci][0] < 4.0 and caps[ci][0] >= BOUNDS[k] - 0.3:
            caption(img, caps[ci][1], ta - caps[ci][0], y=opt("CAPTION_Y", {}).get(k, 1180 if NAMES[k] == "s_map" else 1340))
        nb = opt("NO_BANNER", None)
        if nb is None: nb = {0, len(SHOTS) - 1} | {i for i, n in enumerate(NAMES) if n == "s_map"}
        pl = opt("PLACE", None)                             # no map in this video: the banner shows the place first
        if k not in nb: banner(img, pl if pl and "s_map" not in NAMES and k == 1 and ta - BOUNDS[1] < 2.6 else None)
    hook = opt("HOOK", None)
    if hook and opt("HOOK_STYLE", "stamp") == "pop":
        if ta < 1.5: big_text(img, hook, opt("HOOK_Y", 470), 112, p=1.0 + 0.1 * (1 - ease(ta / 0.2)))
    elif hook and ta < 1.85: hook_stamp(img, hook, opt("HOOK_Y", 470), ta)
    rh = opt("REHOOK", None)              # 27 Dec 2026: mid-video re-hook, e.g. REHOOK = (14.2, ["AND THAT WASN'T", "THE WORST PART"])
    if rh and 0 <= ta - rh[0] < 1.85: hook_stamp(img, list(rh[1]), opt("REHOOK_Y", 420), ta - rh[0], size=opt("REHOOK_SIZE", 92))
    return img


_STAMP = {}
def _stamp_line(ln, i, size=112):
    """One hook line drawn once on its own transparent layer (ink stroke, drop shadow, white/yellow)."""
    key = (ln, i, size)
    if key not in _STAMP:
        f = F(BLACK, size); d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        tw = int(d0.textlength(ln, font=f)) + 80; th = int(size * 1.5)
        L = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.text((tw / 2 + 6, th / 2 + 9), ln, font=f, fill=(0, 0, 0), anchor="mm", stroke_width=16, stroke_fill=(0, 0, 0))
        d.text((tw / 2, th / 2), ln, font=f, fill=["white", YEL][i % 2], anchor="mm", stroke_width=13, stroke_fill=INK)
        _STAMP[key] = L
    return _STAMP[key]


def hook_stamp(img, lines, y, ta, size=112):
    """Signature hook text (22 Dec 2026): each line is STAMPED onto the frame like an ink stamp,
    staggered 0.16 s apart: it drops from 1.7x scale with a small tilt, overshoots, settles with a
    quick jolt; a hand-drawn red brush stroke wipes in under the last line; at 1.5-1.85 s the block
    lifts and shrinks away (no hard cut). Same 0-1.5 s reading window as before. ~4 ms per frame."""
    out = 1.0 - ease(max(0.0, ta - 1.5) / 0.35)
    if out <= 0.01: return
    lift = (1 - out) * 120
    tl = ta + 0.14          # 24 Dec 2026: the first line has already landed on frame 0 (it used to start huge, tilted,
                            # see-through and cut off, which is what TikTok shows as the video starts)
    n = len(lines); boxes = []
    for i, ln in enumerate(lines):
        t0 = 0.16 * i; age = tl - t0
        if age < 0: continue
        p = min(1.0, age / 0.14)                                    # fall-in phase
        sc = (1.7 - 0.7 * (p * p)) if p < 1 else 1.0 + 0.06 * math.exp(-(age - 0.14) * 14) * math.cos((age - 0.14) * 40)
        sc *= 0.85 + 0.15 * out
        rot = (1 - p) * (7 if i % 2 else -6) + (0 if p < 1 else (1.2 if i % 2 else -1.0) * math.exp(-(age - 0.14) * 10))
        L = _stamp_line(ln, i, size)
        Lw = L.resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))), Image.BILINEAR).rotate(rot, Image.BILINEAR, expand=True)
        if out < 1 or p < 1:
            a = Lw.split()[3].point(lambda v, m=min(1.0, out * (0.4 + 0.6 * p)): int(v * m)); Lw.putalpha(a)
        cy = y + i * size * 1.02 - lift
        img.alpha_composite(Lw, (int(540 - Lw.width / 2), int(cy - Lw.height / 2)))
        boxes.append([540 - Lw.width / 2, cy - Lw.height / 2, 540 + Lw.width / 2, cy + Lw.height / 2])
    # red brush stroke under the last line, wiping in after it lands
    wa = tl - (0.16 * (n - 1) + 0.16)
    if wa > 0 and boxes:
        w = ease(min(1.0, wa / 0.22)); f = F(BLACK, size)
        tw = ImageDraw.Draw(img).textlength(lines[-1], font=f) * 0.9
        yb = y + (n - 1) * size * 1.02 + size * 0.74 - lift
        x0 = 540 - tw / 2; x1 = x0 + tw * w
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        al = int(235 * out); pts = []
        for j in range(24):
            u = j / 23; xx = x0 + (x1 - x0) * u
            pts.append((xx, yb + 4 * math.sin(u * 5.1 + 0.7) - 3 * u))
        for j in range(len(pts) - 1):
            th = int(20 * (1 - 0.55 * abs(2 * j / 22 - 1) ** 3))
            d.line([pts[j], pts[j + 1]], fill=(200, 30, 20, al), width=th)
        img.alpha_composite(layer)
        boxes.append([x0 - 10, yb - 14, x0 + tw + 10, yb + 14])
    if boxes:
        SV.keep_box([min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)], 10)


def cover_image():
    c = Sm.COVER
    k = c.get("shot", 0); k = NAMES.index(k) if isinstance(k, str) else k
    D = BOUNDS[k + 1] - BOUNDS[k]
    bg = SHOTS[k](c.get("at", 0.6) * D, D)                 # a clean frame: no captions, banner or labels on top
    if opt("LOOK", "clean") != "clean" and not _skip_look(k): bg = ST.style(bg, opt("LOOK", "clean"), 0.0)
    return SV.cover(bg.convert("RGBA"), c["title"], c.get("kicker"), c.get("stat")).convert("RGB")


# ---------------------------------------------------------------- rendering on all cores
def _render_chunk(args):
    story, f0, f1, out = args
    os.environ["PYTHONHASHSEED"] = "0"
    load(story)
    n_story = int(round(BOUNDS[-1] * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-vf", "noise=alls=4:allf=t,format=yuv420p", "-c:v", "libx264", "-crf", "19", "-maxrate", "12M", "-bufsize", "24M", "-preset", "veryfast", "-pix_fmt", "yuv420p", out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cov = None
    for fi in range(f0, f1):
        if fi >= n_story:
            cov = cov or cover_image()
            pr.stdin.write(cov.tobytes())
        else:
            pr.stdin.write(frame_at(fi).convert("RGB").tobytes())
    pr.stdin.close()
    if pr.wait() != 0: raise RuntimeError("ffmpeg failed on " + out)
    return ST.motion_report(clear=True)


def render_video(story):
    from multiprocessing import Pool
    n_story = int(round(BOUNDS[-1] * FPS))
    # split the story into ~2 chunks per core (shots differ in cost), and the cover as its own chunk (keyframe at its start)
    parts, nch = [], CORES * 2
    edges = [round(n_story * i / nch) for i in range(nch + 1)]
    for i in range(nch): parts.append((story, edges[i], edges[i + 1], f"part{i:02d}.mp4"))
    parts.append((story, n_story, n_story + COVER_FRAMES, "part_cover.mp4"))
    t0 = time.time()
    with Pool(CORES) as pool: warns = pool.map(_render_chunk, parts)
    with open("parts.txt", "w") as f:
        for p in parts: f.write(f"file '{p[3]}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "parts.txt", "-c", "copy", "body.mp4"], check=True)
    w = sorted({x for ws in warns for x in ws})
    print(f"rendered {n_story + COVER_FRAMES} frames in {time.time() - t0:.0f} s on {CORES} cores", flush=True)
    return w


# ---------------------------------------------------------------- sound
def sound():
    import music as MU, sfx as A
    SR = A.SR
    dur = BOUNDS[-1]
    imp = opt("IMPACTS", [])
    peak = imp[0][0] if imp else opt("MUSIC_PEAK", next((t for t, p in CAM_IMP if p >= 1.0), dur * 0.5))
    hold = imp[0][1] if imp else 0.15
    music = MU.score(opt("MUSIC", "brutal"), dur, SR, impact=peak, coda=S.get("s_photo", dur - 3.0),
                     seed=opt("MUSIC_SEED", opt("BANNER", "video")))          # each video gets its own key and melody
    A.seed(abs(hash(opt("BANNER", "video"))) % 100000)
    bus = A.Bus(dur)
    if opt("AUTO_WHOOSH", True):                             # a whoosh on every cut, varied, sweeping the other way each time
        kinds = ["deep", "swish", "reverse", "swish"]
        for i, c in enumerate(BOUNDS[1:-1]):
            if i + 1 in opt("NO_WHOOSH", set()): continue
            bus.add(A.whoosh(kinds[i % 4]), c - 0.22, gain=0.4, pan=A.sweep(-0.6, 0.6) if i % 2 else A.sweep(0.6, -0.6))
    rh = opt("REHOOK", None)
    if rh and opt("REHOOK_SOUND", True):                     # the stamp lands with a hit and a low thud, panned centre
        bus.add(A.hit(), rh[0], gain=0.55)
    if hasattr(Sm, "sound"): Sm.sound(bus, S, DD, A)
    sfx = bus.mix()
    vo = opt("VO", "vo.mp3")
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", vo, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    N = int(SR * dur)
    voice = np.zeros(N); voice[: min(N, len(v))] = v[:N]
    mix = A.master(voice, music, sfx, impacts=imp)
    mix = np.concatenate([mix, np.zeros((int(SR * COVER_FRAMES / FPS) + SR // 10, 2), np.float32)])   # silence under the cover
    mix.astype(np.float32).tofile("mix.f32")
    print(f"sound: {dur:.2f} s + cover silence, music {opt('MUSIC', 'brutal')}", flush=True)


# ---------------------------------------------------------------- assembly and checks
def build(story):
    warns = render_video(story)
    sound()
    out = opt("OUT", "final.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "body.mp4", "-f", "f32le", "-ar", "44100", "-ac", "2", "-i", "mix.f32",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    cover_start = int(round(BOUNDS[-1] * FPS)) / FPS
    offset_ms = int(round(cover_start * 1000)) + 300
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{offset_ms / 1000:.3f}", "-i", out, "-frames:v", "1", "cover_check.png"], check=True)
    imp = ",".join(f"{t0}:{h}" for t0, h in opt("IMPACTS", []))
    qa_cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "qa.py"), out, "--out", "qa", "--motion-warnings", str(warns)]
    if imp: qa_cmd[3:3] = ["--impacts", imp]
    qa = subprocess.run(qa_cmd, capture_output=True, text=True)
    info = dict(video=out, duration=round(cover_start + COVER_FRAMES / FPS, 2), cover_start=round(cover_start, 3),
                thumbnail_offset_ms=offset_ms, impacts=opt("IMPACTS", []), motion_warnings=warns, qa_exit=qa.returncode)
    json.dump(info, open("build.json", "w"), indent=1)
    print(qa.stdout[-3000:])
    print(json.dumps(info))
    print("LOOK AT: cover_check.png (must be the cover), qa/overview_*.png, qa/moments.png, qa/motion_*.png")


def pauses(vo):
    r = subprocess.run(["ffmpeg", "-i", vo, "-af", "silencedetect=noise=-35dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    dur = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", r).group(3)) + 60 * int(re.search(r"Duration: (\d+):(\d+)", r).group(2))
    print(f"voice length {dur:.2f} s; pauses (start-end, middle = a good cut point; speech starts again at the end):")
    for a, b in zip(st, en): print(f"  {a:6.2f} - {b:6.2f}   middle {(a + b) / 2:6.2f}   next phrase at {b:6.2f}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "pauses": pauses(sys.argv[2] if len(sys.argv) > 2 else "vo.mp3"); sys.exit()
    story = os.environ.get("STORY", "story")
    load(story)
    if cmd == "preview":
        fr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.8
        cols = 5; rows = (len(SHOTS) + cols - 1) // cols
        sheet = Image.new("RGB", (270 * cols, 480 * rows))
        for k in range(len(SHOTS)):
            t = lerp(BOUNDS[k], BOUNDS[k + 1], fr)
            sheet.paste(frame_at(int(t * FPS)).convert("RGB").resize((270, 480)), ((k % cols) * 270, (k // cols) * 480))
        sheet.save("qsheet.png"); print("qsheet.png", ST.motion_report())
    elif cmd == "frame":
        frame_at(int(float(sys.argv[2]) * FPS)).convert("RGB").save(sys.argv[3] if len(sys.argv) > 3 else "qframe.png")
    elif cmd == "time":
        for k in range(len(SHOTS)):
            t0 = time.time(); f0 = int(BOUNDS[k] * FPS) + 8
            for fi in range(f0, f0 + 4): frame_at(fi)
            print(NAMES[k], round((time.time() - t0) / 4, 3), flush=True)
    elif cmd == "sound":
        sound()
    elif cmd == "build":
        build(story)
    else:
        sys.exit("commands: pauses vo.mp3 | preview [frac] | frame t [out] | time | sound | build")
