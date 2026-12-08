#!/usr/bin/env python3
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
from PIL import Image
KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
REFD = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/bubble_refs")
OUT = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/bubbles_v2/attempts")
os.makedirs(OUT, exist_ok=True)
REFS = {"dangnian":"ref_说话_两行_ep35_当年就是这个劲头.png","ayi":"ref_说话_两行_ep36_阿姨没洗头.png","jianlai":"ref_说话_长句_ep36_捡来的.png"}
def uri(k):
    with open(os.path.join(REFD, REFS[k]), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()
def download(url, outpath):
    tmp = outpath + ".part"
    for a in range(6):
        subprocess.run(["curl","-sL","--retry","3","-C","-","-o",tmp,url], capture_output=True)
        try:
            im = Image.open(tmp); im.verify(); os.replace(tmp, outpath); return os.path.getsize(outpath)
        except Exception:
            if a == 5: raise RuntimeError("dl fail")
            time.sleep(3)
BASE = ("纯白背景，画面中央只有一个漫画对话气泡，占画面大部分。严格照参考图里的黑色软头笔手写笔迹来写字：笔画粗、有明显的粗细变化和柔软笔锋，"
        "是真人手写的毛笔软头笔字，不要印刷体、不要电脑字体、不要细线条字。气泡是白色填充、细黑边框，下方带一个小小的尖尾巴。"
        "气泡里只写这一句话，文字是：%s 。直接写这句话本身，不要在句子前后加任何引号、书名号或括号，不要加任何其他文字或符号。不要画人物，不要水印。")
JOBS = [("B04_r1","Apple，跟妈妈读。","jianlai"),("B05_r1","这张当瓦，正好。","dangnian"),("B06_r1","三、二、一——","ayi"),("B07_r1","他今天不见客。","dangnian")]
for jid, text, ref in JOBS:
    body = {"model": MODEL, "prompt": BASE % text, "size": "1536x1024", "response_format": "url", "watermark": False, "image": [uri(ref)]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type":"application/json","Authorization":"Bearer "+KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r: data = json.loads(r.read())
        n = download(data["data"][0]["url"], os.path.join(OUT, jid + ".jpg"))
        print(jid, "OK", n, flush=True)
    except Exception as e:
        print(jid, "ERR", type(e).__name__, str(e)[:150], flush=True)
    time.sleep(2)
print("DONE")
