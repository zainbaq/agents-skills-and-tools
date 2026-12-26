#!/usr/bin/env python3
"""Sample a video into timestamped contact sheets + a motion track.
usage: analyze.py VIDEO OUTDIR [--start S --end E --fps F] [--zoom T X Y W H]
       analyze.py VIDEO OUTDIR --bar X Y W H [--bar-fps F] [--start S --end E]   (adds a fill track for one HUD bar)
"""
import argparse, json, os, re, subprocess, sys

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def probe(src):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", src])
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    num, den = v["r_frame_rate"].split("/")
    return {"duration": float(j["format"]["duration"]), "width": v["width"], "height": v["height"],
            "fps": round(float(num) / float(den), 2), "has_audio": a is not None,
            "size_mb": round(int(j["format"]["size"]) / 1e6, 1)}

def system_font():
    # Windows and macOS ffmpeg builds have no default font, so drawtext needs an explicit file there
    for f in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.exists(f):
            return "fontfile='" + f.replace("\\", "/").replace(":", "\\:") + "':"
    return ""

def sheets(src, out, start, end, fps, cols=4, rows=3, width=640):
    # timestamps are burned in as absolute source time
    vf = (f"fps={fps},scale={width}:-1,"
          f"drawtext={system_font()}text='%{{pts\\:hms\\:{start}}}':x=8:y=8:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.7,"
          f"tile={cols}x{rows}")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-to", str(end), "-i", src,
         "-vf", vf, os.path.join(out, "sheet_%02d.jpg")])
    return sorted(f for f in os.listdir(out) if f.startswith("sheet_"))

def motion(src, start, end, bucket=0.5):
    # scene score per frame on a small proxy -> mean per bucket, robust-normalised 0..1
    r = run(["ffmpeg", "-v", "error", "-ss", str(start), "-to", str(end), "-i", src, "-an",
             "-vf", "scale=320:-1,select='gte(scene,0)',metadata=print:file=-", "-f", "null", "-"])
    t, acc = None, {}
    for line in r.stdout.splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(r"scene_score=([\d.]+)", line)
        if m and t is not None:
            acc.setdefault(int(t / bucket), []).append(float(m.group(1)))
    if not acc:
        return [], []
    means = {k: sum(v) / len(v) for k, v in acc.items()}
    srt = sorted(means.values())
    p95 = srt[min(len(srt) - 1, int(len(srt) * 0.95))] or 1e-6
    track = [{"t": round(start + k * bucket, 1), "score": round(min(1, means[k] / p95), 2)} for k in sorted(means)]
    dead, run_start = [], None
    for s in track + [{"t": track[-1]["t"] + bucket, "score": 1}]:
        if s["score"] < 0.08:
            run_start = s["t"] if run_start is None else run_start
        else:
            if run_start is not None and s["t"] - run_start >= 1.0:
                dead.append([run_start, s["t"]])
            run_start = None
    return track, dead

