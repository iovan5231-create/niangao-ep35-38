#!/usr/bin/env python3
"""Composite bubbles onto frames: crop bubble by largest dark connected component,
paste with per-channel minimum (white-blend). Outputs frames_clean/ and frames_bubbled/ at 1080x1920."""
import os
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920

# shot -> [(bubble_id, x, y, width)]
PLACEMENTS = {
    "D1a": [("D1a_1", 80, 205, 430)],
    "D1b": [("D1b_1", 600, 205, 400), ("D1b_2", 70, 230, 320)],
    "D2a": [("D2a_1", 280, 200, 560)],
    "D2b": [("D2b_1", 430, 215, 500)],
    "D3a": [("D3a_1", 60, 205, 430)],
    "D3b": [("D3b_1", 360, 195, 520), ("D3b_2", 90, 480, 300)],
    "D4a": [("D4a_1", 250, 195, 610)],
    "D4b": [("D4b_2", 400, 190, 630), ("D4b_1", 700, 560, 250)],
    "D5a": [("D5a_1", 60, 200, 380)],
    "D5b": [("D5b_1", 540, 220, 510)],
    "C1": [("C1_1", 230, 195, 630)],
    "C2": [("C2_1", 420, 200, 440)],
    "C4": [("C4_1", 70, 200, 430), ("C4_2", 590, 205, 400)],
    "C6": [("C6_1", 500, 185, 510)],
}
SHOTS = ["T00","D1a","D1b","D2a","D2b","D3a","D3b","D4a","D4b","D5a","D5b","D5c","C1","C2","C3","C4","C5","C6"]

def crop_bubble(path):
    im = Image.open(path).convert("L")
    a = np.array(im)
    mask = (a < 170).astype(np.uint8)
    # largest connected component via simple flood fill on downscaled mask for bbox robustness:
    # use scipy if available, else fallback to full dark bbox trimmed by rows/cols density
    try:
        from scipy import ndimage
        lab, n = ndimage.label(mask)
        if n == 0:
            raise ValueError("empty")
        sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
        big = 1 + int(np.argmax(sizes))
        ys, xs = np.where(lab == big)
        # expand bbox to include text inside outline: use outline bbox
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    except Exception:
        ys, xs = np.where(mask > 0)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    pad = 12
    x0 = max(0, x0 - pad); y0 = max(0, y0 - pad)
    x1 = min(a.shape[1] - 1, x1 + pad); y1 = min(a.shape[0] - 1, y1 + pad)
    return Image.open(path).convert("RGB").crop((x0, y0, x1 + 1, y1 + 1))

os.makedirs(f"{BASE}/frames_clean", exist_ok=True)
os.makedirs(f"{BASE}/frames_bubbled", exist_ok=True)
cache = {}
for shot in SHOTS:
    frame = Image.open(f"{BASE}/frames/{shot}.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    frame.save(f"{BASE}/frames_clean/{shot}.jpg", quality=92)
    out = np.array(frame).astype(np.uint8)
    for bid, x, y, w in PLACEMENTS.get(shot, []):
        if bid not in cache:
            cache[bid] = crop_bubble(f"{BASE}/bubbles/{bid}.jpg")
        bub = cache[bid]
        ratio = w / bub.width
        bub_r = bub.resize((w, max(1, int(bub.height * ratio))), Image.LANCZOS)
        ba = np.array(bub_r).astype(np.float32)
        hh, ww = ba.shape[:2]
        y2, x2 = min(H, y + hh), min(W, x + ww)
        region = out[y:y2, x:x2].astype(np.float32)
        patch = ba[:y2 - y, :x2 - x]
        lum = patch.mean(axis=2, keepdims=True)
        alpha = np.clip((255.0 - lum - 18.0) / 190.0, 0.0, 1.0)
        out[y:y2, x:x2] = (region * (1 - alpha) + patch * alpha).astype(np.uint8)
    Image.fromarray(out).save(f"{BASE}/frames_bubbled/{shot}.jpg", quality=92)
    print(shot, "done", len(PLACEMENTS.get(shot, [])), "bubbles")
