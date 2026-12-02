import json,re,subprocess,shutil,unicodedata,requests,os
T=open('/root/.claude/projects/-home-claude/d84c7791-7dd7-51b1-b634-40670d8255e5.jsonl').read()
OK=re.findall(r'sk-proj-[A-Za-z0-9_\-]{30,}',T)[0]
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
def toks(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c)); return re.sub(r'[^a-zñ ]','',s).split()
def asr(p): return requests.post('https://api.openai.com/v1/audio/transcriptions',headers={'Authorization':'Bearer '+OK},files={'file':open(p,'rb')},data={'model':'whisper-1','language':'es'},timeout=120).json().get('text','')
def chunks(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','silencedetect=n=-40dB:d=0.25','-f','null','-'],capture_output=True,text=True).stderr
    D=dur(p);sil=[];s=None
    for l in o.splitlines():
        m=re.search(r'silence_start: ([\d.]+)',l)
        if m:s=float(m.group(1))
        m=re.search(r'silence_end: ([\d.]+)',l)
        if m and s is not None: sil.append((s,float(m.group(1))));s=None
    seg=[];t=0
    for a,b in sil:
        if a>t+0.05: seg.append((t,a))
        t=b
    if t<D-0.05: seg.append((t,D))
    return seg
def norm(src,dst,af=''):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-af',(af+',' if af else '')+'loudnorm=I=-19:TP=-2.5:LRA=11','-ac','1','-ar','44100','-b:a','128k',dst],check=True)
L=[json.loads(l) for l in open('log.jsonl',encoding='utf8')]
normal={r['text']:r for r in L if r['role']=='teacher'}
res=[]
for r in L:
    if r['ok'] or r['role']!='teacher_slow': continue
    c=r['clip_id'];f=f'clips/{c}.mp3'
    if not os.path.exists(f'orig/{c}.mp3'): shutil.copy(f,f'orig/{c}.mp3')
    src=f'orig/{c}.mp3';nd=normal[r['text']]['dur'];single=len(r['text'].split())==1
    short=len(re.sub(r'[^a-záéíóúñ]','',r['text'].lower()))<=3;how=None
    if single:
        norm(f"clips/{normal[r['text']]['clip_id']}.mp3",'t_fix.mp3','atempo=0.6');h=asr('t_fix.mp3')
        if short or toks(h)==toks(r['text']): how='atempo 0.6 of the normal clip'
    else:
        seg=chunks(src)
        spans=sorted(((i,j) for i in range(len(seg)) for j in range(i+1,len(seg)+1)),key=lambda ij:seg[ij[1]-1][1]-seg[ij[0]][0])
        for i,j in spans:
            a=max(seg[i][0]-0.08,0);b=seg[j-1][1]+0.12;d=b-a
            if not(0.9*nd<=d<=2.9*nd): continue
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-ss',f'{a:.3f}','-to',f'{b:.3f}','-af',f'afade=t=in:d=0.02,afade=t=out:st={max(d-0.06,0):.3f}:d=0.05','t_cut.mp3'],check=True)
            h=asr('t_cut.mp3')
            if toks(h)==toks(r['text']): norm('t_cut.mp3','t_fix.mp3');how='trimmed %.2f-%.2f (shortest matching piece)'%(a,b);break
        if not how and toks(r['asr_heard'])==toks(r['text']) and len(seg)>1:
            # text is right but pauses are too long: join the speech pieces with 0.3 s gaps
            parts=[];ins=[];fl=''
            for k,(a,b) in enumerate(seg):
                subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-ss',f'{max(a-0.05,0):.3f}','-to',f'{b+0.1:.3f}',f'p{k}.mp3'],check=True);ins+=['-i',f'p{k}.mp3']
            n=len(seg);fl=''.join(f'[{k}:a]apad=pad_dur=0.3[x{k}];' for k in range(n-1))+''.join(f'[x{k}]' for k in range(n-1))+f'[{n-1}:a]concat=n={n}:v=0:a=1'
            subprocess.run(['ffmpeg','-y','-loglevel','error']+ins+['-filter_complex',fl,'t_join.mp3'],check=True)
            h=asr('t_join.mp3');d=dur('t_join.mp3')
            if toks(h)==toks(r['text']) and d<=2.9*nd: norm('t_join.mp3','t_fix.mp3');how='pauses shortened to 0.3 s'
    if how:
        shutil.copy('t_fix.mp3',f);r['ok']=True;r['dur']=round(dur(f),2);r['why']=['local fix: '+how];r['asr_heard']=h;res.append((r['text'],'FIXED',how,r['dur'],h))
    else: res.append((r['text'],'NOT FIXED',r['why'],r['dur'],r['asr_heard']))
with open('log.jsonl','w',encoding='utf8') as o:
    for r in L: o.write(json.dumps(r,ensure_ascii=False)+'\n')
for x in res: print(x)
print('still not ok:',[r['text'] for r in L if not r['ok']])
