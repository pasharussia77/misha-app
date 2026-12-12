import sys; sys.path.insert(0,'/home/claude/vox')
from lib import *
import threading, concurrent.futures as cf, datetime
d=json.load(open('xm.json')); idx=json.load(open('/home/claude/misha-app/voices/ru/index.json'))['clips']
os.makedirs("aud",exist_ok=True)
MAN="manifest.json"; man=json.load(open(MAN)) if os.path.exists(MAN) else {}
lock=threading.Lock()
def ensure_punct(t): t=t.strip(); return t if t[-1] in ".?!…" else t+"."
cap=lambda t: t[:1].upper()+t[1:]
jobs=[]; seen=set()
def add(role,display,audio,prev,unit,kind,line=None):
    key=(role,VK(display))
    if key in seen: return
    if role in idx and VK(display) in idx[role]: return          # already recorded in the course: reuse
    seen.add(key); jobs.append(dict(role=role,display=display,audio=audio,prev=prev,unit=unit,kind=kind,line=line,id=hashlib.sha1((role+"|"+VK(display)).encode()).hexdigest()[:12]))
SKIP_ROLES=set()                                              # Yeva waits for the voice audition
for u,x in d.items():
    prev="Ну вот."
    for i,l in enumerate(x['lines']):
        a=ensure_punct(strip(l['t']))
        if l['who'] not in SKIP_ROLES: add(l['who'],l['t'],a,prev,int(u),"line",i)
        prev=a
for u,x in d.items():
    for w in x['words']: add("teacher",w['ru'],ensure_punct(cap(strip(w['ru']))),None,int(u),"word")
    for s in x['sentences']: add("teacher",s['ru'],ensure_punct(strip(s['ru'])),None,int(u),"sentence")
toks={}
for u,x in d.items():
    for t in [t for l in x['lines'] for t in l['t'].split()]+[t for s in x['sentences'] for t in s['ru'].split()]:
        c=re.sub(r"[.,!?:;«»]","",t)
        if c and VK(c) not in idx['teacher']: toks.setdefault(VK(c),(c,int(u)))
for k,(c,u) in toks.items(): add("teacher",c,ensure_punct(cap(strip(c))),None,u,"token")
slow=[]
for j in list(jobs):
    if j['role']=="teacher" and j['kind'] in("word","sentence") and VK(j['display']) not in idx['teacher_slow']:
        slow.append(dict(j,role="teacher_slow",kind=j['kind']+"_slow",id=hashlib.sha1(("teacher_slow|"+VK(j['display'])).encode()).hexdigest()[:12],normal_id=j['id']))
print("normal+role clips:",len(jobs),"slow:",len(slow),"chars:",sum(len(j['audio']) for j in jobs+slow))
if len(sys.argv)>1 and sys.argv[1]=="plan": sys.exit()
def save():
    with lock: json.dump(man,open(MAN,"w"),ensure_ascii=False,indent=1)
def make(j):
    if j['id'] in man and man[j['id']].get('status') in("ok","check"): return
    role=j['role']; out=f"aud/{j['id']}.mp3"; best=None; tried=[]
    variants=[j['audio']] if role!="teacher_slow" else ["[extremely slowly] "+j['audio'],"[slowly] "+j['audio']]
    nid=man.get(j.get('normal_id'),{}).get('dur')
    for vi,text in enumerate(variants):
        for n in range(3):
            seed=seed_of(role,j['display'],n+vi*3)
            try:
                b,rid=tts(role,text,seed,j['prev']); fl=process(b,role,out); dd=dur(out); hear=whisper(out)
            except Exception as e:
                tried.append(f"ERR {e}"); time.sleep(3); continue
            ok=same(hear,j['audio']) and fl=="" and (not nid or dd<=2.9*nid)
            rec=dict(j,seed=seed,request_id=rid,dur=round(dd,2),heard=hear,flag=fl,text_sent=text,date=str(datetime.date.today()),voice=VOICES[role][0],stability=VOICES[role][1])
            if best is None or ok: best=rec
            if ok: best['status']="ok"; break
            tried.append(f"{hear} / {fl} / {round(dd,2)}")
            os.replace(out,out+f".try{vi}{n}") if os.path.exists(out) else None
        if best and best.get('status')=="ok": break
    if best is None: man[j['id']]=dict(j,status="error",tried=tried); save(); return
    if best.get('status')!="ok":
        best['status']="check"; best['tried']=tried
        # keep the last take's audio as the file (best-effort)
        for f in sorted(os.listdir("aud")):
            if f.startswith(j['id']+".mp3.try"): os.replace("aud/"+f,out)
    for f in os.listdir("aud"):
        if f.startswith(j['id']+".mp3.try"): os.remove("aud/"+f)
    man[j['id']]=best; save()
def phase(lst):
    with cf.ThreadPoolExecutor(3) as ex: list(ex.map(make,lst))
phase([j for j in jobs if j['kind']!="token"]+[j for j in jobs if j['kind']=="token"])
phase(slow)
print("DONE",sum(1 for v in man.values() if v['status']=="ok"),"ok",sum(1 for v in man.values() if v['status']!="ok"),"not ok")
