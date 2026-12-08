#!/usr/bin/env python3
"""Generate EP38 speech bubbles one by one via Seedream 5.5. Key from file, never printed."""
import json, urllib.request, urllib.error, os, sys
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"

KINDS = {
    "speech": "一个圆润的手绘漫画对话气泡，白色填充、黑色手绘描边，气泡下方带一个小尖尾巴。气泡里只有一行黑色软头笔横排手写中文，字迹像毛笔手写、笔画自然。",
    "closed": "一个圆润的手绘漫画气泡，白色填充、黑色手绘描边，气泡完整闭合、没有任何尖尾巴。气泡里只有一行黑色软头笔横排手写中文，字迹像毛笔手写、笔画自然。",
    "boom": "一个手绘漫画爆炸框气泡（锯齿放射状边框），白色填充、黑色手绘描边。框里只有一行黑色软头笔横排手写中文，字迹像毛笔手写、笔画有力。",
}

# id, kind, exact text
BUBBLES = [
    ("D1a_1", "speech", "都别动啊。"),
    ("D1b_1", "closed", "我就接杯水。"),
    ("D1b_2", "speech", "我也是！"),
    ("D2a_1", "speech", "Apple，跟妈妈读。"),
    ("D2b_1", "speech", "这张当瓦，正好。"),
    ("D3a_1", "speech", "三、二、一——"),
    ("D3b_1", "speech", "他今天不见客。"),
    ("D3b_2", "speech", "不见！"),
    ("D4a_1", "speech", "你带十分钟，我躺一下。"),
    ("D4b_1", "speech", "驾！"),
    ("D4b_2", "speech", "……是让你带他，不是让他带你。"),
    ("D5a_1", "speech", "睡觉……"),
    ("D5b_1", "speech", "妈妈，我跟你说……"),
    ("C1_1", "boom", "五分钟，上车就走！"),
    ("C2_1", "speech", "我腿没电了。"),
    ("C4_1", "boom", "他爸——！"),
    ("C4_2", "closed", "最后一张……"),
    ("C6_1", "speech", "歇会儿再走吧。"),
]

def gen(item):
    bid, kind, text = item
    out = f"{BASE}/bubbles/{bid}.jpg"
    if os.path.exists(out) and os.path.getsize(out) > 20000:
        return bid, "skip-exists"
    prompt = (f"纯白背景，画面正中央只有{KINDS[kind]}"
              f"气泡里的文字必须一字不差地写成：「{text}」"
              "不要出现其他任何文字、字母、数字或符号，不要人物，不要其他图案，气泡以外是纯白。")
    payload = {"model": MODEL, "prompt": prompt, "size": "1536x1536",
               "response_format": "url", "watermark": False}
    body = json.dumps(payload).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.loads(r.read())
        url = (data.get("data") or [{}])[0].get("url")
        if not url:
            return bid, "no-url:" + json.dumps(data)[:200]
        img = urllib.request.urlopen(url, timeout=180).read()
        open(out, "wb").write(img)
        return bid, f"ok {len(img)}"
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()); em = err.get("error", {})
            return bid, f"HTTP{e.code} {em.get('code')} {str(em.get('message'))[:150]}"
        except Exception:
            return bid, f"HTTP{e.code}"
    except Exception as e:
        return bid, f"ERR {type(e).__name__} {str(e)[:150]}"

if __name__ == "__main__":
    want = sys.argv[1:]
    items = [b for b in BUBBLES if not want or b[0] in want]
    with ThreadPoolExecutor(max_workers=3) as ex:
        for bid, res in ex.map(gen, items):
            print(bid, res, flush=True)
