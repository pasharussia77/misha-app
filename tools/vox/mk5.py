import json,base64,subprocess
from lib import VK
d=json.load(open('page_data.json')); m=json.load(open('manifest.json'))
nz=lambda s: VK(s).replace("\u0301","")
def find(txt): return [k for k,v in m.items() if v['role']=='yeva' and nz(v['display'])==nz(txt)][0]
L=[find("Блинчики! Да, хочу! Спасибо, дедушка!"),find("Я уберу со стола.")]
def enc(k,path):
    out=f"/tmp/e_{k}.mp3"; subprocess.run(["ffmpeg","-y","-v","error","-i",path,"-ac","1","-b:a","56k","-ar","32000",out]); d['aud'][k]=base64.b64encode(open(out,"rb").read()).decode()
opts={"orig":"As it is now","1.1":"10% faster","1.2":"20% faster","1.3":"30% faster"}
for j,id in enumerate(L):
    for s in opts:
        if s=="orig": enc(f"y_orig_{j+1}",f"aud/{id}.mp3")
        else:
            out=f"aud/ysp_{id}_{s}.mp3"; subprocess.run(["ffmpeg","-y","-v","error","-i",f"aud/{id}.mp3","-af",f"atempo={s},loudnorm=I=-19:TP=-2:LRA=11","-ac","1","-ar","44100","-b:a","128k",out]); enc(f"y_{s}_{j+1}",out)
d['yv']=opts
json.dump(d,open('page_data5.json','w'),ensure_ascii=False)
t=open('tmpl2.html',encoding='utf-8').read()
sec='''h+=`<section><div class="head"><h2>🏃 Yeva: a little faster?</h2></div><div class="sub">Same voice and pitch, only the speed changes. Line 1: «Блинчики! Да, хочу! Спасибо, дедушка!» Line 2: «Я уберу со стола.» (the new wording, no «А»)</div><div class="aud" style="margin-top:8px">`;
Object.entries(D.yv).forEach(([k,n])=>{h+=`<div class="card ${st.ysp===k?"pick":""}" data-y="${k}"><b>${n}</b><div class="mk"><button data-p="y_${k}_1">▶ Line 1</button><button data-p="y_${k}_2">▶ Line 2</button></div><div class="mk"><button class="g pk ${st.ysp===k?"on":""}" data-pickysp="${k}">${st.ysp===k?"✓ My pick":"Pick this one"}</button></div></div>`});
h+=`</div></section>`;
'''
t=t.replace("D.units.forEach(U=>{\n h+=`<section data-u",sec+"D.units.forEach(U=>{\n h+=`<section data-u",1)
t=t.replace(' if(b.dataset.p){',''' if(b.dataset.pickysp){st.ysp=b.dataset.pickysp;save();document.querySelectorAll("[data-y]").forEach(c=>{const on=c.dataset.y===st.ysp;c.classList.toggle("pick",on);const x=c.querySelector(".pk");x.classList.toggle("on",on);x.textContent=on?"✓ My pick":"Pick this one"});sum();return}
 if(b.dataset.p){''',1)
t=t.replace('["CHRISTMAS VOICES NOTES"','["CHRISTMAS VOICES NOTES","Yeva speed pick: "+(st.ysp?D.yv[st.ysp]:"not chosen yet")',1)
t=t.replace('`${n} to fix`','`Yeva speed: ${st.ysp||"?"} · ${n} to fix`')
t=t.replace('Yeva (Nataly) · NEW','Yeva (Masha)').replace('sasha:"Sasha (Oleg)"','sasha:"Sasha (Oleg, +2.5)"').replace('Grandma (Elena Gromova) · NEW','Grandma (Elena Gromova)')
t=t.replace('Yeva and Grandma are new: please listen to those lines. ','')
open('voices5.html','w',encoding='utf-8').write(t.replace('__DATA__',open('page_data5.json',encoding='utf-8').read()))
