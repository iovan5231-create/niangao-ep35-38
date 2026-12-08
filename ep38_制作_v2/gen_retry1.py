#!/usr/bin/env python3
# EP38 v2 retry round 1: D4a (duplicate mom), C2 (dad present/slippers), C3 (dad pulling), C6 (figures too small).
import base64, json, os, subprocess, sys, time, urllib.request, urllib.error
from PIL import Image
KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
REFDIR = "/tmp/ep38v2refs"
OUT = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/frames/attempts")
os.makedirs(OUT, exist_ok=True)
def uri(name):
    with open(os.path.join(REFDIR, name + ".jpg"), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
def download(url, outpath):
    tmp = outpath + ".part"
    for attempt in range(6):
        subprocess.run(["curl", "-sL", "--retry", "3", "-C", "-", "-o", tmp, url], capture_output=True)
        try:
            im = Image.open(tmp); im.verify()
            os.replace(tmp, outpath); return os.path.getsize(outpath)
        except Exception:
            if attempt == 5: raise RuntimeError("download failed")
            time.sleep(3)
STYLE = ("手绘漫画：松散的铅笔与墨水线条，线条有草稿感和断线、不完全闭合；淡水彩干净柔和填色，颜色不脏、没有斑点污渍；"
         "纯白背景、大量留白，像家庭日常漫画日记。人物必须与参考图是同一个人：同样的脸型、发型、五官和服装。画面里不要任何文字、不要对话气泡、不要水印。")
PROP = ("三人身高比例严格固定：爸爸最高；妈妈身高约为爸爸的0.88，头顶到爸爸眉毛附近；年糕身高约为爸爸的0.52，头顶只到爸爸腰部，年糕头大、头身比约1:2.6。")
HOME = ("服装固定：爸爸穿灰色针织毛衣（露出白衬衫领）＋深灰色长裤＋灰色拖鞋；妈妈穿米色高领毛衣＋米白色长裤＋灰色拖鞋，"
        "黑发丸子头，头上只插一支红色铅笔（全画只有这一支）；年糕戴绿色毛线恐龙帽（只是帽子，不是连体衣、没有尾巴），穿奶油色针织背心＋蓝格子衬衫＋深色长裤＋白色小鞋。")
MALL = ("服装固定：爸爸穿灰色针织毛衣（露出白衬衫领）＋深灰色长裤＋深色鞋；妈妈穿驼色长大衣＋灰色高领＋米白色长裤＋鞋，"
        "黑发丸子头，头上只插一支红色铅笔（全画只有这一支）；年糕戴绿色毛线恐龙帽（只是帽子，不是连体衣、没有尾巴），穿奶油色针织背心＋蓝格子衬衫＋深色长裤＋白色小鞋。")
JOBS = [
 ("D4a_r1", HOME, ["family","dad","kid","line"],
  "客厅到厨房门口的纵深构图。画面里只有三个人：一位妈妈、一个爸爸、一个孩子，绝对不要出现重复的人物、不要出现第二个妈妈。"
  "妈妈刚把年糕送到沙发前的爸爸面前，此刻正转身往厨房门口走，边走边伸了一个大懒腰，一脸解脱（转身和伸懒腰是同一个妈妈的一个连贯动作）。"
  "年糕站在沙发前。爸爸坐在沙发上抬手比了个OK手势，腿上搭着一条毯子。茶几上爸爸的手机亮着彩色游戏界面（只有彩色方块、不要文字），一只电视遥控器卡在沙发缝里。"+PROP),
 ("C2_r1", MALL, ["family","mom_deadpan","kid","line"],
  "画面里只有妈妈和年糕两个人，爸爸不出现。妈妈在前景回头近景，面瘫无奈（照参考的面瘫表情）。后景玩具店门口，年糕一屁股坐在地上，双手抱住一个装着红色玩具车模型的玻璃展柜不肯走，鼓着脸。"
  "年糕的两条腿向前伸直坐在地上，脚上的白鞋穿反了：左脚穿着右脚的鞋、右脚穿着左脚的鞋，两只鞋左右互换、鞋头别扭，要明显看得出来。"+PROP),
 ("C3_r1", MALL, ["family","kid","line"],
  "画面里只有妈妈和年糕两个人，爸爸不出现。略低机位侧面：妈妈一手拎着一个鞋盒、一手拉着年糕的一只胳膊，身体后仰、脚蹬着地、脸憋得通红；"
  "年糕整个人往后坠，身体被拉成一条斜线像拔河一样，脚跟蹬着地就是不走，他的白鞋还是左右穿反的。"+PROP),
 ("C6_r1", MALL, ["family","mom_deadpan","kid","line"],
  "对着镜头的商场近景，略俯拍：三个人并排坐在地上，人物画得很大，占满画面下方三分之二，三个人的头顶都接近画面中线高度。"
  "中间是妈妈，购物袋搁在腿上，面无表情直视镜头（面瘫脸，照参考表情）；一侧爸爸抱着一辆红色玩具车模型坐在地上，一脸心满意足；另一侧年糕开心地拍手，他的白鞋还是左右穿反的。"+PROP),
]
def main():
    only = sys.argv[1:] or None
    for jid, outfit, refs, scene in JOBS:
        if only and jid not in only: continue
        prompt = STYLE + outfit + scene + "竖版构图。"
        body = {"model": MODEL, "prompt": prompt, "size": "1440x2560", "response_format": "url", "watermark": False,
                "image": [uri(r) for r in refs]}
        req = urllib.request.Request(URL, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.loads(r.read())
            items = data.get("data") or []
            n = download(items[0]["url"], os.path.join(OUT, jid + ".jpg"))
            print(jid, "OK", n, flush=True)
        except Exception as e:
            print(jid, "ERR", type(e).__name__, str(e)[:150], flush=True)
        time.sleep(2)
    print("DONE")
if __name__ == "__main__":
    main()
