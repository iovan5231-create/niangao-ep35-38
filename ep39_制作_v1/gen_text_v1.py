#!/usr/bin/env python3
"""EP39 v1 text page via Seedream 5.5, imitating the reference hand. Key from file, never printed.
Text is fully locked by EP39 storyboard v1 (approved 2026-12-09): title + dots + the single bubble line.
Adapted from ep38_制作_v6/gen_text_v9.py (same endpoint, model, reference)."""
import json, urllib.request, urllib.error, os, base64, sys

BASE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
REF = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v6/refs_原作帧池/ep36_01.png")

ref_b64 = base64.b64encode(open(REF, "rb").read()).decode()
prompt = (
    "仿写参考图中的手写字体。一张竖版白纸，纯白背景，上面用纯黑色手写字分开写下下面三段文字，"
    "每段独立成块、块与块之间留大空白，不要画任何图案、边框和气泡，只要字：\n"
    "第一段（最大、最粗、饱满有肉）：孩子静悄悄\n"
    "第二段（只有三个大黑点）：……\n"
    "第三段（小一号）：妈妈，不是我。\n"
    "每段文字必须一字不差，不要多字漏字，不要出现上面之外的任何文字。"
)
payload = {"model": MODEL, "prompt": prompt,
           "image": ["data:image/png;base64," + ref_b64],
           "size": "1920x1920", "response_format": "url", "watermark": False}
body = json.dumps(payload).encode()
req = urllib.request.Request(URL, data=body, headers={
    "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
try:
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.loads(r.read())
    url = (data.get("data") or [{}])[0].get("url")
    if not url:
        print("no-url:", json.dumps(data)[:300]); sys.exit(1)
    img = urllib.request.urlopen(url, timeout=180).read()
    out = f"{BASE}/text/文字页_v1.jpg"
    os.makedirs(f"{BASE}/text", exist_ok=True)
    open(out, "wb").write(img)
    print("ok", len(img), out)
except urllib.error.HTTPError as e:
    try:
        err = json.loads(e.read()); em = err.get("error", {})
        print(f"HTTP{e.code} {em.get('code')} {str(em.get('message'))[:200]}")
    except Exception:
        print(f"HTTP{e.code}")
    sys.exit(1)
