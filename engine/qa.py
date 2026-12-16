"""qa.py: final check of a FINISHED video before it is posted (Animated Facts, added 4 Dec 2026).

    python3 qa.py final.mp4 --impacts 31.2:0.7,48.0:0.5 --out /tmp/qa
    (--impacts = the IMPACTS list from the shot file, "t0:hold" pairs; used to allow the planned blackouts)

What it does (cheap: decodes the video once at low resolution, ~5-15 s for a 60-80 s video):
  AUTOMATIC CHECKS (report.txt + report.json; every problem has a timestamp):
    - format: 1080x1920, 30 fps, H.264, yuv420p, audio present, audio/video lengths match
    - black frames outside the planned impact blackouts
    - frozen video (no change for over 1.2 s) outside the cover hold at the end
    - single-frame glitches (one frame very different from the frames on both sides: flicker, a missing layer, a stray draw)
    - black edges (left/right/top/bottom strip near-black while the frame is not): a parallax layer not wide enough
    - near-white flashes outside the planned impacts
    - sound: integrated loudness (target -14 LUFS, allowed -16..-12), silences over 1.5 s outside the impacts and the cover hold,
      clipping (true peak above -0.5 dBTP)
  SHEETS FOR A VISUAL CHECK (look at every one of them):
    - overview_N.png: a thumbnail every 0.5 s with timestamps, to scan the whole video for anything out of place
    - moments.png: the frame before / at / after every detected cut and every flagged problem, larger
    - motion_N.png (added 10 Dec 2026): for every shot, 8 CONSECUTIVE frames from its middle, side by side, with thin
      fixed guide lines. Use them to judge movement the stills can't show: feet sliding on the ground (a planted foot
      must stay on the same guide line while the body moves), legs walking while the person stays put (or not
      walking while they move), people or objects moving at the wrong speed, poses or props popping between frames,
      things passing through each other, frozen people.
    Also pass --motion-warnings "<text of ST.motion_report()>" (the engine's own warnings): any warning is a problem.
Exit code 0 = no automatic problems, 1 = problems found (fix them, re-render, run again).
"""
import json, os, subprocess, sys, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TW, TH = 135, 240   # analysis size


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    return json.loads(r.stdout)


def frames(path, fps):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={TW}:{TH}:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = TW * TH * 3; out = []
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        out.append(np.frombuffer(b, np.uint8).reshape(TH, TW, 3))
    p.wait()
    return np.stack(out) if out else np.zeros((0, TH, TW, 3), np.uint8)


def in_windows(t, wins):
    return any(a <= t <= b for a, b in wins)


def ranges(ts, gap):
    """Group sorted times into (start, end) ranges."""
    out = []
    for t in ts:
        if out and t - out[-1][1] <= gap: out[-1][1] = t
        else: out.append([t, t])
    return out


