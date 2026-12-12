import sys; sys.path.insert(0,'/home/claude/xmpics')
from faces import CH, P
from PIL import Image, ImageFilter, ImageDraw
import numpy as np
from collections import deque
def cutout(im):
    a=np.array(im.convert("RGB")).astype(int); h,w,_=a.shape
    bg=(a.min(axis=2)>=232)
    seen=np.zeros((h,w),bool); dq=deque()
    for x in range(w):
        for y in (0,h-1):
            if bg[y,x] and not seen[y,x]: seen[y,x]=True; dq.append((y,x))
    for y in range(h):
        for x in (0,w-1):
            if bg[y,x] and not seen[y,x]: seen[y,x]=True; dq.append((y,x))
    while dq:
        y,x=dq.popleft()
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<h and 0<=nx<w and not seen[ny,nx] and bg[ny,nx]: seen[ny,nx]=True; dq.append((ny,nx))
    m=Image.fromarray((~seen*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    out=im.convert("RGBA"); out.putalpha(m); return out
for k,(f,(cx,cy,s),(x0,y0,x1,y1)) in CH.items():
    base=Image.open(P+f).convert("RGB")
    frames={0:base}
    for n,name in ((1,"half"),(2,"open")):
        ed=Image.open(f"faces/{k}_{name}.png").resize((s,s),Image.LANCZOS)
        fr=base.copy(); mg=14
        box=(x0-mg,y0-mg,x1+mg,y1+mg)
        patch=ed.crop((box[0]-cx,box[1]-cy,box[2]-cx,box[3]-cy))
        mask=Image.new("L",patch.size,0); ImageDraw.Draw(mask).rectangle((6,6,patch.width-6,patch.height-6),fill=255); mask=mask.filter(ImageFilter.GaussianBlur(5))
        fr.paste(patch,(box[0],box[1]),mask); frames[n]=fr
    px=int(round(1024*108/s))      # 2x density: head+shoulders stays 54 css px wide
    for n,fr in frames.items():
        cutout(fr).resize((px,px),Image.LANCZOS).save(f"faces/out/body_{k}_{n}.webp",quality=84,method=6)
    print(k,px)
