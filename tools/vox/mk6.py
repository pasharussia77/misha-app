import json,base64,subprocess
from lib import VK
d=json.load(open('page_data.json')); m=json.load(open('manifest.json'))
nz=lambda s: VK(s).replace("́","")
def find(txt): return [k for k,v in m.items() if v['role']=='yeva' and nz(v['display'])==nz(txt)][0]
def enc(k,path):
    out=f"/tmp/e_{k}.mp3"; subprocess.run(["ffmpeg","-y","-v","error","-i",path,"-ac","1","-b:a","56k","-ar","32000",out]); d['aud'][k]=base64.b64encode(open(out,"rb").read()).decode()
L=[find("Блинчики! Да, хочу! Спасибо, дедушка!"),find("Я уберу со стола.")]
yo={"orig":"As it is now","1.5":"+1.5 semitones higher","2.5":"+2.5 semitones higher","3.5":"+3.5 semitones higher"}
for j,id in enumerate(L):
    for s in yo:
        if s=="orig": enc(f"y_orig_{j+1}",f"aud/{id}.mp3")
        else:
            R=2**(float(s)/12); out=f"aud/yp_{id}_{s}.mp3"; subprocess.run(["ffmpeg","-y","-v","error","-i",f"aud/{id}.mp3","-af",f"asetrate=44100*{R},aresample=44100,atempo={1/R},loudnorm=I=-19:TP=-2:LRA=11","-ac","1","-ar","44100","-b:a","128k",out]); enc(f"y_{s}_{j+1}",out)
tk=[k for k,v in m.items() if v['role']=='tikhon' and v['display'].startswith('Смета́на!')][0]
so={"cur":("Current: said, not sung","aud/sing_D0.mp3"),"A":("A: singing joyfully","aud/sing_A1.mp3"),"B":("B: stretched, sing-song","aud/sing_B0.mp3"),"C":("C: playful and musical","aud/sing_C1.mp3"),"B15":("B sped up 1.5x (what is in the app now)",f"aud/{tk}.mp3")}
for k,(n,f) in so.items(): enc("t_"+k,f)
d['yv']=yo; d['tv']={k:v[0] for k,v in so.items()}
json.dump(d,open('page_data6.json','w'),ensure_ascii=False)
t=open('tmpl2.html',encoding='utf-8').read()
sec='''h+=`<section><div class="head"><h2>🎶 Tikhon: «Сметана! Сметана! Сметана!»</h2></div><div class="sub">The four choices again, plus B at the speed it has in the app now.</div><div class="aud" style="margin-top:8px">`;
Object.entries(D.tv).forEach(([k,n])=>{h+=`<div class="card ${st.tv===k?"pick":""}" data-t="${k}"><b>${n}</b><div class="mk"><button data-p="t_${k}">▶ Play</button></div><div class="mk"><button class="g pk ${st.tv===k?"on":""}" data-pickt="${k}">${st.tv===k?"✓ My pick":"Pick this one"}</button></div></div>`});
h+=`</div></section><section><div class="head"><h2>🧒 Yeva: pitch a little higher?</h2></div><div class="sub">Same speed, higher voice colour, like with Sasha. Line 1: «Блинчики! Да, хочу! Спасибо, дедушка!» Line 2: «Я уберу со стола.»</div><div class="aud" style="margin-top:8px">`;
Object.entries(D.yv).forEach(([k,n])=>{h+=`<div class="card ${st.ysp===k?"pick":""}" data-y="${k}"><b>${n}</b><div class="mk"><button data-p="y_${k}_1">▶ Line 1</button><button data-p="y_${k}_2">▶ Line 2</button></div><div class="mk"><button class="g pk ${st.ysp===k?"on":""}" data-pickysp="${k}">${st.ysp===k?"✓ My pick":"Pick this one"}</button></div></div>`});
h+=`</div></section>`;
'''
t=t.replace("D.units.forEach(U=>{\n h+=`<section data-u",sec+"D.units.forEach(U=>{\n h+=`<section data-u",1)
pk=lambda a,b,c,key:f''' if(b.dataset.{a}){{st.{b}=b.dataset.{a};save();document.querySelectorAll("[data-{c}]").forEach(c=>{{const on=c.dataset.{c}===st.{b};c.classList.toggle("pick",on);const x=c.querySelector(".pk");x.classList.toggle("on",on);x.textContent=on?"✓ My pick":"Pick this one"}});sum();return}}
'''
t=t.replace(' if(b.dataset.p){',pk("pickt","tv","t",0)+pk("pickysp","ysp","y",0)+' if(b.dataset.p){',1)
t=t.replace('["CHRISTMAS VOICES NOTES"','["CHRISTMAS VOICES NOTES","Tikhon sour cream pick: "+(st.tv?D.tv[st.tv]:"not chosen yet"),"Yeva pitch pick: "+(st.ysp?D.yv[st.ysp]:"not chosen yet")',1)
t=t.replace('`${n} to fix`','`Tikhon: ${st.tv||"?"} · Yeva: ${st.ysp||"?"} · ${n} to fix`')
t=t.replace('Yeva (Nataly) · NEW','Yeva (Masha)').replace('sasha:"Sasha (Oleg)"','sasha:"Sasha (Oleg, +2.5)"').replace('Grandma (Elena Gromova) · NEW','Grandma (Elena Gromova)').replace('Yeva and Grandma are new: please listen to those lines. ','')
open('voices6.html','w',encoding='utf-8').write(t.replace('__DATA__',open('page_data6.json',encoding='utf-8').read()))
