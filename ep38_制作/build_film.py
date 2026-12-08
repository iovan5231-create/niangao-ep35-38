#!/usr/bin/env python3
"""Build EP38 final film: per-shot zoompan segments, bubble pop at 25%, shake on C1/C3/C4,
concat, BGM loudnorm -14 LUFS with 0.8s fade-out. Total 750 frames @25fps = 30.00s."""
import os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
SEG = f"{BASE}/segments"
os.makedirs(SEG, exist_ok=True)
FPS = 25

# shot, frames, mode: in|out|still ; shake flag
PLAN = [
    ("T00", 50, "in", False),
    ("D1a", 44, "in", False),
    ("D1b", 47, "out", False),
    ("D2a", 47, "in", False),
    ("D2b", 47, "out", False),
    ("D3a", 47, "in", False),
    ("D3b", 47, "out", False),
    ("D4a", 47, "in", False),
    ("D4b", 47, "out", False),
    ("D5a", 47, "in", False),
    ("D5b", 47, "out", False),
    ("D5c", 47, "in", False),
    ("C1", 31, "in", True),
    ("C2", 31, "out", False),
    ("C3", 31, "in", True),
    ("C4", 31, "out", True),
    ("C5", 31, "in", False),
    ("C6", 31, "still", False),
]
BUBBLED = {"D1a","D1b","D2a","D2b","D3a","D3b","D4a","D4b","D5a","D5b","C1","C2","C4","C6"}

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL:", " ".join(cmd[:6]), "...", r.stderr[-600:])
        sys.exit(1)

def zoom_expr(mode, shake):
    if mode == "in":
        z = "1+0.06*on/{n}"
    elif mode == "out":
        z = "1.06-0.06*on/{n}"
    else:
        z = "1.02"
    x = "iw/2-(iw/zoom/2)"
    y = "ih/2-(ih/zoom/2)"
    if shake:
        x += "+4*sin(on*2.3)"
        y += "+3*cos(on*2.9)"
    return z, x, y

def make_seg(img, n, mode, shake, out):
    z, x, y = zoom_expr(mode, shake)
    zf = z.format(n=max(1, n - 1))
    vf = f"zoompan=z='{zf}':x='{x}':y='{y}':d={n}:s=1080x1920:fps={FPS},format=yuv420p"
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", img,
         "-vf", vf, "-frames:v", str(n), "-c:v", "libx264", "-crf", "18",
         "-preset", "medium", out])

shot_files = []
for shot, n, mode, shake in PLAN:
    clean = f"{BASE}/frames_clean/{shot}.jpg"
    final_seg = f"{SEG}/{shot}.mp4"
    if shot in BUBBLED:
        bub = f"{BASE}/frames_bubbled/{shot}.jpg"
        tmp_c, tmp_b = f"{SEG}/{shot}_clean.mp4", f"{SEG}/{shot}_bub.mp4"
        make_seg(clean, n, mode, shake, tmp_c)
        make_seg(bub, n, mode, shake, tmp_b)
        n1 = max(1, round(n * 0.25))
        fc = (f"[0:v]trim=end_frame={n1},setpts=PTS-STARTPTS[a];"
              f"[1:v]trim=start_frame={n1},setpts=PTS-STARTPTS[b];"
              f"[a][b]concat=n=2:v=1[out]")
        run(["ffmpeg", "-y", "-v", "error", "-i", tmp_c, "-i", tmp_b,
             "-filter_complex", fc, "-map", "[out]", "-c:v", "libx264",
             "-crf", "18", "-preset", "medium", final_seg])
        os.remove(tmp_c); os.remove(tmp_b)
    else:
        make_seg(clean, n, mode, shake, final_seg)
    shot_files.append(final_seg)
    print(shot, n, "ok", flush=True)

listfile = f"{SEG}/list.txt"
with open(listfile, "w") as f:
    for p in shot_files:
        f.write(f"file '{p}'\n")
silent = f"{SEG}/silent.mp4"
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listfile,
     "-c:v", "libx264", "-crf", "18", "-preset", "medium", silent])

bgm = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_立案与改稿过程/audio/EuropiumPeace_秋日私语_汽水30s.m4a")
final = f"{BASE}/final/EP38_成片_v1.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", silent, "-i", bgm,
     "-filter_complex",
     "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st=29.2:d=0.8[a]",
     "-map", "0:v", "-map", "[a]", "-t", "30", "-c:v", "copy",
     "-c:a", "aac", "-b:a", "192k", final])
print("FINAL", final)
