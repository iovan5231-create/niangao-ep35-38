from PIL import Image
import numpy as np, os
W,H=1080,1920
scenes={
1:"media-generation-ep40-s1-v1-0-f66db77f-1261-493b-b5b5-5d207ffcb8b7.webp",
2:"media-generation-ep40-s2-v5-0-0fc66c93-3196-471b-9a4c-8e020d38fefa.webp",
3:"media-generation-ep40-s3-v1-0-5a68208e-e3b4-4fc7-a604-1cbc3b31e648.webp",
4:"media-generation-ep40-s4-v5-0-7d96c266-c802-4bf1-ae75-3f6bb41987db.webp",
5:"media-generation-ep40-s5-v1-0-6f2ced71-881c-4ddb-ba77-33547069bb2b.webp",
6:"media-generation-ep40-s6-v1-0-5859dfed-cbbf-420c-af03-fcaa3d2764da.webp",
7:"media-generation-ep40-s7-v1-0-02205e68-b750-4ae4-b092-7cb9fb3265e0.webp",
8:"media-generation-ep40-s8-v1-0-1f74bdef-f1f5-4b9d-92a6-2a793d1d3cad.webp",
9:"media-generation-ep40-s9-v1-0-46860cf1-4c20-407b-9cf1-d7acce24ced2.webp",
10:"media-generation-ep40-s10-v1-0-00762767-84d8-495c-840b-1c3405cb528c.webp",
11:"media-generation-ep40-s11-v4-0-1aa7c10e-5921-4db8-9bc4-175335cf2e95.webp",
12:"media-generation-ep40-s12-v6-0-85a4a83d-4892-4e13-89c2-4e34fc2af1b6.webp",
13:"media-generation-ep40-s13-v2-0-bc789cb5-9c54-459d-a9e1-21de67f0f2ec.webp",
14:"media-generation-ep40-s14-v2-0-7571dfbc-6dbf-4be6-9cd4-25c8424a9c0d.webp",
15:"media-generation-ep40-s15-v1-0-964dfc8e-989e-4a04-acc8-857eab942562.webp"}
boxes={1:(75,610,595,790),8:(375,795,1040,915),4:(95,945,655,1125),11:(680,995,985,1180),
7:(75,1160,560,1345),15:(600,1235,1025,1445),10:(55,1430,595,1635),13:(590,1550,1020,1735)}
v2=Image.open("text/EP40_文字页_LibTV_v2.png"); v1=Image.open("text/EP40_文字页_LibTV_v1.png")
def alpha(im):
    a=np.array(im.convert("RGB")).astype(np.int16)
    lum=a.min(axis=2)
    al=np.clip((245-lum)*3,0,255).astype(np.uint8)
    out=np.dstack([a.astype(np.uint8),al])
    return Image.fromarray(out,"RGBA")
def fit(im):
    im=im.convert("RGB"); s=max(W/im.width,H/im.height)
    im=im.resize((int(im.width*s),int(im.height*s)))
    x=(im.width-W)//2; y=(im.height-H)//2
    return im.crop((x,y,x+W,y+H)).convert("RGBA")
circles=alpha(v1.crop((590,725,735,805)))
os.makedirs("animatic/frames_v2",exist_ok=True)
# title frames
for name,crop,ypos in [("title1",v1.crop((60,100,1090,400)),520),("title2",v1.crop((60,395,1005,600)),760)]:
    fr=Image.new("RGBA",(W,H),(255,255,255,255))
    c=alpha(crop); c=c.resize((980,int(c.height*980/c.width)))
    fr.alpha_composite(c,((W-980)//2,ypos)); fr.convert("RGB").save(f"animatic/frames_v2/{name}.jpg",quality=92)
for i,f in scenes.items():
    base=fit(Image.open("scenes/"+f))
    base.convert("RGB").save(f"animatic/frames_v2/S{i}.jpg",quality=92)
    if i in boxes:
        fr=base.copy(); b=alpha(v2.crop(boxes[i]))
        bw=820 if i==8 else 700
        b=b.resize((bw,int(b.height*bw/b.width)))
        x=(W-bw)//2; y=90
        fr.alpha_composite(b,(x,y))
        if i in (1,4,7,10,13):  # 心声小圆圈
            c=circles.resize((170,int(circles.height*170/circles.width)))
            fr.alpha_composite(c,(min(x+bw-10,W-180),y+b.height-70))
        fr.convert("RGB").save(f"animatic/frames_v2/S{i}b.jpg",quality=92)
print("frames done")
