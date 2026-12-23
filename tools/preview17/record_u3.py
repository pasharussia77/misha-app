import os,sys,json,hashlib,shutil
os.environ["EL"]=open("/root/.elevenlabs_key").read().strip(); os.environ["OAI"]=open("/root/.openai_key").read().strip()
sys.path.insert(0,"/home/claude/misha-app/tools/vox")
import lib as V
V.VOICES.update({"misha":("rSfuQoQ3FY8SVKeraMAp",0.35,False),"tima":("drOVtcvHhJKNEXv5h1l5",0.45,True),"mama":("PZhi1QpQl0Z9H9WfRfYS",0.5,False),"papa":("0BcDz9UPwL3MpsnTeUlO",0.5,False)})
L=[("teacher","Я хочу́ сыр.",None),("teacher","Ма́ма, ты хо́чешь я́блоко?",None),("teacher","Па́па, ты хо́чешь чай?",None),("teacher","Я хочу́ хлеб и молоко́.",None),
("teacher","Нет, это не молоко́. Это сок.",None),("teacher","Ма́ма, это не мяч! Это я́блоко!",None),
("tima","Чай? Нет, спаси́бо. Я хочу́ сок и я́блоко.","Привет, Миша!"),("mama","Ми́ша, ты хо́чешь хлеб и сыр?","Доброе утро!"),("papa","Это не сыр. Это хлеб. Вку́сно!","Привет, Миша!"),
("misha","Это не дом. Это шко́ла!","Привет, Тима!"),("teacher","Я хочу́ хлеб.",None),("teacher","Я хочу́ молоко́.",None),
("misha","Сыр? Это вку́сно!","Привет! Что ты хочешь?"),("misha","Хлеб и сыр? Вку́сно!","Привет! Что ты хочешь?"),("misha","Сок? И я хочу́ сок!","Привет! Что ты хочешь?"),("misha","Молоко́? Да!","Привет! Что ты хочешь?"),
("misha","А чай хо́чешь?","Это вкусно!"),("misha","Вот чай!","А хочешь чай?"),("misha","Нет? А я хочу́ чай!","Хочешь пить?"),("misha","Я хочу́ хлеб, сыр и чай.","Привет, мама!")]
O="/home/claude/u3rec/"; log=json.load(open(O+"log.json")) if os.path.exists(O+"log.json") else {}
only=[int(x) for x in sys.argv[1].split(",")] if len(sys.argv)>1 else range(1,21); start=int(sys.argv[2]) if len(sys.argv)>2 else 0
for i in only:
    role,text,prev=L[i-1]; sent=V.strip(text); cid=hashlib.md5(f"u3|{role}|{text}".encode()).hexdigest()[:12]
    for n in range(start,start+3):
        seed=V.seed_of(role,sent,n); b,rid=V.tts(role,sent,seed,prev); flag=V.process(b,role,O+cid+".mp3"); h=V.whisper(O+cid+".mp3"); ok=V.same(h,sent) and not flag
        print(i,role,sent,"|",h,"| %.2fs"%V.dur(O+cid+".mp3"),flag,"OK" if ok else "RETRY",flush=True)
        log[str(i)]=dict(role=role,lang="ru",text=text,text_sent=sent,previous_text=prev,voice_id=V.VOICES[role][0],model=V.MODEL,stability=V.VOICES[role][1],seed=seed,request_id=rid,clip_id=cid,date="2026-12-21",note="Unit 3 preview",ok=ok)
        if ok: break
json.dump(log,open(O+"log.json","w"),ensure_ascii=False,indent=1)
