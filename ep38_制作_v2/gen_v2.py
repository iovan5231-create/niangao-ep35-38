#!/usr/bin/env python3
# EP38 v2 scene frame generation via Seedream 5.5 (arkplan). Key read from file at runtime, never printed/stored.
import base64, json, os, sys, time, urllib.request, urllib.error

KEY = open(os.path.expanduser("~/workspace/user/files/arkplan_key.txt")).read().strip()
URL = "https://ark.cn-beijing.volces.com/api/plan/v3/images/generations"
MODEL = "doubao-seedream-5-5-261028"
REFDIR = "/tmp/ep38v2refs"
OUT = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/frames")
OUTV = os.path.expanduser("~/workspace/niangao-ep35-38/ep38_制作_v2/frames_var")
os.makedirs(OUT, exist_ok=True); os.makedirs(OUTV, exist_ok=True)

def uri(name):
    with open(os.path.join(REFDIR, name + ".jpg"), "rb") as f:
        return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()

STYLE = ("手绘漫画：松散的铅笔与墨水线条，线条有草稿感和断线、不完全闭合；淡水彩干净柔和填色，颜色不脏、没有斑点污渍；"
         "纯白背景、大量留白，像家庭日常漫画日记。人物必须与参考图是同一个人：同样的脸型、发型、五官和服装，不要换脸、不要美化成绘本风。"
         "画面里不要任何文字、不要对话气泡、不要水印。")
PROP = ("三人身高比例严格固定：爸爸最高；妈妈身高约为爸爸的0.88，头顶到爸爸眉毛附近；年糕身高约为爸爸的0.52，头顶只到爸爸腰部，"
        "年糕头大、头身比约1:2.6。人物在画面中的大小只由景别决定，不许忽大忽小。")
HOME = ("服装固定：爸爸穿灰色针织毛衣（露出白衬衫领）＋深灰色长裤＋灰色拖鞋；妈妈穿米色高领毛衣＋米白色长裤＋灰色拖鞋，"
        "黑发丸子头，头上只插一支红色铅笔（全画只有这一支）；年糕戴绿色毛线恐龙帽（只是帽子，不是连体衣、没有尾巴），"
        "穿奶油色针织背心＋蓝格子衬衫＋深色长裤＋白色小鞋。")
MALL = ("服装固定：爸爸穿灰色针织毛衣（露出白衬衫领）＋深灰色长裤＋深色鞋；妈妈穿驼色长大衣＋灰色高领＋米白色长裤＋鞋，"
        "黑发丸子头，头上只插一支红色铅笔（全画只有这一支）；年糕戴绿色毛线恐龙帽（只是帽子，不是连体衣、没有尾巴），"
        "穿奶油色针织背心＋蓝格子衬衫＋深色长裤＋白色小鞋。")
PAJ = ("服装固定：三人都穿睡衣——妈妈浅蓝色睡衣、黑发丸子头上只插一支红色铅笔（全画只有这一支）；爸爸灰色睡衣；"
       "年糕穿素色浅色睡衣，但头上仍然戴着绿色毛线恐龙帽（只是帽子，没有尾巴）。")

