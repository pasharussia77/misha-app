import sys,os,json,base64,io,uuid,urllib.request
from PIL import Image, ImageDraw
KEY=os.environ['OAI']
P="/home/claude/portraits/Christmas_portraits/"
CH={ # crop x,y,size ; mouth box x0,y0,x1,y1 (original coords)
 "yeva":("Yeva_final.png",(250,20,520),(483,393,603,463)),
 "sasha":("Sasha_final.png",(250,10,520),(465,408,590,462)),
 "tikhon":("Tikhon_final.png",(270,10,470),(462,350,578,404)),
 "dedushka":("Grandpa_final.png",(220,10,540),(415,262,585,345)),
 "babushka":("Grandma_final.png",(240,10,500),(468,328,592,388)),
}
FR={"half":"slightly open, as if saying a short word: lips parted a little, a hint of the upper teeth, still gently smiling",
    "open":"open wide as if saying 'ah' or 'oh': clearly open mouth showing the dark inside of the mouth and a little of the tongue, a friendly speaking expression"}
if os.environ.get("SOFT"):
    FR={"half":"barely parted, a thin gap between the lips with a hint of teeth, still gently smiling",
        "open":"moderately open, a SMALL rounded opening about half the width of the smile, a little dark inside and a hint of tongue, calm speaking expression, not a shout, not wide"}
def prep(k):
    f,(cx,cy,s),(x0,y0,x1,y1)=CH[k]
    im=Image.open(P+f).convert("RGB").crop((cx,cy,cx+s,cy+s)).resize((1024,1024),Image.LANCZOS)
    sc=1024/s; box=[int((x0-cx)*sc),int((y0-cy)*sc),int((x1-cx)*sc),int((y1-cy)*sc)]
    m=Image.new("RGBA",(1024,1024),(0,0,0,255)); ImageDraw.Draw(m).rectangle(box,fill=(0,0,0,0))
    return im,m
def edit(im,m,prompt):
    b=uuid.uuid4().hex; parts=[]
    def add(name,val,fn=None,ct=None):
        h=f'--{b}\r\nContent-Disposition: form-data; name="{name}"'+(f'; filename="{fn}"' if fn else '')+'\r\n'+(f'Content-Type: {ct}\r\n' if ct else '')+'\r\n'
        parts.append(h.encode()+(val if isinstance(val,bytes) else val.encode())+b'\r\n')
    bi=io.BytesIO(); im.save(bi,"PNG"); bm=io.BytesIO(); m.save(bm,"PNG")
    add("model","gpt-image-2" if os.environ.get("MODEL") is None else os.environ["MODEL"]); add("prompt",prompt); add("size","1024x1024"); add("quality","low"); add("n","1")
    add("image",bi.getvalue(),"i.png","image/png"); add("mask",bm.getvalue(),"m.png","image/png")
    parts.append(f'--{b}--\r\n'.encode())
    rq=urllib.request.Request("https://api.openai.com/v1/images/edits",data=b''.join(parts),headers={"Authorization":"Bearer "+KEY,"Content-Type":"multipart/form-data; boundary="+b})
    d=json.load(urllib.request.urlopen(rq,timeout=240)); return Image.open(io.BytesIO(base64.b64decode(d["data"][0]["b64_json"]))).convert("RGB")
if __name__=="__main__":
    ks=sys.argv[1].split(","); fr=sys.argv[2].split(",") if len(sys.argv)>2 else ["half","open"]
    for k in ks:
        im,m=prep(k); im.save(f"faces/{k}_closed.png")
        for f in fr:
            out=f"faces/{k}_{f}.png"
            if os.path.exists(out): continue
            pr=f"Edit ONLY the masked mouth area of this cartoon character. Keep everything else exactly identical (same face, skin color, style, line weight, colors). Draw the mouth {FR[f]}. Keep the same art style as the rest of the face."
            try: edit(im,m,pr).save(out); print("ok",k,f)
            except Exception as e:
                msg=getattr(e,'read',lambda:b'')().decode()[:300] if hasattr(e,'read') else str(e); print("ERR",k,f,msg)