def font(sz):
    for f in ("/usr/share/fonts/opentype/inter/Inter-Medium.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--impacts", default=""); ap.add_argument("--out", default="/tmp/qa")
    ap.add_argument("--cover", type=float, default=0.6, help="cover hold at the end, seconds")
    ap.add_argument("--motion-warnings", default="", help="ST.motion_report() output from the render; any line is a problem")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    probs, info = [], {}

    # ---- format ----
    pr = probe(a.video)
    v = next((s for s in pr["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    if not v: print("NO VIDEO STREAM"); sys.exit(1)
    num, den = map(int, v["r_frame_rate"].split("/")); fps = num / den
    vdur = float(v.get("duration") or pr["format"]["duration"])
    info.update(size=f'{v["width"]}x{v["height"]}', fps=round(fps, 2), codec=v["codec_name"], pix=v.get("pix_fmt"), duration=round(vdur, 2))
    if (v["width"], v["height"]) != (1080, 1920): probs.append((0, "format", f'size is {v["width"]}x{v["height"]}, should be 1080x1920'))
    if abs(fps - 30) > 0.01: probs.append((0, "format", f"frame rate {fps:.2f}, should be 30"))
    if v["codec_name"] != "h264" or v.get("pix_fmt") != "yuv420p": probs.append((0, "format", f'{v["codec_name"]}/{v.get("pix_fmt")}, should be h264/yuv420p'))
    if not au: probs.append((0, "sound", "no audio stream"))
    else:
        adur = float(au.get("duration") or vdur); info["audio_duration"] = round(adur, 2)
        if abs(adur - vdur) > 0.15: probs.append((min(adur, vdur), "sound", f"audio {adur:.2f}s vs video {vdur:.2f}s: lengths differ"))

    impacts = []
    for part in filter(None, a.impacts.split(",")):
        t0, hold = map(float, part.split(":")); impacts.append((t0 - 0.05, t0 + 0.12 + hold + 0.25))
    cover_win = (vdur - a.cover - 0.1, vdur + 1)

    # ---- frame analysis ----
    F = frames(a.video, fps); n = len(F); t = np.arange(n) / fps
    info["frames"] = n
    g = F.astype(np.float32).mean(axis=3)                    # luminance-ish
    mean = g.mean(axis=(1, 2))
    diff = np.r_[0, np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))]
    raw = [i for i in range(1, n) if diff[i] > 22]
    cuts = [i for k, i in enumerate(raw) if k == 0 or i - raw[k - 1] > 3]     # a whip's frames count as one cut
    info["cuts"] = [round(float(t[i]), 2) for i in cuts]

    blk = [t[i] for i in range(n) if mean[i] < 8 and not in_windows(t[i], impacts)]
    for s, e in ranges(blk, 0.1): probs.append((s, "black", f"black frames {s:.2f}-{e:.2f}s (not a planned impact)"))
    wht = [t[i] for i in range(n) if mean[i] > 240 and not in_windows(t[i], impacts)]
    for s, e in ranges(wht, 0.1): probs.append((s, "flash", f"white frames {s:.2f}-{e:.2f}s (not a planned impact)"))

    still = [t[i] for i in range(1, n) if diff[i] < 0.15 and not in_windows(t[i], impacts) and not in_windows(t[i], [cover_win])]
    for s, e in ranges(still, 1.5 / fps):
        if e - s >= 1.2: probs.append((s, "frozen", f"picture frozen {s:.2f}-{e:.2f}s"))

    for i in range(1, n - 1):
        a_, b_ = diff[i], np.abs(g[i + 1] - g[i - 1]).mean()
        if a_ > 18 and b_ < a_ * 0.35 and not in_windows(t[i], impacts) and not in_windows(t[i], [cover_win]):
            probs.append((t[i], "glitch", f"single-frame glitch at {t[i]:.2f}s (frame differs from both neighbours)"))

    edges = []
    for i in range(n):
        if mean[i] < 40 or in_windows(t[i], impacts) or in_windows(t[i], [cover_win]): continue
        for name, edge, inner in (("left", g[i, :, 0], g[i, :, 4:8]), ("right", g[i, :, -1], g[i, :, -8:-4]),
                                  ("top", g[i, 0, :], g[i, 4:8, :]), ("bottom", g[i, -1, :], g[i, -8:-4, :])):
            if edge.mean() < 12 and edge.std() < 8 and inner.mean() > edge.mean() + 25: edges.append((t[i], name))
    for side in ("left", "right", "top", "bottom"):
        for s, e in ranges([x for x, nm in edges if nm == side], 0.2):
            probs.append((s, "edge", f"black strip on the {side} edge {s:.2f}-{e:.2f}s (layer not wide/tall enough for the camera move)"))

    # ---- sound ----
    if au:
        r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-af", "ebur128=peak=true", "-f", "null", "-"])
        txt = r.stderr
        try:
            I = float(txt.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0]); info["lufs"] = I
            if not -16 <= I <= -12: probs.append((0, "sound", f"loudness {I:.1f} LUFS, should be about -14"))
            tp = float(txt.split("True peak:")[1].split("Peak:")[1].split("dBFS")[0]); info["true_peak"] = tp
            if tp > -0.5: probs.append((0, "sound", f"true peak {tp:.1f} dBTP: may clip, keep it below -1"))
        except Exception: pass
        r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", a.video, "-af", "silencedetect=n=-45dB:d=1.5", "-f", "null", "-"])
        for ln in r.stderr.splitlines():
            if "silence_start" in ln:
                s = float(ln.split("silence_start:")[1])
                if not in_windows(s + 0.2, impacts) and not in_windows(s + 0.2, [cover_win]) and s < vdur - a.cover - 1.0:
                    probs.append((s, "sound", f"silence over 1.5 s starting at {s:.2f}s"))

    # ---- sheets ----
    fs = font(13)
    step = max(1, int(round(fps * 0.5))); idx = list(range(0, n, step)); per = 60; cols = 10
    for k in range(0, len(idx), per):
        chunk = idx[k:k + per]; rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * TW, rows * (TH + 18)), (30, 30, 30)); d = ImageDraw.Draw(sheet)
        for j, i in enumerate(chunk):
            x, y = (j % cols) * TW, (j // cols) * (TH + 18)
            sheet.paste(Image.fromarray(F[i]), (x, y + 18)); d.text((x + 4, y + 2), f"{t[i]:.1f}s", font=fs, fill=(255, 255, 255))
        sheet.save(os.path.join(a.out, f"overview_{k // per + 1}.png"))
    marks = sorted(set([round(t[i], 2) for i in cuts] + [round(p[0], 2) for p in probs if p[1] not in ("format", "sound") or p[0] > 0]))[:40]
    if marks:
        big = []
        for m in marks:
            fi = int(round(m * fps)); lo, hi = max(0, fi - 1), min(n - 1, fi + 1)
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"select='between(n\\,{lo}\\,{hi})',scale=240:426",
                                "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
            fb = 240 * 426 * 3
            row = [Image.frombytes("RGB", (240, 426), r.stdout[k * fb:(k + 1) * fb]) for k in range(len(r.stdout) // fb)][:3]
            while len(row) < 3: row.append(Image.new("RGB", (240, 426)))
            big.append((m, row))
        per_row = 2
        rows = (len(big) + per_row - 1) // per_row
        sheet = Image.new("RGB", (per_row * (3 * 240 + 30), rows * (426 + 24)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
        for j, (m, row) in enumerate(big):
            x0, y0 = (j % per_row) * (3 * 240 + 30), (j // per_row) * (426 + 24)
            flag = [p[2] for p in probs if abs(p[0] - m) < 0.02]
            d.text((x0 + 4, y0 + 4), f"{m:.2f}s  " + (flag[0][:70] if flag else "cut"), font=fs, fill=(255, 90, 80) if flag else (220, 220, 220))
            for c, im in enumerate(row): sheet.paste(im, (x0 + c * 240, y0 + 24))
        sheet.save(os.path.join(a.out, "moments.png"))

    # ---- motion strips: 8 consecutive frames from the middle of every shot ----
    bounds = [0] + list(cuts) + [n]
    segs = [(bounds[k], bounds[k + 1]) for k in range(len(bounds) - 1) if bounds[k + 1] - bounds[k] >= 12]
    SW, SH = 200, 356
    strips = []
    for s_, e_ in segs:
        lo = max(s_, (s_ + e_) // 2 - 4); hi = min(e_ - 1, lo + 7)
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", f"select='between(n\\,{lo}\\,{hi})',scale={SW}:{SH}",
                            "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        fb = SW * SH * 3
        fr = [Image.frombytes("RGB", (SW, SH), r.stdout[k * fb:(k + 1) * fb]) for k in range(len(r.stdout) // fb)][:8]
        for im in fr:
            dd = ImageDraw.Draw(im)
            for gx in range(0, SW, 20): dd.line([(gx, int(SH * 0.55)), (gx, SH)], fill=(255, 40, 40), width=1)
        strips.append((t[lo], fr))
    per = 6
    for k in range(0, len(strips), per):
        chunk = strips[k:k + per]
        sheet = Image.new("RGB", (8 * SW, len(chunk) * (SH + 22)), (20, 20, 20)); d = ImageDraw.Draw(sheet)
        for j, (ts, fr) in enumerate(chunk):
            d.text((4, j * (SH + 22) + 3), f"shot at {ts:.2f}s: 8 consecutive frames (check feet against the red lines)", font=fs, fill=(230, 230, 230))
            for c, im in enumerate(fr): sheet.paste(im, (c * SW, j * (SH + 22) + 22))
        sheet.save(os.path.join(a.out, f"motion_{k // per + 1}.png"))
    for ln in filter(None, (x.strip(" []'\"") for x in a.motion_warnings.replace("', '", "\n").splitlines())):
        probs.append((0, "motion", f"engine warning: {ln}"))

    probs.sort()
    rep = [f"QA {os.path.basename(a.video)}: " + ", ".join(f"{k}={v}" for k, v in info.items() if k != "cuts"),
           f"cuts at: {info['cuts']}", ""]
    rep += [f"PROBLEM [{c}] {m}" for _, c, m in probs] or ["No automatic problems found."]
    rep += ["", "NOW LOOK at every overview_N.png, moments.png and motion_N.png for anything out of place (see the checklist in claude/studio-look.md)."]
    open(os.path.join(a.out, "report.txt"), "w").write("\n".join(rep))
    json.dump(dict(info=info, problems=[dict(t=round(x, 2), kind=c, msg=m) for x, c, m in probs]), open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print("\n".join(rep))
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
