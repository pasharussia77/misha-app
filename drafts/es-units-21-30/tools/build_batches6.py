import json,os,re,random,subprocess,sys,unicodedata,hashlib,requests
os.makedirs('batches',exist_ok=True);os.makedirs('ann',exist_ok=True)
T=open('/root/.claude/projects/-home-claude/d84c7791-7dd7-51b1-b634-40670d8255e5.jsonl').read()
EK=re.findall(r'sk_[a-f0-9]{30,70}',T)[0];H={'xi-api-key':EK}
NB=int(sys.argv[1]) if len(sys.argv)>1 else 7
inv=json.load(open('inventory.json'))
log={}
for l in open('log.jsonl',encoding='utf8'):
    r=json.loads(l);log[r['clip_id']]=r
cid=lambda role,text:hashlib.sha1(f'{role}|{text}'.encode()).hexdigest()[:12]
# order: by unit; inside the unit words, sentences (normal+slow adjacent), story, chat, qa
order={'word':0,'sent':1,'story':2,'chat':3,'qa':4}
items=[]
seen=set()
for x in sorted(inv,key=lambda x:(x['unit'],order[x['kind']])):
    if x['role']=='teacher_slow': continue
    c=cid(x['role'],x['text'])
    if c in log: items.append((log[c],x['role']))
    if x['role']=='teacher':
        cs=cid('teacher_slow',x['text'])
        if cs in log: items.append((log[cs],'teacher_slow'))
print('clips available',len(items),'of',len(inv)-0)
# existing clips (10 already in the app) are skipped; so is anything missing from the log
SIZES=[93]*7;offs=[sum(SIZES[:i]) for i in range(len(SIZES))];NB=len(SIZES)
def ann(n):
    p=f'ann/{n}.mp3'
    if os.path.exists(p): return p
    r=requests.post('https://api.elevenlabs.io/v1/text-to-speech/ojGau167OE7nUATM1xDa?output_format=mp3_44100_128',headers=H,json={'text':f'Clip {n}.','model_id':'eleven_v4_turbo','language_code':'en','seed':1000+n,'voice_settings':{'stability':0.6}})
    r.raise_for_status();open('raw_a.mp3','wb').write(r.content)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw_a.mp3','-af','loudnorm=I=-19:TP=-2.5:LRA=11','-ac','1','-ar','44100','-b:a','128k',p],check=True);return p