SHOTS = [
 # id, outfit, refs, scene
 ("D1a", HOME, ["family","dad","kid","line"],
  "略低机位客厅全景，木地板占画面下半幅、刚拖过亮得反光。妈妈握着拖把站在地板边上的干区，穿着白袜子踮着脚，得意地挑眉，像守着刚擦好的展品；旁边放着一个拖把桶。"
  "沙发上爸爸和年糕并排坐着，两个人的脚都缩在沙发上不敢落地：年糕抱着水杯，爸爸抱着一袋薯片。茶几上放着一个儿童吸管杯。"+PROP),
 ("D1b", HOME, ["family","mom_deadpan","kid","line"],
  "与上一镜同一个客厅、同机位。妈妈的大头在画面右下前景占三分之一，面瘫脸（半垂眼、嘴角下撇，照参考的面瘫表情），手里还举着拖把。"
  "地板上两条小路：一串湿脚印从画面左侧卫生间方向一路延伸过来；薯片屑从沙发缝一路掉到茶几边。爸爸在后景端着一杯冒热气的水小心走着；"
  "年糕踮着脚尖走路，他的一只儿童吸管杯倒在地上，水流成一条细线。"+PROP),
 ("D2a", HOME, ["family","kid","line"],
  "桌面特写加妈妈中近景：小茶几上摊了半张桌面的英语早教卡片，旁边放着卡片盒。妈妈坐得笔直，举起一张画着红色苹果图案的卡片（卡面上只有苹果图画、没有任何字母文字），一脸认真地教。"
  "年糕坐在对面看着卡。后景里爸爸也搬了个小板凳挤在年糕旁边，坐得笔直、一脸好学生表情。"+PROP),
 ("D2b", HOME, ["family","mom_deadpan","kid","line"],
  "同机位略推近，妈妈在前景。茶几上的卡片少了一半：年糕把卡片立起来搭成一座小房子，还嘴里叼着一张卡片；爸爸正用一小段透明胶带把一张卡片粘到小房子的房顶上，表情比年糕还认真专注。"
  "妈妈举卡片的手停在半空，手里还攥着下一张要教的卡，笑容僵住、斜眼看着他们。"+PROP),
 ("D3a", HOME, ["family","kid","line"],
  "手机屏中屏构图：一部竖着的手机屏幕框占画面右侧三分之二，屏幕里是年糕穿戴整齐、端端正正坐在小凳子上难得配合的样子，年糕脸上粘着一粒白米饭。"
  "屏幕外只露出妈妈半张侧脸和她举着手机的手，妈妈眼睛笑弯了。妈妈身侧的包拉链开着，露出里面的尿不湿和一包湿巾。手机屏幕上不要任何文字图标。"),
 ("D3b", HOME, ["family","mom_deadpan","kid","line"],
  "同上一镜的手机屏中屏构图：手机屏幕里是连拍拍糊了的年糕残影（一团开心的模糊影子），屏幕角落有一条相册小图缩略图条（小方格图片、不要文字）。"
  "而年糕本人把脸直接贴到手机镜头前，画面前景只剩他戴着绿毛线恐龙帽的一张大头，鼻子快碰到镜头。屏幕外妈妈的笑僵住了。"),
 ("D4a", HOME, ["family","dad","kid","line"],
  "客厅到厨房门口的纵深构图：妈妈在前景门口把年糕往爸爸面前一送，自己转身伸了个大懒腰，一脸解脱。爸爸坐在沙发上抬手比了个OK手势。"
  "沙发上搭着爸爸的一条毯子，茶几上爸爸的手机亮着彩色游戏界面（只有彩色方块画面、不要文字），一只电视遥控器卡在沙发缝里。"+PROP),
 ("D4b", HOME, ["family","mom_deadpan","kid","line"],
  "门框构图：妈妈从厨房门框探出头来，在前景是大脸，面瘫表情，手里端着一盘水果。后景客厅里，爸爸四肢着地趴在地毯上当马，一脸生无可恋；"
  "年糕骑在爸爸背上，一只手把电视遥控器当缰绳高高举起，意气风发。"+PROP),
 ("D5a", PAJ, ["family","line"],
  "卧室中景，暖黄的床头小夜灯亮着。妈妈坐在床边困得直点头、哈欠打到一半，手里拿着手机，手机屏幕上只有简单的数字时钟显示21:00。"
  "床上爸爸和年糕面对面蹦得正欢，两个人都举着枕头，被子有一半拖到了地上。"+PROP),
 ("D5b", PAJ, ["family","line"],
  "同一间卧室，灯关了，只有床头小夜灯一点暖暗的光，画面偏暗。妈妈躺在床上刚闭上眼睛一脸安详；年糕趴在妈妈耳边凑得很近，爸爸在另一边也凑近妈妈耳朵，"
  "父子俩都是一脸要讲秘密的兴奋表情。"),
 ("D5c", PAJ, ["family","line"],
  "同一间卧室，轻微俯拍整张床，还是只有小夜灯的暗光。爸爸四仰八叉睡死，头顶飘着呼噜的Z字符号；年糕也睡死了，一条腿搭在妈妈肚子上；"
  "妈妈被夹在正中间，瞪着眼睛直直看着天花板，眼下有淡淡青色，一脸生无可恋。床头柜上手机屏幕显示数字时钟22:00。"),
 ("C1", MALL, ["family","mom_full","kid","line"],
  "商场通道中近景，纵深处是出口方向的亮光。妈妈一手拎满购物袋、另一只手里提着一个刚给年糕买的鞋盒，抬起手腕看表，脚步已经迈出去，一脸着急、嘴巴闭着表情坚决。"
  "旁边玩具店的玻璃橱窗里摆着玩具车，橱窗上贴着小小的价签牌（牌子上的字模糊不可读）；年糕两只手扒着橱窗玻璃往里看。"+PROP),
 ("C2", MALL, ["family","mom_deadpan","kid","line"],
  "妈妈在前景回头近景，面瘫无奈；后景玩具店门口，年糕一屁股坐在地上，双手抱着装着玩具车模型的玻璃展柜不肯走，鼓着脸。特别注意：年糕的鞋穿反了——左脚的鞋穿在右脚上、右脚的鞋穿在左脚上，两只鞋左右互换，要看得出来。"+PROP),
 ("C3", MALL, ["family","kid","line"],
  "略低机位侧面：妈妈一手拎着鞋盒、一手拉着年糕的一只胳膊，身体后仰、脚蹬着地、脸憋得通红；年糕整个人往后坠，身体被拉成一条斜线像拔河一样，脚跟蹬着地就是不走，鞋还是左右穿反的。"+PROP),
 ("C4", MALL, ["family","mom_deadpan","kid","line"],
  "妈妈近景侧脸在前景，扭头张嘴大喊。地面上年糕躺在地上蹬腿耍赖，一只鞋掉在旁边，另一只脚还穿着穿反的鞋。背景里只画一两个路人的模糊背影走过，不要画清脸。"+PROP),
 ("C5", MALL, ["family","dad","line"],
  "爸爸蹲在玩具店的玻璃展柜前，举着手机给柜里的红色玩具车模型拍照，眼睛发亮、一脸着迷，完全忘了别的事。展柜里车模摆了几排，玻璃有淡淡反光。爸爸穿灰色针织毛衣露白衬衫领、深灰裤、深色鞋。"),
 ("C6", MALL, ["family","mom_deadpan","kid","line"],
  "对着镜头的商场中景，略俯拍，三个人并排坐在地上，人物放大、占画面下方三分之二。中间是妈妈，购物袋搁在腿上，面无表情直视镜头（面瘫脸，照参考表情）；"
  "一侧爸爸抱着一辆红色玩具车模型坐在地上，一脸心满意足；另一侧年糕开心地拍手，他的鞋还是左右穿反的。"+PROP),
]

