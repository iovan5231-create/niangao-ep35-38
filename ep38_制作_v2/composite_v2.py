#!/usr/bin/env python3
"""EP38 v2 composite: crop bubbles by largest dark component, alpha-blend onto frames.
Produces staged frames in comp/: for each shot, stage0 (clean), stage1 (bubble1),
stage1big (bubble1 at 106% for pop bounce), stage2/stage2big for two-bubble shots.
Variant shots also get *_var stages. All at 1080x1920."""
import os, glob
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
OUT = f"{BASE}/comp"
os.makedirs(OUT, exist_ok=True)

# shot -> [(bubble_num, x, y, width)] in pop order
PLACEMENTS = {
    "D1a": [(1, 80, 205, 430)],
    "D1b": [(2, 600, 205, 400), (3, 70, 230, 320)],
    "D2a": [(4, 280, 200, 560)],
    "D2b": [(5, 430, 215, 500)],
    "D3a": [(6, 60, 205, 430)],
    "D3b": [(7, 360, 195, 520), (8, 90, 480, 300)],
    "D4a": [(9, 250, 195, 610)],
    "D4b": [(10, 700, 560, 250), (11, 400, 190, 630)],
    "D5a": [(12, 60, 200, 380)],
    "D5b": [(13, 540, 220, 510)],
    "C1": [(14, 230, 195, 630)],
    "C2": [(15, 420, 200, 440)],
    "C4": [(16, 70, 200, 430), (17, 590, 205, 400)],
    "C6": [(18, 500, 185, 510)],
}
SHOTS = ["T00a", "T00b", "D1a", "D1b", "D2a", "D2b", "D3a", "D3b", "D4a", "D4b",
         "D5a", "D5b", "D5c", "C1", "C2", "C3", "C4", "C5", "C6"]
VAR_SHOTS = {"D1b", "D5b", "C1", "C3", "C4"}

def bubble_path(num):
    g = glob.glob(f"{BASE}/bubbles_v2/B{num:02d}_*.jpg")
    assert g, f"bubble {num} missing"
    return g[0]

def crop_bubble(path):
    im = Image.open(path).convert("L")
    a = np.array(im)
    mask = (a < 170).astype(np.uint8)
    from scipy import ndimage
    lab, n = ndimage.label(mask)
    assert n > 0, f"empty bubble {path}"
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    big = 1 + int(np.argmax(sizes))
    ys, xs = np.where(lab == big)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    pad = 12
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
    x1 = min(a.shape[1] - 1, x1 + pad); y1 = min(a.shape[0] - 1, y1 + pad)
    return Image.open(path).convert("RGB").crop((x0, y0, x1 + 1, y1 + 1))

_cache = {}
def get_bubble(num):
    if num not in _cache:
        _cache[num] = crop_bubble(bubble_path(num))
    return _cache[num]

def paste(base_arr, num, x, y, w, scale=1.0):
    bub = get_bubble(num)
    w2 = int(w * scale)
    ratio = w2 / bub.width
    bub_r = bub.resize((w2, max(1, int(bub.height * ratio))), Image.LANCZOS)
    # keep center fixed when scaled
    cx, cy = x + w // 2, y + int(bub.height * (w / bub.width)) // 2
    hh_full = bub_r.height
    x = int(cx - w2 // 2); y = int(cy - hh_full // 2)
    ba = np.array(bub_r).astype(np.float32)
    hh, ww = ba.shape[:2]
    out = base_arr
    y0, x0 = max(0, y), max(0, x)
    y2, x2 = min(H, y + hh), min(W, x + ww)
    if y2 <= y0 or x2 <= x0:
        return out
    region = out[y0:y2, x0:x2].astype(np.float32)
    patch = ba[y0 - y:y2 - y, x0 - x:x2 - x]
    lum = patch.mean(axis=2, keepdims=True)
    alpha = np.clip((255.0 - lum - 18.0) / 190.0, 0.0, 1.0)
    out[y0:y2, x0:x2] = (region * (1 - alpha) + patch * alpha).astype(np.uint8)
    return out

def build_stages(shot, src_path, suffix=""):
    frame = Image.open(src_path).convert("RGB").resize((W, H), Image.LANCZOS)
    base = np.array(frame).astype(np.uint8)
    Image.fromarray(base).save(f"{OUT}/{shot}{suffix}_s0.jpg", quality=92)
    places = PLACEMENTS.get(shot, [])
    cur = base.copy()
    for i, (num, x, y, w) in enumerate(places, start=1):
        big = cur.copy()
        big = paste(big, num, x, y, w, scale=1.06)
        Image.fromarray(big).save(f"{OUT}/{shot}{suffix}_s{i}big.jpg", quality=92)
        cur = paste(cur, num, x, y, w, scale=1.0)
        Image.fromarray(cur).save(f"{OUT}/{shot}{suffix}_s{i}.jpg", quality=92)
    print(shot + suffix, "stages:", 1 + 2 * len(places))

for shot in SHOTS:
    build_stages(shot, f"{BASE}/frames/{shot}.jpg")
    if shot in VAR_SHOTS:
        build_stages(shot, f"{BASE}/frames_var/{shot}_var.jpg", suffix="_var")
print("COMPOSITE DONE")