for f,g in (('sil05.mp3',0.5),('sil16.mp3',1.6)):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-t',str(g),'-i','anullsrc=r=44100:cl=mono','-b:a','128k',f],check=True)
SUBS=[('fuerte','bajito'),('bajito','fuerte'),('tienda','escuela'),('escuela','tienda'),('cine','museo'),('museo','cine'),('toco','canto'),('canto','toco'),('muy','poco'),('papá','mamá'),('mamá','papá'),('hoy','mañana'),('mi ','tu '),('tu ','mi '),('sí','no'),('gato','perro'),('casa','escuela')]
def make_controls(chunk,rng,N):
    """9 controls: repeated-first-word, wrong-word, doubled-slow in each of 3 regions (early, middle, end). returns [(pos, tuple)] with 1-based final positions"""
    m=N//2;pos_by_region={'early':[5,9,13],'middle':[m-4,m,m+4],'end':[N-8,N-4,N-1]}
    out=[];used=set()
    nreal=len(chunk)
    def real_index_of_pos(p): return p-1-sum(1 for q in allpos if q<p)
    allpos=sorted(q for v in pos_by_region.values() for q in v)
    kinds=['rep','wrong','dbl']
    for reg,plist in pos_by_region.items():
        order=kinds[:]; rng.shuffle(order)
        for kind,p in zip(order,plist):
            ri=real_index_of_pos(p)
            # choose a source far (>30 real clips) from where this control sits
            far=None
            for dist in (30,15,5,-1):
              far=[i for i in range(nreal) if abs(i-ri)>dist and i not in used]
              if kind=='rep': far=[i for i in far if chunk[i][1]=='teacher' and len(chunk[i][0]['text'].split())>=3]
              if kind=='wrong': far=[i for i in far if chunk[i][1]=='teacher' and len(chunk[i][0]['text'].split())>=2 and any(a in chunk[i][0]['text'].lower() and chunk[i][0]['text'].lower().count(a)==1 for a,_ in SUBS)]
              if kind=='dbl': far=[i for i in far if chunk[i][1]=='teacher_slow']
              if far: break
            if False and kind=='rep': far=[i for i in far if chunk[i][1]=='teacher' and len(chunk[i][0]['text'].split())>=3]
            if kind=='wrong': far=[i for i in far if chunk[i][1]=='teacher' and len(chunk[i][0]['text'].split())>=2 and any(a in chunk[i][0]['text'].lower() and chunk[i][0]['text'].lower().count(a)==1 for a,_ in SUBS)]
            if kind=='dbl': far=[i for i in far if chunk[i][1]=='teacher_slow']
            i=rng.choice(far);used.add(i);r=chunk[i][0];src=f"clips/{r['clip_id']}.mp3"
            if kind=='rep':
                o=subprocess.run(['ffmpeg','-hide_banner','-i',src,'-af','silencedetect=n=-32dB:d=0.03','-f','null','-'],capture_output=True,text=True).stderr
                st=[float(m) for m in re.findall(r'silence_start: ([\d.]+)',o) if float(m)>0.12];cut=st[0] if st else 0.25
                f=f"batches/ctl_rep_{r['clip_id']}.mp3"
                subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-i',src,'-filter_complex',f'[0]atrim=0:{cut+0.02:.3f},afade=t=out:st={max(cut-0.03,0):.3f}:d=0.05,apad=pad_dur=0.08[a];[a][1]concat=n=2:v=0:a=1','-ac','1','-ar','44100','-b:a','128k',f],check=True)
                out.append((p,('ctl',f,'normal',r['text'],f"CONTROL[{reg}] first word repeated ({r['text']})")))
            elif kind=='wrong':
                for a_,b_ in SUBS:
                    t0=r['text'];tl=t0.lower()
                    if a_ in tl and tl.count(a_)==1:
                        j=tl.index(a_);t=t0[:j]+b_+t0[j+len(a_):]
                        if t0[0].isupper() or t0[0] in '¿¡': t=t[:1]+t[1:] if t[0] in '¿¡' else t[0].upper()+t[1:]
                        break
                out.append((p,('ctl',src,'normal',t,f"CONTROL[{reg}] listed '{t}' but audio says '{r['text']}' (same audio as real clip id {r['clip_id']})")))
            else:
                f=f"batches/ctl_dbl_{r['clip_id']}.mp3"
                subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-i',src,'-filter_complex','[0]apad=pad_dur=0.35[a];[a][1]concat=n=2:v=0:a=1','-ac','1','-ar','44100','-b:a','128k',f],check=True)
                out.append((p,('ctl',f,'slow',r['text'],f"CONTROL[{reg}] doubled slow clip ({r['text']})")))
    return out