def bar_track(src, start, end, box, fps=4.0, cols=200, min_step=0.05):
    """Fill level (0..1, measured from the left) of one horizontal HUD bar, sampled at `fps`.
    box = x, y, w, h in source pixels, drawn around the bar at its FULL length.
    A column counts as filled when it is brighter than the midpoint of the dark and bright levels seen in the box.
    A bright scene behind the empty part of a bar reads as extra fill, so rises shorter than 3 s are removed.
    Returns the track plus the changes of at least `min_step` that hold for the next sample. All values are estimates."""
    x, y, w, h = box
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-to", str(end), "-i", src, "-an",
                        "-vf", f"fps={fps},crop={w}:{h}:{x}:{y},scale={cols}:1:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    rows = [r.stdout[i:i + cols] for i in range(0, len(r.stdout) - cols + 1, cols)]
    if not rows:
        return None
    flat = sorted(b for row in rows for b in row)
    lo, hi = flat[int(len(flat) * 0.05)], flat[int(len(flat) * 0.95)]
    if hi - lo < 40:  # the box never shows a clear filled and empty state
        return {"box": [x, y, w, h], "sample_fps": fps, "error": "no clear contrast in the box; check the coordinates"}
    thr, gap = (lo + hi) / 2, max(2, cols // 50)
    fills = []
    for row in rows:
        last, miss = 0, 0
        for i, b in enumerate(row):
            if b >= thr:
                last, miss = i + 1, 0
            else:
                miss += 1
                if miss > gap:
                    break
        fills.append(round(last / cols, 3))
    k = max(1, int(fps * 1.5))  # rolling minimum then maximum over 3 s: drops keep their time, short rises vanish
    lo_env = [min(fills[max(0, i - k):i + k + 1]) for i in range(len(fills))]
    sm = [max(lo_env[max(0, i - k):i + k + 1]) for i in range(len(fills))]
    track = [{"t": round(start + i / fps, 2), "fill": f} for i, f in enumerate(sm)]
    changes, level = [], sm[0]
    for i in range(1, len(sm) - 1):
        if abs(sm[i] - level) >= min_step and abs(sm[i + 1] - level) >= min_step:
            j = i  # follow the move until it settles, so one hit is one change
            while j + 1 < len(sm) and abs(sm[j + 1] - sm[j]) >= 0.01 and (sm[j + 1] - sm[j]) * (sm[i] - level) > 0:
                j += 1
            changes.append({"t": track[i]["t"], "from": round(level, 2), "to": round(sm[j], 2),
                            "kind": "drop" if sm[j] < level else "rise"})
            level = sm[j]
        elif abs(sm[i] - level) < min_step:
            level = level * 0.8 + sm[i] * 0.2  # drift slowly with noise
    return {"box": [x, y, w, h], "sample_fps": fps, "threshold": round(thr, 1), "start_fill": sm[0], "end_fill": sm[-1],
            "min_fill": min(sm), "drops": sum(c["kind"] == "drop" for c in changes),
            "rises": sum(c["kind"] == "rise" for c in changes), "changes": changes, "track": track}

def loudness(src):
    r = run(["ffmpeg", "-hide_banner", "-i", src, "-vn", "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume: ([-\d.]+) dB", r.stderr)
    return float(m.group(1)) if m else None

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0); ap.add_argument("--end", type=float)
    ap.add_argument("--fps", type=float)
    ap.add_argument("--zoom", nargs=5, metavar=("T", "X", "Y", "W", "H"))
    ap.add_argument("--bar", nargs=4, type=int, metavar=("X", "Y", "W", "H"))
    ap.add_argument("--bar-fps", type=float, default=4.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    info = probe(a.src)
    if a.zoom:  # one enlarged crop for reading HUD text
        t, x, y, w, h = a.zoom
        dst = os.path.join(a.out, f"zoom_{float(t):07.2f}.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", a.src, "-frames:v", "1", "-update", "1",
             "-vf", f"crop={w}:{h}:{x}:{y},scale=1400:-1", dst])
        print(dst); sys.exit()
    end = a.end or info["duration"]
    span = end - a.start
    if a.bar:  # fill track for one HUD bar; no contact sheets
        bar = bar_track(a.src, a.start, end, a.bar, a.bar_fps)
        json.dump(bar, open(os.path.join(a.out, "bar.json"), "w", encoding="utf-8"))
        print(json.dumps({k: v for k, v in (bar or {}).items() if k != "track"}, indent=1)); sys.exit()
    # up to 2 fps on short videos (~144 frames), never under 1 fps up to 10 minutes, ~600 frames beyond that
    fps = a.fps or min(2.0, max(144 / span, min(1.0, 600 / span)))
    files = sheets(a.src, a.out, a.start, end, fps)
    track, dead = motion(a.src, a.start, end)
    info.update({"window": [a.start, end], "sample_fps": round(fps, 3), "sheets": files,
                 "mean_volume_db": loudness(a.src) if info["has_audio"] else None,
                 "dead_time": dead, "motion": track})
    json.dump(info, open(os.path.join(a.out, "analysis.json"), "w", encoding="utf-8"))
    print(json.dumps({k: v for k, v in info.items() if k != "motion"}, indent=1))
