#!/usr/bin/env python3
# EP38 v2 bubbles: regenerate all 18 with EP35-37 bubble handwriting refs via Seedream 5.5 (arkplan).
# Key read from file at runtime, never printed/stored.
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
from PIL import Image

KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
REFD = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/bubble_refs")
OUT = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/bubbles_v2")
os.makedirs(OUT, exist_ok=True)

REFS = {
 "dangnian": "ref_说话_两行_ep35_当年就是这个劲头.png",
 "jintou": "ref_说话_问句_ep35_劲头.png",
 "ayi": "ref_说话_两行_ep36_阿姨没洗头.png",
 "jianlai": "ref_说话_长句_ep36_捡来的.png",
 "yuanlai": "ref_心声_ep36_原来是遗传的.png",
 "baozha_gou": "ref_爆炸_ep37_你不是狗用勺子.png",
 "baozha_pa": "ref_爆炸_ep37_别爬太高.png",
}
def uri(key):
    with open(os.path.join(REFD, REFS[key]), "rb") as f:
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

TAIL = "气泡下方带一个小小的尖尾巴。"
NOTAIL = "气泡是闭合的椭圆形，没有尾巴。"
BOOM = "气泡是爆炸形的锯齿尖角边框（喊话用），没有尾巴。"
BASE = ("纯白背景，画面中央只有一个漫画对话气泡，占画面大部分。严格照参考图里的黑色软头笔手写笔迹来写字："
        "笔画有明显的粗细变化和柔软笔锋，字距行距自然、略带手写的随意感，是真人手写的毛笔软头笔字，绝对不要印刷体、不要电脑字体、不要美术字。"
        "气泡是白色填充、细黑边框。气泡里只写下面这一句话，一字不差、不要多字少字、不要加任何其他文字：『%s』。不要画人物，不要其他元素，不要水印。")

# id, type-desc, text, ref
BUBBLES = [
 ("B01_D1a_妈妈", TAIL, "都别动啊。", "dangnian"),
 ("B02_D1b_爸爸", NOTAIL, "我就接杯水。", "ayi"),
 ("B03_D1b_年糕", TAIL, "我也是！", "ayi"),
 ("B04_D2a_妈妈", TAIL, "Apple，跟妈妈读。", "jianlai"),
 ("B05_D2b_爸爸", TAIL, "这张当瓦，正好。", "dangnian"),
 ("B06_D3a_妈妈", TAIL, "三、二、一——", "ayi"),
 ("B07_D3b_爸爸", TAIL, "他今天不见客。", "dangnian"),
 ("B08_D3b_年糕", TAIL, "不见！", "ayi"),
 ("B09_D4a_妈妈", TAIL, "你带十分钟，我躺一下。", "jianlai"),
 ("B10_D4b_年糕", TAIL, "驾！", "ayi"),
 ("B11_D4b_妈妈", TAIL, "……是让你带他，不是让他带你。", "jianlai"),
 ("B12_D5a_妈妈", TAIL, "睡觉……", "dangnian"),
 ("B13_D5b_年糕", TAIL, "妈妈，我跟你说……", "jianlai"),
 ("B14_C1_妈妈", BOOM, "五分钟，上车就走！", "baozha_gou"),
 ("B15_C2_年糕", TAIL, "我腿没电了。", "dangnian"),
 ("B16_C4_妈妈", BOOM, "他爸——！", "baozha_pa"),
 ("B17_C4_爸爸", NOTAIL, "最后一张……", "ayi"),
 ("B18_C6_爸爸", TAIL, "歇会儿再走吧。", "dangnian"),
]

def gen(bid, tdesc, text, ref, outpath):
    prompt = (BASE % text) + tdesc
    body = {"model": MODEL, "prompt": prompt, "size": "1536x1024",
            "response_format": "url", "watermark": False, "image": [uri(ref)]}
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
    for bid, tdesc, text, ref in BUBBLES:
        if only and bid not in only: continue
        outp = os.path.join(OUT, bid + ".jpg")
        if not only and os.path.exists(outp) and os.path.getsize(outp) > 20000:
            print(bid, "skip existing"); continue
        try:
            n = gen(bid, tdesc, text, ref, outp)
            print(bid, "OK", n, flush=True)
        except urllib.error.HTTPError as e:
            try:
                em = json.loads(e.read()).get("error", {})
                print(bid, "HTTP", e.code, em.get("code"), str(em.get("message"))[:160], flush=True)
            except Exception:
                print(bid, "HTTP", e.code, flush=True)
        except Exception as e:
            print(bid, "ERR", type(e).__name__, str(e)[:160], flush=True)
        time.sleep(2)
    print("DONE")

if __name__ == "__main__":
    main()
