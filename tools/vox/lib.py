import os,re,json,hashlib,subprocess,unicodedata,urllib.request,urllib.error,io,uuid,tempfile,time,random
EL=os.environ.get('EL'); OAI=os.environ.get('OAI')
MODEL="eleven_v4_turbo"
VOICES={ # role: (voice id, stability, shift)
 "teacher":("FZGeNF7bE3syeQOynDKC",0.55,False),"teacher_slow":("FZGeNF7bE3syeQOynDKC",0.55,False),
 "sasha":("MWyJiWDobXN8FX3CJTdE",0.5,False),"babushka":("0ArNnoIAWKlT4WweaVMY",0.5,False),"yeva":("UsetrKG4a5j80WVAykD8",0.5,False),
 "dedushka":("AcvYIdxAokX5Ipfbi2t0",0.5,False),"tikhon":("drOVtcvHhJKNEXv5h1l5",0.45,True),
 "yeva_mila":("RxivyypsDodFBfmDDOZF",0.5,False),"yeva_ivanna":("DRq7OA7TNXw4sq8gNxGw",0.5,False),"yeva_nataly":("NhY0kyTmsKuEpHvDMngm",0.5,False)}
VK=lambda t: re.sub(r"\s+"," ",re.sub(r"[«»“”\"'()¿¡.,:;…]","",unicodedata.normalize("NFC",t).lower())).strip()
strip=lambda t: t.replace("́","").replace("`","")
def seed_of(role,text,n=0): return (int(hashlib.sha1((role+"|"+text).encode()).hexdigest()[:8],16)+n*7919)%4294967295
def tts(role,text,seed,prev=None):
    vid,stab,_=VOICES[role]
    body={"text":text,"model_id":MODEL,"language_code":"ru","voice_settings":{"stability":stab},"seed":seed}
    if prev: body["previous_text"]=prev
    rq=urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",data=json.dumps(body).encode(),headers={"xi-api-key":EL,"Content-Type":"application/json"})
    try: r=urllib.request.urlopen(rq,timeout=180)
    except urllib.error.HTTPError as e: raise RuntimeError(f"HTTP {e.code} {e.read().decode()[:300]}")
    return r.read(), r.headers.get("request-id")
def run(cmd): return subprocess.run(cmd,capture_output=True)
def dur(path):
    o=run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path]).stdout.decode().strip(); return float(o or 0)
def speech_segments(path):
    # frames of 20ms above -45 dB relative to peak
    import numpy as np
    raw=run(["ffmpeg","-v","error","-i",path,"-f","s16le","-ac","1","-ar","16000","-"]).stdout
    a=np.frombuffer(raw,dtype=np.int16).astype(float)
    if len(a)==0: return [],0
    n=320; k=len(a)//n; e=np.sqrt((a[:k*n].reshape(k,n)**2).mean(1))+1e-9; db=20*np.log10(e/e.max())
    on=db>-45; segs=[]; s=None
    for i,v in enumerate(on):
        if v and s is None: s=i
        if not v and s is not None: segs.append([s*.02,i*.02]); s=None
    if s is not None: segs.append([s*.02,k*.02])
    # merge gaps < 0.12
    m=[]
    for g in segs:
        if m and g[0]-m[-1][1]<0.12: m[-1][1]=g[1]
        else: m.append(g)
    return m,k*.02
def process(mp3bytes,role,out):
    tmp=tempfile.mktemp(suffix=".mp3"); open(tmp,"wb").write(mp3bytes)
    af=[]
    if VOICES[role][2]:
        R=2**(3/12); af.append(f"asetrate=44100*{R},aresample=44100,atempo={1/R}")
    # trim: end at last real speech + 0.12 s with a 60 ms fade
    tmp2=tempfile.mktemp(suffix=".wav"); run(["ffmpeg","-y","-v","error","-i",tmp]+(["-af",",".join(af)] if af else [])+["-ac","1","-ar","44100",tmp2])
    segs,total=speech_segments(tmp2); flag=""
    if segs:
        last=segs[-1]
        if len(segs)>1 and (last[1]-last[0])<0.35 and (last[0]-segs[-2][1])>=0.2: flag="TAIL"
        end=min(total,last[1]+0.12)
        start=max(0,segs[0][0]-0.08)
    else: end,start=total,0
    run(["ffmpeg","-y","-v","error","-i",tmp2,"-ss",f"{start:.3f}","-to",f"{end:.3f}","-af",f"afade=t=out:st={max(0,end-start-0.06):.3f}:d=0.06,loudnorm=I=-19:TP=-2:LRA=11","-ac","1","-ar","44100","-b:a","128k",out])
    os.remove(tmp); os.remove(tmp2); return flag
def whisper(path):
    b=uuid.uuid4().hex; f=open(path,"rb").read(); parts=[]
    def add(n,v,fn=None,ct=None):
        parts.append((f'--{b}\r\nContent-Disposition: form-data; name="{n}"'+(f'; filename="{fn}"' if fn else '')+'\r\n'+(f'Content-Type: {ct}\r\n' if ct else '')+'\r\n').encode()+(v if isinstance(v,bytes) else v.encode())+b'\r\n')
    add("model","whisper-1"); add("language","ru"); add("temperature","0"); add("file",f,"a.mp3","audio/mpeg"); parts.append(f'--{b}--\r\n'.encode())
    rq=urllib.request.Request("https://api.openai.com/v1/audio/transcriptions",data=b''.join(parts),headers={"Authorization":"Bearer "+OAI,"Content-Type":"multipart/form-data; boundary="+b})
    return json.load(urllib.request.urlopen(rq,timeout=120))["text"]
def nw(t): return re.sub(r"[^а-я0-9 ]","",unicodedata.normalize("NFC",t).lower().replace("ё","е").replace("́","")).split()
def same(a,b):
    A,B=nw(a),nw(b)
    return A==B
