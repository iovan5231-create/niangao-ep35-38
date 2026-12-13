#!/usr/bin/env python3
"""EP40 animatic v4: EP35/EP38 《无能为力》卡点规格 (build_v14.py).
每格统一 2.16s (4拍x0.54), 气泡 0.25s 弹出, 推镜 zoom 1.00->1.04,
片头 2.0s 无音乐。15格=32.4s 正文 + 2.0 = 34.4s。"""
import subprocess, os
from PIL import Image
import numpy as np
os.chdir(os.path.expanduser("~/workspace/niangao-ep35-38/ep40_制作_v1"))
W, H, FPS = 1080, 1920, 25
G = 2.16
scenes = {1:"media-generation-ep40-s1-v1-0-f66db77f-1261-493b-b5b5-5d207ffcb8b7.webp",2:"media-generation-ep40-s2-v5-0-0fc66c93-3196-471b-9a4c-8e020d38fefa.webp",3:"media-generation-ep40-s3-v1-0-5a68208e-e3b4-4fc7-a604-1cbc3b31e648.webp",4:"media-generation-ep40-s4-v5-0-7d96c266-c802-4bf1-ae75-3f6bb41987db.webp",5:"media-generation-ep40-s5-v1-0-6f2ced71-881c-4ddb-ba77-33547069bb2b.webp",6:"media-generation-ep40-s6-v1-0-5859dfed-cbbf-420c-af03-fcaa3d2764da.webp",7:"media-generation-ep40-s7-v1-0-02205e68-b750-4ae4-b092-7cb9fb3265e0.webp",8:"media-generation-ep40-s8-v1-0-1f74bdef-f1f5-4b9d-92a6-2a793d1d3cad.webp",9:"media-generation-ep40-s9-v1-0-46860cf1-4c20-407b-9cf1-d7acce24ced2.webp",10:"media-generation-ep40-s10-v1-0-00762767-84d8-495c-840b-1c3405cb528c.webp",11:"media-generation-ep40-s11-v4-0-1aa7c10e-5921-4db8-9bc4-175335cf2e95.webp",12:"media-generation-ep40-s12-v6-0-85a4a83d-4892-4e13-89c2-4e34fc2af1b6.webp",13:"media-generation-ep40-s13-v2-0-bc789cb5-9c54-459d-a9e1-21de67f0f2ec.webp",14:"media-generation-ep40-s14-v2-0-7571dfbc-6dbf-4be6-9cd4-25c8424a9c0d.webp",15:"media-generation-ep40-s15-v1-0-964dfc8e-989e-4a04-acc8-857eab942562.webp"}
boxes = {1:(75,610,595,790),8:(375,795,1040,915),4:(95,945,655,1125),11:(680,995,985,1180),7:(75,1160,560,1345),15:(600,1235,1025,1445),10:(55,1430,595,1635),13:(590,1550,1020,1735)}
v2 = Image.open("text/EP40_文字页_LibTV_v2.png"); v1 = Image.open("text/EP40_文字页_LibTV_v1.png")

def alpha(im):
    a = np.array(im.convert("RGB")).astype(np.int16); lum = a.min(axis=2)
    al = np.clip((248 - lum) * 3, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([a.astype(np.uint8), al]), "RGBA")

def contour_crop(page, box, expand=40, pad=14):
    from scipy import ndimage
    x0, y0, x1, y1 = box
    ex0 = max(0, x0 - expand); ey0 = max(0, y0 - expand)
    ex1 = min(page.width, x1 + expand); ey1 = min(page.height, y1 + expand)
    im = alpha(page.crop((ex0, ey0, ex1, ey1)))
    arr = np.array(im); mask = (arr[:, :, 3] > 12).astype(np.uint8)
    lab, n = ndimage.label(mask, np.ones((3, 3), int))
    keep = np.zeros_like(mask)
    for k in range(1, n):
        ys, xs = np.where(lab == k)
        inside = ((xs + ex0 >= x0) & (xs + ex0 < x1) & (ys + ey0 >= y0) & (ys + ey0 < y1)).mean()
        if inside > 0.5: keep[lab == k] = 1
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    im = Image.fromarray(arr, "RGBA")
    bbox = im.split()[3].point(lambda v: 255 if v > 12 else 0).getbbox()
    if bbox:
        bx0, by0, bx1, by1 = bbox
        im = im.crop((max(0, bx0 - pad), max(0, by0 - pad), min(im.width, bx1 + pad), min(im.height, by1 + pad)))
    return im

