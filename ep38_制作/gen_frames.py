#!/usr/bin/env python3
"""Generate EP38 frames via Seedream 5.5 (arkplan endpoint). Key read from file, never printed."""
import json, base64, urllib.request, urllib.error, os, sys
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"

def datauri(path):
    with open(path, "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()

REFS = {
    "mom36": datauri(f"{BASE}/refs_small/mom_ep36.jpg"),
    "mom37": datauri(f"{BASE}/refs_small/mom_ep37.jpg"),
    "d5c": datauri(f"{BASE}/refs_small/style_d5c.jpg"),
    "d5cok": datauri(f"{BASE}/refs_small/d5c_approved.jpg"),
    "src": datauri(f"{BASE}/refs_small/source_style.jpg"),
}

STYLE = ("中国家庭手绘漫画短视频静帧，参考图的画风：松散的铅笔和墨水线条，断线、有反复描摹的草稿感，"
         "干净柔和的淡水彩填色，不要脏污斑点，不要光滑绘本感，纯白背景、大量留白。"
         "人物定妆参考图：妈妈黑发丸子头、头上插一支红铅笔，表情漫画式夸张；四岁男孩年糕戴绿色毛线恐龙帽"
         "（只是帽子，帽子没有尾巴，绝不是恐龙连体衣），穿普通常服；爸爸普通短发。"
         "画面中不要出现任何文字、字母、气泡或水印。每个人两只手、手指正常。")
HOME = "三人穿日常家居服（长袖上衣和长裤），不是睡衣。"
MALL = "三人穿外出服并穿着鞋子：妈妈穿浅色外套，爸爸穿夹克，年糕穿外套和鞋。"
BED = "三人穿睡衣。"

SHOTS = {
"T00": (None, "纯白背景，黑色软头笔手写大字报，只有两行中文大字撑满画面：第一行「上辈子造了什么孽」黑色，第二行「罚我啃两块硬骨头」红色。字迹是手写毛笔软头笔风格，笔画粗。画面里没有人物、没有其他任何字、没有装饰。", []),
"D1a": (HOME, "略低机位客厅全景，地板占画面下半部分、刚拖过亮得反光。妈妈握着拖把站在地板正中，得意挑眉像守着展品。沙发上爸爸和年糕并排坐着，四个脚都缩在沙发上不敢落地，年糕抱着水杯，爸爸抱着一袋薯片。", ["d5c","mom36"]),
"D1b": (HOME, "和客厅拖地同一构图：地板上两条小路交叉，一串水脚印从沙发歪歪扭扭通向厨房，一串薯片屑从沙发撒到茶几。尽头处年糕踮着脚端着洒了一半的水杯，爸爸光脚踩在薯片屑上往厨房探头。妈妈的大头特写在画面右下角前景，占三分之一，面瘫无奈，手里还举着拖把。", ["d5cok","mom36"]),
"D2a": (HOME, "桌面特写加妈妈中近景：小桌上整齐排着一排画着水果图案的图画卡片（卡片上不要任何文字字母）。妈妈坐直身体，举起一张画着红苹果的卡片，认真期待。桌对面坐着年糕。后面爸爸也搬了个小板凳挤在年糕旁边，坐得笔直像个好学生。", ["d5c","mom37"]),
"D2b": (HOME, "同一张小桌，略推近，妈妈在前景：桌上卡片少了一半，年糕把图画卡片立起来搭成了一座小房子，爸爸正小心翼翼地把一张画苹果的卡片往小房子房顶上放，表情比年糕还专注。妈妈举卡片的手停在半空，笑容僵住，斜眼看着他们。", ["d5cok","mom37"]),
"D3a": (HOME, "手机屏中屏构图：一部竖幅大手机的屏幕占画面右侧三分之二，屏幕里年糕穿戴整齐坐在小凳子上端正乖巧。屏幕外只露出妈妈半张侧脸和举着手机的手，妈妈眼睛笑弯了。背景纯白简洁。", ["d5c","mom36"]),
"D3b": (HOME, "同样的手机屏中屏构图：屏幕里年糕双手死死捂住脸，只从指缝露出一双眼睛；爸爸从小凳子后面探出头，一脸严肃。屏幕外妈妈半张脸，嘴角还挂着笑，眼睛已经愣直了。", ["d5cok","mom36"]),
"D4a": (HOME, "客厅通向厨房的门口，纵深构图，妈妈在前景门口：妈妈一只手把年糕往爸爸面前送，自己转身伸了个大懒腰往厨房方向走，背影写着解脱。后景沙发上爸爸抬起一只手比出OK手势。", ["d5c","mom37"]),
"D4b": (HOME, "门框构图：妈妈从厨房门探出头来在前景，是大脸特写，手里端着一杯水，面瘫无奈。客厅后景里，爸爸四肢着地趴在地毯上当马，年糕骑在爸爸背上举着小手意气风发，爸爸累得伸出舌头。", ["d5cok","mom37"]),
"D5a": (BED, "卧室中景，墙上有一个大挂钟，指针指向晚上九点整（时针指9，分针指12）。妈妈坐在床边困得直点头、哈欠打到一半。床上爸爸和年糕精神抖擞面对面蹦跳，年糕举着一个枕头，爸爸也举着一个枕头。", ["d5c","mom36"]),
"D5b": (BED, "同一间卧室同机位，灯关了，只有小夜灯的暖暗微光，画面偏暗。妈妈刚躺下闭上眼睛一脸安详。左右两边，爸爸和年糕一人凑到妈妈一个耳朵边，小声说悄悄话的样子。", ["d5c","mom36"]),
"D5c": (BED, "同一间卧室略俯拍整张床，墙上挂钟指向晚上十点整（时针指10，分针指12）。爸爸和年糕四仰八叉睡死了，爸爸的胳膊压在妈妈肚子上，年糕的腿压在妈妈腿上；妈妈被夹在正中间，瞪着大眼睛直直看着天花板，眼下有淡淡青色，完全睡不着。", ["d5c","mom36"]),
"C1": (MALL, "商场通道中近景，通道纵深处是出口方向的亮光。妈妈一手拎满购物袋，一手抬起手腕看手表，皱着眉，脚步已经迈出去，一脸着急。", ["d5cok","mom36"]),
"C2": (MALL, "妈妈前景回头近景，后景是玩具店门口：年糕一屁股坐在地上，双手抱住店门口的柱子，脸鼓鼓的，死活不走。妈妈回头一愣。", ["d5cok","mom36"]),
"C3": (MALL, "略低机位侧面：妈妈弯腰拉着年糕的一只手，身体后仰、脚蹬着地、脸憋得通红在使劲；年糕抱着柱子，整个人被拉成一条斜线，纹丝不动。", ["d5c","mom37"]),
"C4": (MALL, "妈妈近景侧脸在前景，直起腰扭头大喊找人；远处后景是车展区，爸爸举着手机和一辆红色汽车模型自拍合影，还比着剪刀手，完全没听见。爸爸在画面里比较小。", ["d5cok","mom37"]),
"C5": (MALL, "正面近景，妈妈的脸占满画面中幅：妈妈一手还拉着年糕的手，一手扶着额头，头顶飘出一缕小小的魂（漫画式白色烟雾小卷），面瘫白眼。后景左边年糕还抱着柱子坐着，后景右边爸爸还在看汽车模型。", ["d5cok","mom36"]),
"C6": (MALL, "对镜头中景略俯拍，商场玩具店门口：爸爸在年糕另一边一屁股坐在地上，怀里抱着红色汽车模型，一脸走累了心满意足；年糕开心地拍手。妈妈坐在两人中间，购物袋搁在腿上，面无表情直视镜头，一脸认命。", ["d5cok","mom36"]),
}

def gen(shot):
    cloth, scene, refs = SHOTS[shot]
    out = f"{BASE}/frames/{shot}.jpg"
    if os.path.exists(out) and os.path.getsize(out) > 50000:
        return shot, "skip-exists"
    prompt = STYLE + (cloth or "") + scene
    payload = {"model": MODEL, "prompt": prompt, "size": "1440x2560",
               "response_format": "url", "watermark": False}
    imgs = [REFS[r] for r in refs]
    if imgs:
        payload["image"] = imgs
    body = json.dumps(payload).encode()
    req = urllib.request.Request(URL, data=body, headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.loads(r.read())
        url = (data.get("data") or [{}])[0].get("url")
        if not url:
            return shot, "no-url:" + json.dumps(data)[:200]
        img = urllib.request.urlopen(url, timeout=180).read()
        open(out, "wb").write(img)
        return shot, f"ok {len(img)}"
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()); em = err.get("error", {})
            return shot, f"HTTP{e.code} {em.get('code')} {str(em.get('message'))[:150]}"
        except Exception:
            return shot, f"HTTP{e.code}"
    except Exception as e:
        return shot, f"ERR {type(e).__name__} {str(e)[:150]}"

if __name__ == "__main__":
    targets = sys.argv[1:] or list(SHOTS.keys())
    with ThreadPoolExecutor(max_workers=3) as ex:
        for shot, res in ex.map(gen, targets):
            print(shot, res, flush=True)
