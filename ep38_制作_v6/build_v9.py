#!/usr/bin/env python3
"""EP38 v9 assembly: PIL frame render (slow push-in + text overlays) -> ffmpeg mux with music+SFX."""
import subprocess, math, os
from PIL import Image, ImageDraw
import numpy as np, glob

B = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v6")
SC = B + "/scenes/"
def shot(pat):
    return sorted(glob.glob(SC + pat))[0]
def rgba_text(name):
    im = Image.open(B + "/text/crops_v9/" + name + ".png").convert("L")
    alpha = im.point(lambda p: 255 - p)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.putalpha(alpha)
    return out

W, H, FPS = 1080, 1920, 25
TITLE_DUR = 2.0

# shot: (file, dur, zoom_end, text_name, text_w, text_xy, bubble) bubble: None|'oval'|'burst'
SHOTS = [
    (shot("media-generation-z1-*.webp"), 2.2, 1.05, "l1_shuizi", 700, (190, 150), None),
    (shot("media-generation-z2-*.webp"), 2.2, 1.04, None, 0, (0, 0), None),
    (shot("media-generation-z3-*.webp"), 1.1, 1.02, None, 0, (0, 0), None),
    (shot("media-generation-z4-*.webp"), 2.2, 1.05, "l2_zoulu", 620, (230, 170), None),
    (shot("media-generation-z5-*.webp"), 2.2, 1.02, None, 0, (0, 0), None),
    (shot("media-generation-z6-*.webp"), 2.2, 1.05, "l3_zuoxiang", 740, (300, 120), "oval"),
    (shot("media-generation-z8-*.webp"), 2.2, 1.04, "l4_qilai", 560, (430, 110), "burst"),
    (shot("media-generation-z9-*.webp"), 2.2, 1.05, "l5_yixiawu", 470, (70, 1480), None),
    (shot("media-generation-z10-*.webp"), 2.2, 1.04, "l6_chifan", 470, (470, 470), "oval"),
    (shot("media-generation-z11-*.webp"), 3.3, 1.05, None, 0, (0, 0), None),
    (shot("media-generation-z12-*.webp"), 3.66, 1.03, None, 0, (0, 0), None),
]

def bubble_layer(tw, th, kind):
    pad_x, pad_y = 46, 30
    lw, lh = tw + pad_x * 2, th + pad_y * 2
    lay = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if kind == "oval":
        d.ellipse([3, 3, lw - 4, lh - 4], outline=(30, 30, 30, 255), width=4)
    elif kind == "burst":
        cx, cy = lw / 2, lh / 2
        pts = []
        n = 14
        for i in range(n * 2):
            ang = math.pi * i / n
            r = 1.0 if i % 2 == 0 else 0.86
            pts.append((cx + (lw / 2 - 4) * r * math.cos(ang), cy + (lh / 2 - 4) * r * math.sin(ang)))
        d.polygon(pts, outline=(30, 30, 30, 255), width=4)
    return lay, pad_x, pad_y

frames = []
def render_shot(path, dur, zend, tname, tw, txy, kind):
    src = Image.open(path).convert("RGB")
    n = int(round(dur * FPS))
    txt = None; blay = None; bx = by = 0
    if tname:
        t = rgba_text(tname)
        r = tw / t.width
        t = t.resize((tw, int(t.height * r)))
        if kind:
            blay, px, py = bubble_layer(t.width, t.height, kind)
            bx, by = txy[0] - px, txy[1] - py
        txt = t
    for i in range(n):
        z = 1.0 + (zend - 1.0) * (i / max(1, n - 1))
        cw, ch = W / z, H / z
        sw = src.width / (src.height / H)  # width if height-normalized... simpler: cover-crop math
        # cover: scale src so it covers (W,H) then crop cw,ch region scaled back
        scale = max(W / src.width, H / src.height) * z
        im = src.resize((int(src.width * scale), int(src.height * scale)))
        x = (im.width - W) // 2; y = (im.height - H) // 2
        fr = im.crop((x, y, x + W, y + H)).convert("RGBA")
        if txt is not None and i >= int(0.25 * FPS):
            pop = min(1.0, (i - int(0.25 * FPS)) / 3.0)
            tt = txt if pop >= 1 else txt.resize((max(1, int(txt.width * (0.9 + 0.1 * pop))), max(1, int(txt.height * (0.9 + 0.1 * pop)))))
            if blay is not None:
                bb = blay if pop >= 1 else blay.resize((max(1, int(blay.width * (0.9 + 0.1 * pop))), max(1, int(blay.height * (0.9 + 0.1 * pop)))))
                fr.alpha_composite(bb, (bx + (txt.width - tt.width) // 2 - (blay.width - bb.width) // 2 if False else bx, by))
            fr.alpha_composite(tt, (txy[0] + (txt.width - tt.width) // 2, txy[1] + (txt.height - tt.height) // 2))
        frames.append(fr.convert("RGB"))

for s in SHOTS:
    render_shot(*s)
print("frames:", len(frames), "=", len(frames) / FPS, "s")

# title video (already built, has dot bloops)
title = B + "/text/标题卡_v9_演示_大字版.mp4"
silent = "/tmp/v9_silent.mp4"
p = subprocess.Popen(["ffmpeg", "-y", "-nostdin", "-loglevel", "error", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
for fr in frames:
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait()

music = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v5/music_无能为力_ep35提取.mp3")
sfx = B + "/sfx/"
# absolute text-appear times (title offset included)
starts = []
t = TITLE_DUR
for s in SHOTS:
    starts.append(t); t += s[1]
pop_times = [starts[i] + 0.25 for i, s in enumerate(SHOTS) if s[3]]
inputs = ["-i", silent, "-i", title, "-i", music]
fc = ["[1:v]trim=0:2,setpts=PTS-STARTPTS[tv]", "[0:v]setpts=PTS-STARTPTS[sv]",
      "[tv][sv]concat=n=2:v=1:a=0[v]"]
fc.append(f"[2:a]atrim=0:25.66,adelay={int(TITLE_DUR*1000)}|{int(TITLE_DUR*1000)},volume=0.9[mus]")
parts = ["[mus]"]
idx = 3
for pt in pop_times:
    inputs += ["-i", sfx + "pop.wav"]
    fc.append(f"[{idx}:a]adelay={int(pt*1000)}|{int(pt*1000)}[p{idx}]"); parts.append(f"[p{idx}]"); idx += 1
for name, when in [("thump.wav", TITLE_DUR), ("slap.wav", starts[9]), ("knock.wav", starts[10])]:
    inputs += ["-i", sfx + name]
    fc.append(f"[{idx}:a]adelay={int(when*1000)}|{int(when*1000)}[s{idx}]"); parts.append(f"[s{idx}]"); idx += 1
inputs += ["-i", sfx + "dot1.wav"]  # placeholder unused
fc.append("[1:a]atrim=0:2,apad=pad_dur=26[tita]")
parts.append("[tita]")
fc.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0,afade=t=out:st=26.2:d=1.4,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
out = B + "/final/EP38_成片_v9.mp4"
cmd = ["ffmpeg", "-y", "-nostdin", "-loglevel", "error"] + inputs + \
      ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out]
subprocess.run(cmd, check=True)
d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                   capture_output=True, text=True).stdout.strip()
print("done", out, d)