VARIANTS = [
 ("D1b_var", "D1b", "只改变年糕的姿势：年糕换成另一只脚踮脚尖、身体微微前倾的第二姿势；其余人物、构图、服装、地板上的湿脚印和薯片屑完全不变。"),
 ("D5b_var", "D5b", "只改变年糕的动作：年糕扭头看向爸爸、咧嘴笑；妈妈和爸爸的位置姿势、灯光、构图完全不变。"),
 ("C3_var", "C3", "只改变年糕后坠的幅度：年糕整个人往后坠得更深、斜线角度更大、脚跟蹬得更用力；妈妈拉他的姿势、构图、服装完全不变。"),
 ("C4_var", "C4", "只改变年糕蹬腿的动作：年糕换成另一条腿抬起来蹬；妈妈的姿势表情、掉在旁边的鞋、构图完全不变。"),
 ("C1_var", "C1", "只改变妈妈的口型：妈妈张大嘴正在喊话的口型；其余人物、构图、服装、橱窗和鞋盒完全不变。"),
]


def download(url, outpath):
    import subprocess
    tmp = outpath + ".part"
    for attempt in range(6):
        subprocess.run(["curl","-sL","--retry","3","-C","-","-o",tmp,url], capture_output=True)
        try:
            from PIL import Image
            im = Image.open(tmp); im.verify()
            os.replace(tmp, outpath)
            return os.path.getsize(outpath)
        except Exception:
            if attempt == 5:
                raise RuntimeError("download failed after retries")
            time.sleep(3)
    raise RuntimeError("unreachable")

def gen(prompt, refs, outpath):
    body = {"model": MODEL, "prompt": prompt, "size": "1440x2560",
            "response_format": "url", "watermark": False,
            "image": [uri(r) for r in refs]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = json.loads(r.read())
    items = data.get("data") or []
    if not items or not items[0].get("url"):
        raise RuntimeError("no image url: " + json.dumps(data)[:300])
    return download(items[0]["url"], outpath)

def main():
    only = sys.argv[1:] or None
    log = []
    for sid, outfit, refs, scene in SHOTS:
        if only and sid not in only: continue
        outp = os.path.join(OUT, sid + ".jpg")
        if os.path.exists(outp) and os.path.getsize(outp) > 50000:
            print(sid, "skip existing"); continue
        prompt = STYLE + outfit + scene + "竖版构图。"
        try:
            n = gen(prompt, refs, outp)
            print(sid, "OK", n); log.append((sid, "ok"))
        except urllib.error.HTTPError as e:
            try:
                em = json.loads(e.read()).get("error", {})
                print(sid, "HTTP", e.code, em.get("code"), str(em.get("message"))[:160])
            except Exception:
                print(sid, "HTTP", e.code)
            log.append((sid, "http_error"))
        except Exception as e:
            print(sid, "ERR", type(e).__name__, str(e)[:160]); log.append((sid, "error"))
        time.sleep(2)
    for vid, base, change in VARIANTS:
        if only and vid not in only: continue
        basep = os.path.join(OUT, base + ".jpg")
        outp = os.path.join(OUTV, vid + ".jpg")
        if os.path.exists(outp) and os.path.getsize(outp) > 50000:
            print(vid, "skip existing"); continue
        if not os.path.exists(basep):
            print(vid, "base missing"); continue
        # variant: use the finished main frame itself as the reference image
        with open(basep, "rb") as f:
            b64 = "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
        body = {"model": MODEL,
                "prompt": "这是一张手绘水彩漫画。保持与参考图完全相同的构图、相同的人物长相、发型、服装、颜色和手绘线条风格。" + change + "画面里不要任何文字、不要对话气泡、不要水印。",
                "size": "1440x2560", "response_format": "url", "watermark": False, "image": [b64]}
        req = urllib.request.Request(URL, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.loads(r.read())
            items = data.get("data") or []
            n = download(items[0]["url"], outp)
            print(vid, "OK", n)
        except urllib.error.HTTPError as e:
            try:
                em = json.loads(e.read()).get("error", {})
                print(vid, "HTTP", e.code, em.get("code"), str(em.get("message"))[:160])
            except Exception:
                print(vid, "HTTP", e.code)
        except Exception as e:
            print(vid, "ERR", type(e).__name__, str(e)[:160])
        time.sleep(2)
    print("DONE")

if __name__ == "__main__":
    main()
