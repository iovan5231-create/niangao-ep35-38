#!/usr/bin/env python3
"""EP39 v2 text page via Seedream 5.5, imitating the reference hand. Key from file, never printed.
Text locked by EP39 storyboard v3 (approved 2026-12-09/10): title + dots + 4 inner-voice
lines + the single bubble line. 7 blocks on one page; the title ellipsis is its own block
so the title card can reveal the three dots one by one.
Adapted from ep39 gen_text_v1.py (v1 storyboard, 3 blocks) and ep38 gen_text_v9.py
(same endpoint, model, reference). Run only after the arkplan quota recovers (2026-12-22)."""
import json, urllib.request, urllib.error, os, base64, sys

BASE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
REF = os.path.expanduser("~/workspace/niangao-ep35-38/ep39_制作_v1/text/参考图_手写字_EP36原作帧.png")

ref_b64 = base64.b64encode(open(REF, "rb").read()).decode()
prompt = (
    "仿写参考图中的手写字体：黑色软头笔，字形孩子气歪扭、大小不一，整体微微左倾，"
    "起笔粗往后渐细、收笔细尖，笔画饱满有肉、粗细对比明显。一张竖版白纸，纯白背景，"
    "上面用纯黑色手写字分开写下下面 7 块文字，每块独立成块、块与块之间留大空白，"
    "不要画任何图案、边框和气泡，只要字：\n"
    "第一块（最大、最粗、饱满有肉）：孩子静悄悄\n"
    "第二块（只有三个大黑点）：……\n"
    "第三块（小一号）：好悠闲啊……\n"
    "第四块（小一号）：好像有点安静……\n"
    "第五块（小一号）：安静得不太对劲……\n"
    "第六块（小一号，较长可分两行）：感觉有什么不好的事情发生……\n"
    "第七块（小一号）：妈妈，不是我。\n"
    "每块文字必须一字不差，不要多字漏字，不要出现上面之外的任何文字。"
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
    out = f"{BASE}/文字页_v2.jpg"
    open(out, "wb").write(img)
    print("ok", len(img), out)
except urllib.error.HTTPError as e:
    try:
        err = json.loads(e.read()); em = err.get("error", {})
        print(f"HTTP{e.code} {em.get('code')} {str(em.get('message'))[:200]}")
    except Exception:
        print(f"HTTP{e.code}")
    sys.exit(1)
