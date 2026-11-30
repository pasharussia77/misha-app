import json,os,sys,hashlib,time,requests,subprocess,re,unicodedata,difflib,datetime
sys.path.insert(0,'/home/claude/fix'); from wh import whisper
EL="ELEVEN_KEY_REMOVED"; VID='FZGeNF7bE3syeQOynDKC'; STAB=0.55; TAG='[extremely slowly] '
OUT='/home/claude/fix/regen/'; LOG='/home/claude/fix/regen/gen-log-fix.json'
def bal():
    r=requests.get('https://api.elevenlabs.io/v1/user/subscription',headers={'xi-api-key':EL}).json(); return r['character_count'],r['character_limit']
def norm(t): return ' '.join(re.sub(r'[^а-яa-z ]','',unicodedata.normalize('NFC',t).lower().replace('ё','е').replace('\u0301','')).split())
def sim(a,b): return difflib.SequenceMatcher(None,norm(a),norm(b)).ratio()
def info2(path):
    o=subprocess.run(['ffmpeg','-i',path,'-af','silencedetect=noise=-32dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',o); dur=int(m[1])*3600+int(m[2])*60+float(m[3])
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    sil=list(zip(st,en+[dur]*(len(st)-len(en)))); v=[];t=0
    for a,b in sil:
        if a-t>0.05: v.append((t,a))
        t=b
    if dur-t>0.05: v.append((t,dur))
    return v
def info(path):
    o=subprocess.run(['ffmpeg','-i',path,'-af','silencedetect=noise=-32dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',o); dur=int(m[1])*3600+int(m[2])*60+float(m[3])
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    last_end=st[-1] if st and (not en or st[-1]>en[-1]-0.001 and len(st)>len(en)) else dur
    return dur,last_end
def one(it,attempts=3):
    """it: dict(fid, role, send, expect(list of acceptable texts), ref(normal dur or None), maxdur)"""
    text=it['send'] if it['role']=='teacher' else it.get('tag',TAG)+it['send']; res=[]
    for a in range(attempts):
        seed=int(hashlib.sha1(f"{it['role']}|{text}|{a+it.get('off',0)}".encode()).hexdigest()[:8],16)
        body={'text':text,'model_id':'eleven_v4_turbo','language_code':'ru','voice_settings':{'stability':STAB},'seed':seed}
        if it.get('prev'): body['previous_text']=it['prev']
        for t in range(4):
            r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128',headers={'xi-api-key':EL,'Content-Type':'application/json'},json=body,timeout=120)
            if r.status_code==200: break
            time.sleep(3+t*4)
        else: print('ERR',r.status_code,r.text[:100].replace(EL,'***')); return res
        raw=OUT+f"raw_{it['fid']}_{it['role']}_{a}.mp3"; fin=OUT+f"{it['fid']}_{it['role']}_{a}.mp3"; open(raw,'wb').write(r.content)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',raw,'-af','loudnorm=I=-19:TP=-2:LRA=11','-ar','44100','-ac','1','-b:a','128k',fin],check=True); os.remove(raw)
        dur,last_end=info(fin); heard=whisper(fin,words=False).get('text','')
        s=max(sim(heard,e) for e in it['expect']); ratio=(dur/it['ref']) if it.get('ref') else None
        v=info2(fin); lastlen=round(v[-1][1]-v[-1][0],2) if v else 0
        ok=s>=0.9 and (dur<=it.get('maxdur',9)) and (ratio is None or 1.3<=ratio<=it.get('maxratio',2.9)) and (dur-last_end)<=0.6 and lastlen>=it.get('lastmin',0) and len(v)<=it.get('maxsegs',99)
        rec=dict(fid=it['fid'],role=it['role'],text=text,seed=seed,attempt=a,request_id=r.headers.get('request-id'),file=fin,dur=round(dur,2),ratio=round(ratio,2) if ratio else None,heard=heard,sim=round(s,2),tail=round(dur-last_end,2),ok=ok,lastlen=lastlen,date=datetime.date.today().isoformat())
        res.append(rec); lg=json.load(open(LOG)) if os.path.exists(LOG) else []; lg.append(rec); json.dump(lg,open(LOG,'w'),ensure_ascii=False)
        print(it['fid'],it['role'],'try',a,'ok' if ok else 'REJECT',rec['dur'],rec['ratio'],rec['sim'],heard,flush=True)
        if ok: break
    return res

import numpy as np
def emph(path,target_norm):
    """loudness (dB) and duration of each word, from Whisper word times; returns list and index of target"""
    r=whisper(path,words=True); ws=r.get('words') or []
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.int16).astype(float)/32768; out=[]
    for w in ws:
        seg=x[int(w['start']*16000):int(w['end']*16000)]
        if len(seg)<50: continue
        rms=20*np.log10(np.sqrt(np.mean(seg**2))+1e-9); out.append((w['word'].strip('?.,! ').lower(),round(rms,1),round(w['end']-w['start'],2)))
    return out

def f0track(path):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.int16).astype(float)/32768; sr=16000; fr=int(0.04*sr); hop=int(0.01*sr); out=[]
    lo,hi=int(sr/400),int(sr/70)
    for i in range(0,len(x)-fr,hop):
        s=x[i:i+fr]; s=s-s.mean()
        if np.sqrt(np.mean(s**2))<0.01: out.append((i/sr,0)); continue
        ac=np.correlate(s,s,'full')[len(s)-1:]; ac=ac/(ac[0]+1e-9)
        k=lo+int(np.argmax(ac[lo:hi])); out.append((i/sr,sr/k if ac[k]>0.35 else 0))
    return out
def contour(path):
    ws=whisper(path,words=True).get('words') or []; tr=f0track(path); res=[]
    for w in ws:
        f=[v for t,v in tr if w['start']<=t<=w['end'] and v>0]
        res.append((w['word'].strip('?.,! ').lower(), int(max(f)) if f else 0, int(np.median(f)) if f else 0))
    return res
