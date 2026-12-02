import os,re,json,hashlib,subprocess,sys,time,threading,unicodedata,requests
from concurrent.futures import ThreadPoolExecutor
T=open('/root/.claude/projects/-home-claude/d84c7791-7dd7-51b1-b634-40670d8255e5.jsonl').read()
EK=re.findall(r'sk_[a-f0-9]{30,70}',T)[0]; OK=re.findall(r'sk-proj-[A-Za-z0-9_\-]{30,}',T)[0]
H={'xi-api-key':EK}
VOICE={'teacher':('rixsIpPlTphvsJd2mI03',.55),'teacher_slow':('rixsIpPlTphvsJd2mI03',.55),'misha':('8tm9IYjg8ybDoxe8w6Rk',.35),
 'tima':('p7cwnUviDFhhX9y8sG2Q',.45),'mama':('iBGVhgcEZS6A5gTOjqSJ',.5),'papa':('JgmJ33RuT4tPQOENamHR',.5)}
BUDGET=float(os.environ.get('BUDGET','5200'))   # credits this run may spend
os.makedirs('clips',exist_ok=True); os.makedirs('work',exist_ok=True)
lock=threading.Lock(); spent=[0.0]
def cid(role,text): return hashlib.sha1(f'{role}|{text}'.encode()).hexdigest()[:12]
def done_ids():
    d={}
    if os.path.exists('log.jsonl'):
        for l in open('log.jsonl',encoding='utf8'):
            r=json.loads(l); d[r['clip_id']]=r
    return d
def audio_text(x):
    t=x['text'].strip()
    if not re.search(r'[.?!…]$',t): t+='.'
    return t
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
def toks(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c)); return re.sub(r'[^a-zñ ]','',s.replace('ñ','\u0001')).replace('\u0001','ñ').split()
def asr(p):
    for i in range(3):
        try:
            r=requests.post('https://api.openai.com/v1/audio/transcriptions',headers={'Authorization':'Bearer '+OK},files={'file':open(p,'rb')},data={'model':'whisper-1','language':'es'},timeout=120)
            return r.json().get('text','')
        except Exception as e: time.sleep(2)
    return ''
def tailbad(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','silencedetect=n=-45dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    D=dur(p); sil=[];s=None
    for l in o.splitlines():
        m=re.search(r'silence_start: ([\d.]+)',l)
        if m: s=float(m.group(1))
        m=re.search(r'silence_end: ([\d.]+)',l)
        if m and s is not None: sil.append((s,float(m.group(1)))); s=None
    if s is not None: sil.append((s,D))
    seg=[];t=0
    for a,b in sorted(sil):
        if a>t+0.01: seg.append((t,a))
        t=b
    if t<D-0.01: seg.append((t,D))
    if len(seg)<2: return False
    last=seg[-1]; gap=last[0]-seg[-2][1]
    return (last[1]-last[0])<0.35 and gap>=0.2
def gen(x,normal_dur):
    role=x['role'];t=audio_text(x);text=('[extremely slowly] '+t) if role=='teacher_slow' else t
    vid,stab=VOICE[role];base=int(hashlib.sha1(f'{role}|{x["text"]}'.encode()).hexdigest()[:8],16);c=cid(role,x['text']);best=None
    MAXT=3
    for k in range(MAXT):
        seed=base+(k+int(os.environ.get('SEEDSHIFT','0')))*7919; body={'text':text,'model_id':'eleven_v4_turbo','language_code':'es','seed':seed,'voice_settings':{'stability':stab}}
        if x.get('prev') and role not in('teacher','teacher_slow'): body['previous_text']=x['prev']
        cost=len(text)*0.2
        with lock:
            if spent[0]+cost>BUDGET: return None
            spent[0]+=cost
        for a in range(4):
            r=requests.post(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128',headers=H,json=body,timeout=180)
            if r.status_code in(429,401,500,502,503): time.sleep(8+8*a);continue
            break
        r.raise_for_status(); raw=f'work/{c}_{k}.raw.mp3'; open(raw,'wb').write(r.content)
        out=f'work/{c}_{k}.mp3'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',raw,'-af','loudnorm=I=-19:TP=-2.5:LRA=11','-ac','1','-ar','44100','-b:a','128k',out],check=True)
        d=dur(out);heard=asr(out);ok=toks(heard)==toks(x['text'])
        why=[] if ok else ['words']
        if not ok and len(re.sub(r'[^a-záéíóúñ]','',x['text'].lower()))<=3 and role!='teacher_slow': ok=True;why=['short word: ASR unreliable']
        if role=='teacher_slow' and normal_dur and d>2.9*normal_dur: ok=False;why.append('too long')
        tb=tailbad(out)
        if tb: why.append('tail?')   # advisory only: the first check flagged natural pauses and caused many paid retries
        rec=dict(role=role,lang='es',text=x['text'],audio_text=text,voice_id=vid,model='eleven_v4_turbo',stability=stab,seed=seed,request_id=r.headers.get('request-id'),clip_id=c,date=time.strftime('%Y-%m-%d'),asr_heard=heard,ok=ok,why=why,dur=round(d,2),takes=k+1,unit=x['unit'],kind=x['kind'])
        if best is None or ok: best=(rec,out)
        if ok: break
    rec,out=best;os.replace(out,f'clips/{c}.mp3')
    for f in os.listdir('work'):
        if f.startswith(c): os.remove('work/'+f)
    return rec
def main():
    inv=json.load(open('inventory.json')); only=os.environ.get('ONLY')
    if only: inv=[x for x in inv if re.search(only,x['text'])]
    d=done_ids(); ndur={r['text']:r['dur'] for r in d.values() if r['role']=='teacher'}
    todo=[x for x in inv if cid(x['role'],x['text']) not in d]
    # normals first (slow clips need normal duration), then the rest
    todo.sort(key=lambda x:(x['role']=='teacher_slow'))
    print('todo',len(todo),flush=True)
    def work(x):
        try:
            nd=ndur.get(x['text']) if x['role']=='teacher_slow' else None
            if x['role']=='teacher_slow' and nd is None:
                with lock: nd=ndur.get(x['text'])
            rec=gen(x,nd)
        except Exception as e:
            print('ERR',x['text'],repr(e)[:120],flush=True);return
        if rec is None: print('BUDGET STOP',flush=True);return
        with lock:
            open('log.jsonl','a',encoding='utf8').write(json.dumps(rec,ensure_ascii=False)+'\n')
            if rec['role']=='teacher': ndur[rec['text']]=rec['dur']
        print(rec['role'],rec['unit'],rec['text'][:30],rec['dur'],rec['ok'],rec['why'],rec['takes'],flush=True)
    w=int(os.environ.get('WORKERS','3'))
    # run all non-slow first, then slow (so normal durations exist)
    a=[x for x in todo if x['role']!='teacher_slow'];b=[x for x in todo if x['role']=='teacher_slow']
    with ThreadPoolExecutor(w) as ex: list(ex.map(work,a))
    with ThreadPoolExecutor(w) as ex: list(ex.map(work,b))
    print('RUN DONE spent~',round(spent[0]),flush=True)
main()
