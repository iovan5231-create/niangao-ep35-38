#!/usr/bin/env python3
"""EP38 v2 build: title 2.0s (fade out/in), main 26.24s scaled from v4 beat counts.
NO shake anywhere. Variant shots: main/var alternate every 9 frames (limited animation).
Non-variant: slow push-in <=4% (C6 fully still). Bubbles pop at ~30% (2nd at ~60%)
with 2-frame 106% bounce stage. SFX synthesized, mixed under music, loudnorm -14 LUFS."""
import os, subprocess, sys, json

BASE = os.path.dirname(os.path.abspath(__file__))
COMP = f"{BASE}/comp"
SEG = f"{BASE}/segments"
os.makedirs(SEG, exist_ok=True)
os.makedirs(f"{BASE}/final", exist_ok=True)
FPS = 25
ALT = 9  # variant alternation period in frames (~0.36s)

# shot, frames, kind: title_a/title_b/push/still/var
PLAN = [
    ("T00a", 25, "title_a"), ("T00b", 25, "title_b"),
    ("D1a", 41, "push"), ("D1b", 44, "var"), ("D2a", 44, "push"), ("D2b", 44, "push"),
    ("D3a", 44, "push"), ("D3b", 44, "push"), ("D4a", 44, "push"), ("D4b", 44, "push"),
    ("D5a", 44, "push"), ("D5b", 44, "var"), ("D5c", 44, "push"),
    ("C1", 29, "var"), ("C2", 29, "push"), ("C3", 29, "var"), ("C4", 29, "var"),
    ("C5", 29, "push"), ("C6", 30, "still"),
]
NBUB = {"D1a": 1, "D1b": 2, "D2a": 1, "D2b": 1, "D3a": 1, "D3b": 2, "D4a": 1,
        "D4b": 2, "D5a": 1, "D5b": 1, "C1": 1, "C2": 1, "C4": 2, "C6": 1}

def pops_for(shot, n):
    nb = NBUB.get(shot, 0)
    if nb == 0:
        return []
    if shot == "C4":
        return [round(n * 0.25), round(n * 0.60)][:nb]
    if nb == 1:
        return [round(n * 0.30)]
    return [round(n * 0.30), round(n * 0.60)]

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL:", " ".join(str(c) for c in cmd[:8]), "...", r.stderr[-800:])
        sys.exit(1)
    return r

def enc(inp, vf, n, out, loop=True):
    cmd = ["ffmpeg", "-y", "-v", "error"]
    if loop:
        cmd += ["-loop", "1"]
    cmd += ["-i", inp, "-vf", vf, "-frames:v", str(n),
            "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", str(FPS), out]
    run(cmd)

def stage_img(shot, stage, big=False, var=False):
    s = f"s{stage}" + ("big" if big else "")
    return f"{COMP}/{shot}{'_var' if var else ''}_{s}.jpg"

def build_push(shot, n, kind):
    """zoompan stage-trim assembly (zoom continuous across stage cuts)."""
    if kind == "still":
        zexpr = "1"
    else:
        zexpr = f"1+0.04*on/{max(1, n - 1)}"
    vf = (f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={n}:s=1080x1920:fps={FPS},format=yuv420p")
    pops = pops_for(shot, n)
    # pieces: (start, end, stage, big)
    pieces = []
    cur_stage, cur_start = 0, 0
    for i, p in enumerate(pops, start=1):
        pieces.append((cur_start, p, cur_stage, False))
        pieces.append((p, min(p + 2, n), i, True))
        cur_stage, cur_start = i, min(p + 2, n)
    pieces.append((cur_start, n, cur_stage, False))
    pieces = [pc for pc in pieces if pc[1] > pc[0]]
    stage_vids = {}
    for (_, _, st, big) in pieces:
        key = (st, big)
        if key not in stage_vids:
            out = f"{SEG}/{shot}_st{st}{'big' if big else ''}.mp4"
            enc(stage_img(shot, st, big), vf, n, out)
            stage_vids[key] = out
    if len(pieces) == 1:
        return stage_vids[(pieces[0][2], pieces[0][3])]
    inputs, fc_parts, labels = [], [], []
    for idx, (key) in enumerate([(p[2], p[3]) for p in pieces]):
        inputs += ["-i", stage_vids[key]]
    for idx, (a, b, st, big) in enumerate(pieces):
        fc_parts.append(f"[{idx}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{idx}]")
        labels.append(f"[v{idx}]")
    fc = ";".join(fc_parts) + ";" + "".join(labels) + f"concat=n={len(pieces)}:v=1[out]"
    out = f"{SEG}/{shot}.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc,
         "-map", "[out]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", out])
    return out

def build_var(shot, n):
    pops = pops_for(shot, n)
    def stage_at(f):
        st, big = 0, False
        for i, p in enumerate(pops, start=1):
            if f >= p:
                st, big = i, (f < p + 2)
        return st, big
    chunks = []  # (img, count)
    for f in range(n):
        st, big = stage_at(f)
        img = stage_img(shot, st, big, var=((f // ALT) % 2 == 1))
        if chunks and chunks[-1][0] == img:
            chunks[-1][1] += 1
        else:
            chunks.append([img, 1])
    files = []
    for i, (img, k) in enumerate(chunks):
        out = f"{SEG}/{shot}_chunk{i:02d}.mp4"
        enc(img, "format=yuv420p", k, out)
        files.append(out)
    if len(files) == 1:
        return files[0]
    lst = f"{SEG}/{shot}_list.txt"
    with open(lst, "w") as fh:
        for p in files:
            fh.write(f"file '{p}'\n")
    out = f"{SEG}/{shot}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", out])
    return out

def build_title(shot, kind):
    out = f"{SEG}/{shot}.mp4"
    fade = "fade=t=out:st=0.70:d=0.30" if kind == "title_a" else "fade=t=in:st=0:d=0.30"
    enc(f"{COMP}/{shot}_s0.jpg", f"{fade},format=yuv420p", 25, out)
    return out

# ---- build segments, collect absolute pop times ----
seg_files, sfx_pops, cursor = [], [], 0
shot_starts = {}
for shot, n, kind in PLAN:
    shot_starts[shot] = cursor
    if kind.startswith("title"):
        f = build_title(shot, kind)
    elif kind == "var":
        f = build_var(shot, n)
    else:
        f = build_push(shot, n, kind)
    seg_files.append(f)
    for p in pops_for(shot, n):
        sfx_pops.append((cursor + p) / FPS)
    cursor += n
    print(shot, n, kind, "ok", flush=True)
total_frames = cursor
assert total_frames == 706, total_frames
print("total frames", total_frames, "=", total_frames / FPS, "s")

lst = f"{SEG}/list_all.txt"
with open(lst, "w") as fh:
    for p in seg_files:
        fh.write(f"file '{p}'\n")
silent = f"{SEG}/silent_v2.mp4"
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", silent])

events = {"pops": [round(t, 3) for t in sfx_pops],
          "accent_C1": round((shot_starts["C1"] + pops_for("C1", 29)[0]) / FPS, 3),
          "slide_C4": round(shot_starts["C4"] / FPS + 0.05, 3),
          "thud_C6": round(shot_starts["C6"] / FPS + 0.10, 3)}
with open(f"{SEG}/sfx_events.json", "w") as fh:
    json.dump(events, fh, ensure_ascii=False, indent=1)
print("SFX events:", events)
print("SILENT DONE", silent)
