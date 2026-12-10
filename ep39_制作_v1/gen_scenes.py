#!/usr/bin/env python3
"""EP39 scene generation via Seedream 5.5 (arkplan). Anchors = EP35-37 final frames.
Key from file, never printed. Usage: gen_scenes.py S1 [S2 ...]"""
import json, urllib.request, urllib.error, os, base64, sys

BASE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
POOL = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v6/refs_原作帧池/")
MOM = POOL + "ep37_20.png"      # 妈妈居家特写（米色高领、丸子头红铅笔）
MOM_BODY = POOL + "ep37_02.png"  # 妈妈居家全身/跪姿
KID = POOL + "ep37_09.png"      # 年糕特写（蓝卫衣、绿恐龙帽）
KID_BODY = POOL + "ep37_14.png"  # 年糕全身（蓝卫衣蹲姿）

STYLE = ("画风严格照参考图：松散的手绘草稿线条、断线，干净柔和的淡水彩填色，"
         "背景纯白大留白、极简：除画面内容点名的家具道具外，不要添加柜子、地毯、绿植、挂画、窗帘等多余陈设。"
         "竖版构图。画面里不要有任何文字、字幕、气泡。")
MOM_LOCK = ("妈妈：30岁左右，黑发丸子头、头上只插一根红色铅笔，穿米色高领毛衣和奶白色长裤，"
            "圆脸、表情生动。")
KID_LOCK = ("年糕：4岁男孩，是爸爸脸的缩小版（同款眉眼、眼距、鼻子嘴巴），戴绿色恐龙针织帽"
            "（帽子没有尾巴），穿蓝色连帽卫衣，个子矮、头大身子小。")

SHOTS = {
    "S1": ([MOM_BODY, KID_BODY],
           "客厅全景，只留一张沙发。妈妈端着一只水杯正转身往画面外走（侧背影，不回头、"
           "看不到正脸），神情放松、岁月静好，绝对不要惊讶、不要受惊的表情；4岁小男孩独自坐在小板凳上"
           "低头看一本绘本，眉头舒展、表情专注平静、不皱眉，安安静静。地上干干净净。"),
    "S2": ([MOM_BODY, KID_BODY],
           "和上一张几乎相同的客厅机位：妈妈端着水杯僵在门口，震惊地看着屋里——"
           "地板上撒满了白色面粉，一路小脚印，小男孩满脸满身白面粉、只露出眼睛，"
           "抬头看着妈妈，一脸无辜。"),
    "S3": ([MOM_BODY],
           "阳台一角，妈妈侧背影正在晾衣架上挂一件小衣服，阳光很好，神情放松惬意，岁月静好。"),
    "S4": ([KID],
           "梳妆台近景：4岁小男孩满嘴满脸都是红色口红印，旁边的镜子上有一个小小的红色手印，"
           "台面上一支红色口红断成了两截；他嘴里还含着一颗棒棒糖，表情镇定地看着前方。"),
    "S5": ([MOM],
           "厨房近景：妈妈低头在水槽边洗碗，侧脸带着一点笑意，神情放松——难得清静。"),
    "S6": ([KID_BODY, MOM],
           "客厅中景：4岁小男孩的绿色恐龙帽往后推、露出额前刘海，刘海齐齐缺了一大块、缺口必须清晰可见，"
           "地上落着一小撮剪下来的头发，他手里还攥着一把儿童安全剪刀，表情若无其事；"
           "画面前景虚化里只有妈妈端着一只空碗停在半空的手，碗里不要面条、不要任何食物。"),
    "S7": ([MOM],
           "妈妈侧脸特写：她坐在沙发上拿着手机贴在耳边打电话，说着说着停住了，"
           "表情从放松变得警觉——眉毛抬起、眼睛睁大，像是突然意识到家里太安静了。"),
    "S8": ([MOM],
           "第一视角：一只女人的手正推开一扇房门，门只开了一条缝，门缝里露出白花花的一片"
           "（像是白色的膏体抹得到处都是），只看到这一角，看不到全貌，悬念感。"),
    "S9": ([KID],
           "房间全景：4岁小男孩满脸满手都是白色面霜、像敷了一张面膜，脚上也抹了白面霜，"
           "旁边倒着一个空了的面霜罐子，他正把沾满面霜的小手往沙发上擦。"),
    "S10": ([KID, MOM],
            "近景：4岁小男孩满脸面霜、正在哭（先哭为敬的委屈脸），画面前景是妈妈的大脸特写——"
            "面无表情、半垂着眼、嘴角下撇，一张心疼钱的面瘫脸。"),
}

def gen(name):
    refs, scene = SHOTS[name]
    imgs = []
    for r in refs:
        mime = "image/png"
        imgs.append(f"data:{mime};base64," + base64.b64encode(open(r, "rb").read()).decode())
    locks = ""
    if any("ep37_20" in r or "ep37_02" in r for r in refs):
        locks += MOM_LOCK
    if any("ep37_09" in r or "ep37_14" in r for r in refs):
        locks += KID_LOCK
    prompt = STYLE + locks + "画面内容：" + scene
    payload = {"model": MODEL, "prompt": prompt, "image": imgs,
               "size": "1440x2560", "response_format": "url", "watermark": False}
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer " + KEY})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()); em = err.get("error", {})
            print(name, f"HTTP{e.code} {em.get('code')} {str(em.get('message'))[:200]}")
        except Exception:
            print(name, f"HTTP{e.code}")
        return False
    url = (data.get("data") or [{}])[0].get("url")
    if not url:
        print(name, "no-url:", json.dumps(data)[:200]); return False
    img = urllib.request.urlopen(url, timeout=180).read()
    outdir = BASE + "/scenes"
    os.makedirs(outdir, exist_ok=True)
    out = f"{outdir}/EP39_{name}.jpg"
    open(out, "wb").write(img)
    print(name, "ok", len(img), out)
    return True

if __name__ == "__main__":
    for n in sys.argv[1:]:
        gen(n)
