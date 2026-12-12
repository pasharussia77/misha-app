import json,base64,subprocess,os,re,sys
sys.path.insert(0,'/home/claude/vox')
from lib import VK
d=json.load(open('xm.json')); man=json.load(open('manifest.json')); idx=json.load(open('/home/claude/misha-app/voices/ru/index.json'))['clips']
byk={(v['role'],VK(v['display'])):k for k,v in man.items()}
def file_for(role,display):
    k=byk.get((role,VK(display)))
    if k: return k,f"aud/{k}.mp3",man[k]['status']
    i=idx.get(role,{}).get(VK(display))
    if i: return i,f"/home/claude/misha-app/voices/ru/{i}.mp3","old"
    return None,None,None
AUD={}
def b64(id,path):
    if id in AUD: return
    out=f"/tmp/p_{id}.mp3"; subprocess.run(["ffmpeg","-y","-v","error","-i",path,"-ac","1","-b:a","56k","-ar","32000",out]); AUD[id]=base64.b64encode(open(out,"rb").read()).decode()
units=[]
for u,x in d.items():
    L=[]
    for i,l in enumerate(x['lines']):
        id,f,st=file_for(l['who'],l['t'])
        if id: b64(id,f)
        L.append(dict(who=l['who'],t=l['t'],e=l['e'],a=id,st=st))
    W=[]
    for kind,items in (("word",[(w['ru'],w['en']) for w in x['words']]),("sentence",[(s['ru'],s['en']) for s in x['sentences']])):
        for ru,en in items:
            n,fn,sn=file_for("teacher",ru); s,fs,ss=file_for("teacher_slow",ru)
            if n: b64(n,fn)
            if s: b64(s,fs)
            W.append(dict(k=kind,t=ru,e=en,n=n,s=s,st=sn if sn!="old" else ("check" if ss=="check" else "ok")))
    units.append(dict(u=int(u),title=x['title'],lines=L,items=W))
chk=[v['display'] for v in man.values() if v['status']!='ok']
json.dump(dict(units=units,aud=AUD,chk=chk),open('page_data.json','w'),ensure_ascii=False)
print(len(AUD),"clips",sum(len(v) for v in AUD.values())//1024,"KB b64")
