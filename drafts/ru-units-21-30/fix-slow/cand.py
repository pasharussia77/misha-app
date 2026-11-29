import json,os,subprocess,re,sys,unicodedata,difflib
sys.path.insert(0,'/home/claude/fix'); from wh import whisper
base='/home/claude/app/drafts/ru-units-21-30/'
rows={r[0]:r for r in json.load(open('/home/claude/segs.json'))}
d=json.load(open(base+'gen-log-ws.json'))
slow={('w_' if x['kind']=='word' else 's_')+x['key']:x for x in d if x['role']=='teacher_slow'}
ids=open('/home/claude/fix/doubled.txt').read().split()
def norm(t): return re.sub(r'[^а-яa-z ]','',unicodedata.normalize('NFC',t).lower().replace('ё','е').replace('\u0301','')).split()
def sim(a,b): return difflib.SequenceMatcher(None,' '.join(norm(a)),' '.join(norm(b))).ratio()
def cands(fid):
    r=rows[fid]; nd=r[2]; segs=r[8]; dur=r[4]; out=[]
    for i in range(len(segs)):
        for j in range(i,len(segs)):
            a=max(0,segs[i][0]-0.12); b=min(dur,segs[j][1]+0.22); L=b-a
            if 1.3*nd<=L<=3.0*nd: out.append((round(a,2),round(b,2)))
    return out
if __name__=='__main__':
    plan={fid:cands(fid) for fid in ids}
    n=sum(len(v) for v in plan.values()); print('candidates',n,'est minutes',round(sum(b-a for v in plan.values() for a,b in v)/60,1))
    if len(sys.argv)>1 and sys.argv[1]=='run':
        res={}
        for fid in ids:
            src=base+'ws-audio/'+os.path.basename(slow[fid]['file']); exp=slow[fid]['display']; res[fid]=[]
            for k,(a,b) in enumerate(plan[fid]):
                o=f'/home/claude/fix/c_{fid}_{k}.mp3'
                subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(a),'-to',str(b),'-i',src,'-af',f'afade=t=in:d=0.03,afade=t=out:st={max(0,b-a-0.08):.2f}:d=0.08','-ac','1','-ar','24000','-b:a','64k',o],check=True)
                t=whisper(o,words=False).get('text','')
                res[fid].append({'a':a,'b':b,'file':o,'heard':t,'sim':round(sim(t,exp),3)})
            json.dump(res,open('/home/claude/fix/cand_res.json','w'),ensure_ascii=False)
        print('done')
