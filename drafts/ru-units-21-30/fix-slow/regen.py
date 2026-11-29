import json,os,sys,hashlib,time,requests,subprocess,re,unicodedata,difflib,datetime
sys.path.insert(0,'/home/claude/fix'); from wh import whisper
EL="ELEVEN_KEY_REMOVED"; VID='FZGeNF7bE3syeQOynDKC'; STAB=0.55; TAG='[extremely slowly] '
OUT='/home/claude/fix/regen/'; LOG='/home/claude/fix/regen/gen-log-fix.json'
def bal():
    r=requests.get('https://api.elevenlabs.io/v1/user/subscription',headers={'xi-api-key':EL}).json(); return r['character_count'],r['character_limit']
def norm(t): return ' '.join(re.sub(r'[^а-яa-z ]','',unicodedata.normalize('NFC',t).lower().replace('ё','е').replace('\u0301','')).split())
def sim(a,b): return difflib.SequenceMatcher(None,norm(a),norm(b)).ratio()
def info(path):
    o=subprocess.run(['ffmpeg','-i',path,'-af','silencedetect=noise=-32dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    m=re.search(r'Duration: (\d+):(\d+):([\d.]+)',o); dur=int(m[1])*3600+int(m[2])*60+float(m[3])
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',o)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
    last_end=st[-1] if st and (not en or st[-1]>en[-1]-0.001 and len(st)>len(en)) else dur
    return dur,last_end
def one(it,attempts=3):
    """it: dict(fid, role, send, expect(list of acceptable texts), ref(normal dur or None), maxdur)"""
    text=it['send'] if it['role']=='teacher' else TAG+it['send']; res=[]
    for a in range(attempts):
        seed=int(hashlib.sha1(f"{it['role']}|{text}|{a}".encode()).hexdigest()[:8],16)
        body={'text':text,'model_id':'eleven_v4_turbo','language_code':'ru','voice_settings':{'stability':STAB},'seed':seed}
        for t in range(4):
            r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128',headers={'xi-api-key':EL,'Content-Type':'application/json'},json=body,timeout=120)
            if r.status_code==200: break
            time.sleep(3+t*4)
        else: print('ERR',r.status_code,r.text[:100].replace(EL,'***')); return res
        raw=OUT+f"raw_{it['fid']}_{it['role']}_{a}.mp3"; fin=OUT+f"{it['fid']}_{it['role']}_{a}.mp3"; open(raw,'wb').write(r.content)
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',raw,'-af','loudnorm=I=-19:TP=-2:LRA=11','-ar','44100','-ac','1','-b:a','128k',fin],check=True); os.remove(raw)
        dur,last_end=info(fin); heard=whisper(fin,words=False).get('text','')
        s=max(sim(heard,e) for e in it['expect']); ratio=(dur/it['ref']) if it.get('ref') else None
        ok=s>=0.9 and (dur<=it.get('maxdur',9)) and (ratio is None or 1.3<=ratio<=2.9) and (dur-last_end)<=0.6
        rec=dict(fid=it['fid'],role=it['role'],text=text,seed=seed,attempt=a,request_id=r.headers.get('request-id'),file=fin,dur=round(dur,2),ratio=round(ratio,2) if ratio else None,heard=heard,sim=round(s,2),tail=round(dur-last_end,2),ok=ok,date=datetime.date.today().isoformat())
        res.append(rec); lg=json.load(open(LOG)) if os.path.exists(LOG) else []; lg.append(rec); json.dump(lg,open(LOG,'w'),ensure_ascii=False)
        print(it['fid'],it['role'],'try',a,'ok' if ok else 'REJECT',rec['dur'],rec['ratio'],rec['sim'],heard,flush=True)
        if ok: break
    return res