ins=open('/tmp/w/audio_b/INSTRUCTIONS_v2.txt',encoding='utf8').read().split('\n',2)[2].strip()
ins=ins.replace('in the order of clip_list.txt:','in clip-number order:').replace('file name | OK','Clip N | OK').replace('clip_list.txt','the list below')
key_all={}
ONLY=[int(x) for x in os.environ.get('ONLY_BATCH','').split(',') if x]
INS_BASE=ins
for b in range(NB):
    ins=INS_BASE
    if ONLY and (b+1) not in ONLY: continue
    chunk=items[offs[b]:offs[b]+SIZES[b]]
    if not chunk: continue
    rng=random.Random(100+b)
    ents_real=[(('real',f"clips/{r['clip_id']}.mp3",'slow' if ro=='teacher_slow' else 'normal',r['text'],f"ok unit {r['unit']} {r['role']} {r['kind']} id {r['clip_id']} ok={r['ok']}")) for r,ro in chunk]
    N=len(ents_real)+9
    ctl=dict(make_controls(chunk,rng,N))
    it=iter(ents_real);ents=[ctl[p] if p in ctl else next(it) for p in range(1,N+1)]
    EXF=f'extras/extra_b{b+1}.json'
    EX=json.load(open(EXF)) if os.path.exists(EXF) else []
    EX=sorted(EX,key=lambda e:e.get('pos',999)) if all('pos' in e for e in EX) else [dict(e,pos=p) for e,p in zip(EX,(22,44,66,88))]
    for e in EX: ents.insert(e['pos']-1,('ctl',e['file'],e['speed'],e['text'],'CONTROL[first-sound stutter] '+e['truth']))
    lines=[];key=[]
    # build concat list
    lst=open(f'batches/b{b+1}_concat.txt','w')
    for n,(k,f,sp,txt,truth) in enumerate(ents,1):
        a=ann(n)
        for p in (a,'sil05.mp3',f,'sil16.mp3'): lst.write(f"file '{os.path.abspath(p)}'\n")
        lines.append(f"Clip {n} | {sp} | {txt}");key.append(dict(n=n,speed=sp,listed=txt,truth=truth,file=f))
    lst.close()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'batches/b{b+1}_concat.txt','-ac','1','-ar','44100','-b:a','128k',f'batches/batch_{b+1}.mp3'],check=True)
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'batches/batch_{b+1}.mp3']))
    t=0.0
    for n,(k_,f_,sp_,tx_,tr_) in enumerate(ents,1):
        key[n-1]['start']=round(t,1)
        t+=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'ann/{n}.mp3']))+0.5+float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f_]))+1.6
    head=f'''BATCH {b+1} OF {NB} - AUDIO REVIEW (one audio file: batch_{b+1}.mp3, plus this text)

HOW THE AUDIO FILE WORKS
batch_{b+1}.mp3 contains {len(ents)} clips one after another. Before each clip a man's English voice says "Clip 1", "Clip 2" and so on, then the Spanish clip follows, then a pause. The list at the bottom of this text gives, for each clip number, whether it is normal or slow speed and the exact text it is SUPPOSED to say. Use the announced number to match. If the numbers you hear do not match the list (a number missing, repeated, or out of order), say so at the top of your report. Listen to the whole file. Report every clip; do not stop early. Clips near the end matter as much as the first ones.

'''
    ins=ins.replace('SPANISH VARIETY AND WHAT NOT TO FLAG\n','SPANISH VARIETY AND WHAT NOT TO FLAG\nIGNORE PUNCTUATION AND CAPITALS. You cannot hear question marks, exclamation marks, commas, full stops or capital letters, so never report them as missing or different. Compare only the words you hear with the expected words.\n')
    ins=ins.replace('WORDS    ','STUTTER  The first sound or syllable of a word is repeated, or the voice stammers on a sound at the start of a word (for example "p-papá", "t-t-tengo", "qu-qué"). Listen for this at the start of EVERY clip, normal speed and slow. It is short and easy to miss.\n'+'WORDS    ',1).replace('- If a word is wrong, missing','- If the first sound of a word is repeated, write it with hyphens, as heard ("p-papá"). Never write it as the clean word.\n'+'- If a word is wrong, missing',1)
    body=ins.replace('(Clip 1 to Clip 18)',f'(Clip 1 to Clip {len(ents)})')
    open(f'batches/batch_{b+1}_text.txt','w',encoding='utf8').write(head+body+'\n\nCLIP LIST (clip number | speed | the text it is supposed to say)\n'+'\n'.join(lines)+'\n')
    json.dump(key,open(f'batches/batch_{b+1}_KEY.json','w'),ensure_ascii=False,indent=0)
    print('batch',b+1,'clips',len(ents),'minutes',round(d/60,1),flush=True)
