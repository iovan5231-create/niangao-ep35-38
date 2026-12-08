#!/usr/bin/env python3
# EP38 v2 title cards T00a/T00b via Seedream 5.5 (arkplan), handwriting refs from EP35-37 title cards.
# Key read from file at runtime, never printed/stored.
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
from PIL import Image

KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
REFD = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/bubble_refs")
OUT = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/frames")

def uri(fn):
    with open(os.path.join(REFD, fn), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()

def download(url, outpath):
    tmp = outpath + ".part"
    for attempt in range(6):
        subprocess.run(["curl", "-sL", "--retry", "3", "-C", "-", "-o", tmp, url], capture_output=True)
        try:
            im = Image.open(tmp); im.verify()
            os.replace(tmp, outpath)
            return os.path.getsize(outpath)
        except Exception:
            if attempt == 5: raise RuntimeError("download failed")
            time.sleep(3)

BASE = ("纯白背景的竖版画面，没有人物、没有任何图画元素，只有手写大字。严格照参考图里黑色软头笔的手写笔迹来写："
        "笔画粗细变化明显、笔锋柔软有力、真人手写感强，绝对不要印刷体、不要电脑字体。文字写在画面中央偏上位置，字要大、撑满画面宽度。")

CARDS = [
 ("T00a", BASE + "只写一行字，一共8个字，一字不差：『我到底造了什么孽』。全部黑色。不要写其他任何字。",
  ["ref_大字报_ep37_标题.png", "ref_大字报_ep36_标题.png"]),
 ("T00b", BASE + "只写两行字，一共9个字，一字不差：第一行写『要罚我啃』四个黑色字；第二行写『两块硬骨头』五个字，其中『两块』两个字要用红色写、并且明显放大，约为其他字的1.8倍大，『硬骨头』三个字是黑色。第二行整体比第一行大。不要写其他任何字。",
  ["ref_大字报_ep37_标题.png", "ref_大字报_ep35_标题.png"]),
]

def gen(cid, prompt, refs, outpath):
    body = {"model": MODEL, "prompt": prompt, "size": "1440x2560",
            "response_format": "url", "watermark": False, "image": [uri(r) for r in refs]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    items = data.get("data") or []
    if not items or not items[0].get("url"):
        raise RuntimeError("no image url")
    return download(items[0]["url"], outpath)

def main():
    only = sys.argv[1:] or None
    for cid, prompt, refs in CARDS:
        if only and cid not in only: continue
        outp = os.path.join(OUT, cid + ".jpg")
        if not only and os.path.exists(outp) and os.path.getsize(outp) > 50000:
            print(cid, "skip existing"); continue
        try:
            n = gen(cid, prompt, refs, outp)
            print(cid, "OK", n, flush=True)
        except urllib.error.HTTPError as e:
            try:
                em = json.loads(e.read()).get("error", {})
                print(cid, "HTTP", e.code, em.get("code"), str(em.get("message"))[:160], flush=True)
            except Exception:
                print(cid, "HTTP", e.code, flush=True)
        except Exception as e:
            print(cid, "ERR", type(e).__name__, str(e)[:160], flush=True)
        time.sleep(2)
    print("DONE")

if __name__ == "__main__":
    main()
