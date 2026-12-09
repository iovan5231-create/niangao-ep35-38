#!/usr/bin/env python3
"""EP38 v13: music 0-23.4s (long sentence ends at the 23.4 silence; stretched final 8 beats = 17.30-23.4).
Grid shots x8, S10 2.16, S10b young black-face (z15) 2.16, S11 finale 1.80. Total body 23.40, film 25.40."""
import subprocess, math, os, glob
from PIL import Image, ImageDraw
B = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v6")
SC = B + "/scenes/"
def shot(pat): return sorted(glob.glob(SC + pat))[0]
def rgba_text(name):
    im = Image.open(B + "/text/crops_v9/" + name + ".png").convert("L")
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.putalpha(im.point(lambda p: 255 - p))
    return out
W, H, FPS = 1080, 1920, 25
G = 2.16
SHOTS = [
    (shot("media-generation-z1-*.webp"), G, 1.05, "l1_shuizi", 700, (190, 150), None),
    (shot("media-generation-z2-*.webp"), G, 1.04, None, 0, (0, 0), None),
    (shot("media-generation-z4-*.webp"), G, 1.05, "l2_zoulu", 620, (230, 170), None),
    (shot("media-generation-z13-*.webp"), G, 1.02, None, 0, (0, 0), None),
    (shot("media-generation-z6-*.webp"), G, 1.05, "l3_zuoxiang", 740, (300, 120), "oval"),
    (shot("media-generation-z8-*.webp"), G, 1.04, "l4_qilai", 560, (430, 110), "burst"),
    (shot("media-generation-z9-*.webp"), G, 1.05, "l5_yixiawu", 470, (70, 1660), None),
    (shot("media-generation-z10-*.webp"), G, 1.04, "l6_chifan", 420, (50, 1650), "oval"),
    (shot("media-generation-z11-*.webp"), G, 1.05, None, 0, (0, 0), None),
    (shot("*z15-s10b*.webp"), G, 1.03, None, 0, (0, 0), None),
    (shot("media-generation-z12-*.webp"), 1.80, 1.03, None, 0, (0, 0), None),
]
def bubble_layer(tw, th, kind):
    pad_x, pad_y = 46, 30
    lay = Image.new("RGBA", (tw + pad_x * 2, th + pad_y * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if kind == "oval":
        d.ellipse([3, 3, lay.width - 4, lay.height - 4], outline=(30, 30, 30, 255), width=4)
    else:
        cx, cy = lay.width / 2, lay.height / 2; pts = []
        for i in range(28):
            ang = math.pi * i / 14; r = 1.0 if i % 2 == 0 else 0.86
            pts.append((cx + (lay.width / 2 - 4) * r * math.cos(ang), cy + (lay.height / 2 - 4) * r * math.sin(ang)))
        d.polygon(pts, outline=(30, 30, 30, 255), width=4)
    return lay, pad_x, pad_y
segs = []
for si, (path, dur, zend, tname, tw, txy, kind) in enumerate(SHOTS):
    src = Image.open(path).convert("RGB")
    n = int(round(dur * FPS))
    txt = None; blay = None; bx = by = 0
    if tname:
        t = rgba_text(tname); r = tw / t.width
        txt = t.resize((tw, int(t.height * r)))
        if kind:
            blay, px, py = bubble_layer(txt.width, txt.height, kind)
            bx, by = txy[0] - px, txy[1] - py
    seg = f"/tmp/v13_seg{si}.mp4"; segs.append(seg)
    p = subprocess.Popen(["ffmpeg", "-y", "-nostdin", "-loglevel", "error", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", seg], stdin=subprocess.PIPE)
    for i in range(n):
        z = 1.0 + (zend - 1.0) * (i / max(1, n - 1))
        scale = max(W / src.width, H / src.height) * z
        im = src.resize((int(src.width * scale), int(src.height * scale)))
        x = (im.width - W) // 2; y = (im.height - H) // 2
        fr = im.crop((x, y, x + W, y + H)).convert("RGBA")
        if txt is not None and i >= int(0.25 * FPS):
            if blay is not None: fr.alpha_composite(blay, (bx, by))
            fr.alpha_composite(txt, txy)
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print("seg", si, "ok")
lst = "/tmp/v13_list.txt"
open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
subprocess.run(["ffmpeg", "-y", "-nostdin", "-loglevel", "error", "-f", "concat", "-safe", "0",
                "-i", lst, "-c", "copy", "/tmp/v13_silent.mp4"], check=True)
print("silent done")