circles = contour_crop(v1, (590, 725, 735, 805), expand=25)

# 气泡层 (固定位置, 不随推镜缩放, 同 EP38)
bubble_layers = {}
for i, box in boxes.items():
    b = contour_crop(v2, box)
    bw = 820 if i == 8 else 700
    b = b.resize((bw, int(b.height * bw / b.width)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x = (W - bw) // 2; y = 80
    lay.alpha_composite(b, (x, y))
    if i in (1, 4, 7, 10, 13):
        c = circles.resize((170, int(circles.height * 170 / circles.width)))
        lay.alpha_composite(c, (min(x + bw - 10, W - 180), y + b.height - 70))
    bubble_layers[i] = lay

# 片头帧 (同 v3)
os.makedirs("animatic/frames_v5", exist_ok=True)
for name, box, ypos in [("title1", (60, 100, 1090, 400), 520), ("title2", (60, 395, 1005, 600), 760)]:
    fr = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    c = contour_crop(v1, box, expand=30)
    c = c.resize((980, int(c.height * 980 / c.width)))
    fr.alpha_composite(c, ((W - 980) // 2, ypos))
    fr.convert("RGB").save(f"animatic/frames_v5/{name}.jpg", quality=94)

segs = []
def encode_seg(name, frame_iter, n):
    seg = f"/tmp/ep40v5_{name}.mp4"; segs.append(seg)
    p = subprocess.Popen(["ffmpeg", "-y", "-nostdin", "-loglevel", "error", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", seg], stdin=subprocess.PIPE)
    for fr in frame_iter:
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    print("seg", name, "ok")

# 片头 1.2 + 0.8 = 2.0s
for name, dur in [("title1", 1.2), ("title2", 0.8)]:
    im = Image.open(f"animatic/frames_v5/{name}.jpg").convert("RGBA")
    encode_seg(name, [im] * int(round(dur * FPS)), int(round(dur * FPS)))

# 正文 15 格 x 2.16s, zoom 1.00->1.04, 气泡 0.25s 弹出
for i in [1,3,4,6,7,9,10,12,13,14,15]:
    src = Image.open("scenes/" + scenes[i]).convert("RGB")
    n = int(round(G * FPS))
    def gen(src=src, n=n, i=i):
        for k in range(n):
            z = 1.0 + 0.04 * (k / max(1, n - 1))
            scale = max(W / src.width, H / src.height) * z
            im = src.resize((int(src.width * scale), int(src.height * scale)))
            x = (im.width - W) // 2; y = (im.height - H) // 2
            fr = im.crop((x, y, x + W, y + H)).convert("RGBA")
            if i in bubble_layers and k >= int(0.25 * FPS):
                fr.alpha_composite(bubble_layers[i], (0, 0))
            yield fr
    encode_seg(f"S{i}", gen(), n)

lst = "/tmp/ep40v5_list.txt"
open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
subprocess.run(["ffmpeg", "-y", "-nostdin", "-loglevel", "error", "-f", "concat", "-safe", "0",
                "-i", lst, "-c", "copy", "/tmp/ep40v5_silent.mp4"], check=True)
print("silent done")

# 音乐: 正文起 32.4s, 前 2.0s 静音, 最后一拍硬停, loudnorm -14
music = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v6/audio/无能为力_疯狂的云_全曲.m4a")
out = "animatic/EP40_animatic_v5_两图版.mp4"
subprocess.run(["ffmpeg", "-y", "-nostdin", "-loglevel", "error",
                "-i", "/tmp/ep40v5_silent.mp4",
                "-i", music,
                "-filter_complex",
                "[1:a]atrim=0:23.76,asetpts=PTS-STARTPTS,adelay=2000|2000,"
                "loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                "-c:a", "aac", "-ar", "48000", "-ac", "2",
                "-t", "25.76", out], check=True)
print("done", out)
