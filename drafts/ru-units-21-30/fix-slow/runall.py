import json,sys
sys.path.insert(0,'/home/claude/fix'); import regen as R
rows={r[0]:r for r in json.load(open('/home/claude/segs.json'))}
nd=lambda f: rows[f][2]
S=lambda fid,send,exp,**k: dict(fid=fid,role='teacher_slow',send=send,expect=exp,ref=nd(fid),**k)
N=lambda fid,send,exp: dict(fid=fid,role='teacher',send=send,expect=exp,ref=None,maxdur=4.2)
b0=R.bal(); print('used before',b0,flush=True)
jobs=[
 S('s_22_12','Это вопрос. Где ответ?',['Это вопрос. Где ответ?']),
 S('s_24_1','Куда ты идёшь?',['Куда ты идёшь?']),
 S('s_24_2','Я иду в школу.',['Я иду в школу.']),
 S('s_24_9','Тима идёт пешком.',['Тима идёт пешком.']),
 S('s_26_11','Я играл в футбол.',['Я играл в футбол.']),
 S('s_28_2','Это красивая сумка.',['Это красивая сумка.']),
 S('w_pyet','петь.',['петь']),
 N('s_27_10','Ты едешь на... поезде?',['Ты едешь на поезде?']),
 N('s_27_6','Это моя... поездка.',['Это моя поездка.']),
 N('s_29_7','Ты пишешь на... уроке?',['Ты пишешь на уроке?']),
 N('s_30_8','У меня день рождения в... июле.',['У меня день рождения в июле.']),
 N('s_30_9','У меня день рождения в... декабре.',['У меня день рождения в декабре.']),
 N('s_30_10','У меня день рождения в... январе.',['У меня день рождения в январе.']),
 N('s_30_new1','Сейчас осень.',['Сейчас осень.']),
 N('s_30_new2','Сейчас зима.',['Сейчас зима.']),
]
best={}
for j in jobs:
    j['attempts']=5 if j['role']=='teacher_slow' else 3
    r=R.one(j,attempts=j['attempts']); best[(j['fid'],j['role'])]=r
# slow versions for emphasis items and the two new sentences, referenced to the new normal clip

def newdur(fid):
    ok=[x for x in best[(fid,'teacher')] if x['ok']]; return ok[-1]['dur'] if ok else None
for fid,send,exp in [('s_27_10','Ты едешь на... поезде?',['Ты едешь на поезде?']),('s_29_7','Ты пишешь на... уроке?',['Ты пишешь на уроке?']),('s_30_new1','Сейчас осень.',['Сейчас осень.']),('s_30_new2','Сейчас зима.',['Сейчас зима.'])]:
    ref=newdur(fid) or 1.5
    R.one(dict(fid=fid,role='teacher_slow',send=send,expect=exp,ref=ref),attempts=5)
b1=R.bal(); print('used after',b1,'spent',b1[0]-b0[0],flush=True); print('ALLDONE',flush=True)
