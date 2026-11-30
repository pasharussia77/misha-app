import json,sys
sys.path.insert(0,'/home/claude/fix'); import regen as R
rows={r[0]:r for r in json.load(open('/home/claude/segs.json'))}
log0=json.load(open('/home/claude/fix/regen/gen-log-fix.json'))
newn=lambda fid:[x for x in log0 if x['fid']==fid and x['role']=='teacher' and x['ok']][-1]['dur']
b0=R.bal(); print('used before',b0,flush=True)
off=20
N=lambda fid,send,exp: dict(fid=fid,role='teacher',send=send,expect=exp,ref=None,maxdur=4.2,off=off)
def S(fid,send,exp,ref,**k): return dict(fid=fid,role='teacher_slow',send=send,expect=exp,ref=ref,off=off,**k)
nres={}
nres['s_29_7']=R.one(N('s_29_7','Ты пишешь... на уроке?',['Ты пишешь на уроке?']),3)
nres['s_22_4']=R.one(N('s_22_4','Чей это... телефон?',['Чей это телефон?']),3)
def nd(fid):
    ok=[x for x in nres[fid] if x['ok']]; return ok[-1]['dur'] if ok else 2.0
jobs=[
 S('s_22_12','Это вопрос. Где ответ?',['Это вопрос. Где ответ?'],rows['s_22_12'][2],maxratio=2.4),
 S('s_24_1','Куда ты идёшь?',['Куда ты идёшь?'],rows['s_24_1'][2],maxratio=2.4),
 S('s_27_10','Ты едешь на поезде?',['Ты едешь на поезде?'],newn('s_27_10'),maxratio=2.4),
 S('w_staryy','старый.',['старый'],rows['w_staryy'][2],maxratio=2.6),
 S('s_30_new2','Сейчас зима.',['Сейчас зима.'],newn('s_30_new2'),maxratio=2.6,lastmin=0.3),
 S('s_30_9','У меня день рождения в... декабре.',['У меня день рождения в декабре.'],newn('s_30_9'),maxratio=2.4),
 S('s_29_7','Ты пишешь... на уроке?',['Ты пишешь на уроке?'],nd('s_29_7'),maxratio=2.6),
 S('s_22_4','Чей это... телефон?',['Чей это телефон?'],nd('s_22_4'),maxratio=2.6),
]
for j in jobs: R.one(j,attempts=7)
b1=R.bal(); print('used after',b1,'spent',b1[0]-b0[0],flush=True); print('ALLDONE',flush=True)
