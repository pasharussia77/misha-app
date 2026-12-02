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
per=-(-len(items)//NB)
def ann(n):
    p=f'ann/{n}.mp3'
    if os.path.exists(p): return p
    r=requests.post('https://api.elevenlabs.io/v1/text-to-speech/ojGau167OE7nUATM1xDa?output_format=mp3_44100_128',headers=H,json={'text':f'Clip {n}.','model_id':'eleven_v4_turbo','language_code':'en','seed':1000+n,'voice_settings':{'stability':0.6}})
    r.raise_for_status();open('raw_a.mp3','wb').write(r.content)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw_a.mp3','-af','loudnorm=I=-19:TP=-2.5:LRA=11','-ac','1','-ar','44100','-b:a','128k',p],check=True);return p
for f,g in (('sil05.mp3',0.5),('sil16.mp3',1.6)):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-t',str(g),'-i','anullsrc=r=44100:cl=mono','-b:a','128k',f],check=True)
SUBS=[('papá','mamá'),('mamá','papá'),('hoy','mañana'),('mi ','tu '),('tu ','mi '),('sí','no'),('gato','perro'),('casa','escuela')]
def make_controls(chunk,rng):
    """returns list of (kind,file,speed,listed_text,truth) to insert"""
    out=[]
    # 1 repeated first word (local splice of a normal teacher clip with >=3 words)
    cand=[r for r,ro in chunk if ro=='teacher' and len(r['text'].split())>=3]
    r=rng.choice(cand);src=f"clips/{r['clip_id']}.mp3"
    o=subprocess.run(['ffmpeg','-hide_banner','-i',src,'-af','silencedetect=n=-32dB:d=0.03','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(m) for m in re.findall(r'silence_start: ([\d.]+)',o) if float(m)>0.12]
    cut=st[0] if st else 0.25
    f=f"batches/ctl_rep_{r['clip_id']}.mp3"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-i',src,'-filter_complex',f'[0]atrim=0:{cut+0.02:.3f},afade=t=out:st={max(cut-0.03,0):.3f}:d=0.05,apad=pad_dur=0.08[a];[a][1]concat=n=2:v=0:a=1','-ac','1','-ar','44100','-b:a','128k',f],check=True)
    out.append(('ctl',f,'normal',r['text'],f"CONTROL first word repeated ({r['text']})"))
    # 2 wrong word: audio of one clip, listed text with one word changed
    for _ in range(50):
        r=rng.choice([r for r,ro in chunk if ro=='teacher' and len(r['text'].split())>=2])
        for a,b in SUBS:
            if a in r['text'].lower() and r['text'].lower().count(a)==1:
                i=r['text'].lower().index(a);t=r['text'][:i]+b+r['text'][i+len(a):]
                out.append(('ctl',f"clips/{r['clip_id']}.mp3",'normal',t,f"CONTROL listed '{t}' but audio says '{r['text']}'"));break
        else: continue
        break
    # 3 doubled slow clip
    sl=[r for r,ro in chunk if ro=='teacher_slow'];r=rng.choice(sl);src=f"clips/{r['clip_id']}.mp3";f=f"batches/ctl_dbl_{r['clip_id']}.mp3"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-i',src,'-filter_complex','[0]apad=pad_dur=0.35[a];[a][1]concat=n=2:v=0:a=1','-ac','1','-ar','44100','-b:a','128k',f],check=True)
    out.append(('ctl',f,'slow',r['text'],f"CONTROL doubled slow clip ({r['text']})"))
    return out
ins=open('/tmp/w/audio_b/INSTRUCTIONS_v2.txt',encoding='utf8').read().split('\n',2)[2].strip()
ins=ins.replace('in the order of clip_list.txt:','in clip-number order:').replace('file name | OK','Clip N | OK').replace('clip_list.txt','the list below')
key_all={}
for b in range(NB):
    chunk=items[b*per:(b+1)*per]
    if not chunk: continue
    rng=random.Random(100+b)
    ents=[(('real',f"clips/{r['clip_id']}.mp3",'slow' if ro=='teacher_slow' else 'normal',r['text'],f"ok unit {r['unit']} {r['role']} {r['kind']} id {r['clip_id']} ok={r['ok']}")) for r,ro in chunk]
    for c in make_controls(chunk,rng):
        ents.insert(rng.randrange(3,len(ents)),c)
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
    head=f'''BATCH {b+1} OF {NB} - AUDIO REVIEW (one audio file: batch_{b+1}.mp3, plus this text)

HOW THE AUDIO FILE WORKS
batch_{b+1}.mp3 contains {len(ents)} clips one after another. Before each clip a man's English voice says "Clip 1", "Clip 2" and so on, then the Spanish clip follows, then a pause. The list at the bottom of this text gives, for each clip number, whether it is normal or slow speed and the exact text it is SUPPOSED to say. Use the announced number to match. If the numbers you hear do not match the list (a number missing, repeated, or out of order), say so at the top of your report. Listen to the whole file. Report every clip; do not stop early.

'''
    body=ins.replace('(Clip 1 to Clip 18)',f'(Clip 1 to Clip {len(ents)})')
    open(f'batches/batch_{b+1}_text.txt','w',encoding='utf8').write(head+body+'\n\nCLIP LIST (clip number | speed | the text it is supposed to say)\n'+'\n'.join(lines)+'\n')
    json.dump(key,open(f'batches/batch_{b+1}_KEY.json','w'),ensure_ascii=False,indent=0)
    print('batch',b+1,'clips',len(ents),'minutes',round(d/60,1),flush=True)
