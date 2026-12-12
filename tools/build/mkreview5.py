import json,html,unicodedata
d=json.load(open('xm_dump.json',encoding='utf-8'))
R=lambda s:s.replace("'","́")
WHO={'tikhon':'Тихон','yeva':'Ева','sasha':'Саша','babushka':'Бабушка','dedushka':'Дедушка'}
COL={'tikhon':'#3C7DD9','yeva':'#D6558B','sasha':'#2E8B75','babushka':'#8A5A3B','dedushka':'#5C6B3A'}
stories=[]
titlesA=["Dialogue at breakfast","Dialogue at lunch","Dialogue at dinner","Dialogue after dinner"]
for t,s in zip(titlesA,d['units']['1']['stories']):
    stories.append((t,[(l['who'],l['ru'],l['en']) for l in s if 'q' not in l]))
B=[("Dialogue: Christmas greetings",[
 ("babushka","Са'ша, Е'ва, Тихо'н, с Рождество'м!","Sasha, Yeva, Tikhon, Merry Christmas!"),
 ("sasha","Ба'бушка, де'душка, с Рождество'м!","Grandma, Grandpa, Merry Christmas!")]),
 ("Dialogue: presents",[
 ("tikhon","Что э'то? Э'то пода'рки?","What’s this? Are these presents?"),
 ("babushka","Да, э'то пода'рки! Вот твой пода'рок, Тихо'н.","Yes, these are presents! Here’s your present, Tikhon."),
 ("tikhon","Спаси'бо, ба'бушка! Отли'чно!","Thank you, Grandma! Great!"),
 ("yeva","А э'то мой пода'рок?","And is this my present?"),
 ("babushka","Да, Е'ва.","Yes, Yeva."),
 ("yeva","Спаси'бо, ба'бушка!","Thank you, Grandma!"),
 ("sasha","Де'душка, большо'е спаси'бо!","Grandpa, thank you so much!")]),
 ("Dialogue: New Year",[
 ("sasha","Ба'бушка, де'душка, с Но'вым го'дом!","Grandma, Grandpa, Happy New Year!"),
 ("babushka","Спаси'бо, Са'ша!","Thank you, Sasha!"),
 ("yeva","Де'душка, поздравля'ю!","Grandpa, congratulations!"),
 ("dedushka","Спаси'бо, Е'ва! С Но'вым го'дом!","Thank you, Yeva! Happy New Year!"),
 ("tikhon","Ба'бушка, я голо'дный!","Grandma, I’m hungry!"),
 ("babushka","Хорошо', вот бли'нчики. Хо'чешь?","OK, here are pancakes. Want some?"),
 ("tikhon","Да, хочу'! Спаси'бо, ба'бушка!","Yes, please! Thank you, Grandma!")]),
 ("Dialogue at Christmas dinner",[
 ("sasha","Ба'бушка, э'то голубцы'?","Grandma, are these stuffed cabbage rolls?"),
 ("babushka","Да, Са'ша. И вот борщ.","Yes, Sasha. And here’s borscht."),
 ("tikhon","Ба'бушка, я не хочу' борщ! Я хочу' конфе'ты!","Grandma, I don’t want borscht! I want candy!"),
 ("babushka","Нет, Тихо'н. Вот борщ.","No, Tikhon. Here’s borscht."),
 ("tikhon","Борщ? А конфе'ты?","Borscht? What about candy?"),
 ("yeva","Куша'й борщ. Конфе'ты пото'м.","Eat your borscht. Candy comes later."),
 ("tikhon","Я сейча'с хочу' конфе'ты!","I want candy now!"),
 ("tikhon","Е'ва, у тебя' есть конфе'ты?","Yeva, do you have candy?"),
 ("yeva","Есть.","I do."),
 ("tikhon","Дава'й поменя'емся. Бери' мой борщ и дай мне конфе'ты.","Let’s swap. Take my borscht and give me candy."),
 ("yeva","Нет, я уже' наела'сь.","No, I’m already full."),
 ("dedushka","Вот конфе'ты, Тихо'н.","Here’s your candy, Tikhon."),
 ("tikhon","Спаси'бо, де'душка!","Thank you, Grandpa!"),
 ("babushka","Де'душка, ты не молоде'ц!","Grandpa, you’re not well done! (Grandma scolds him)"),
 ("tikhon","Де'душка молоде'ц!","Grandpa is awesome!"),
 ("yeva","А ба'бушка у'мница!","And Grandma is clever!")])]
stories+=B
NEWP={"Дедушка, большое спасибо!","Кушай борщ. Конфеты потом.","Я сейчас хочу конфеты!","Ева, у тебя есть конфеты?","Есть.","Давай поменяемся. Бери мой борщ и дай мне конфеты.","Нет, я уже наелась."}
EDIT={
 "Борщ? Нет, Тихон. Это каша.":("babushka","Борщ? Хорошо'. Подожди', э'то не борщ, э'то ка'ша.","Borscht? OK. Wait, this is not borscht, this is kasha."),
 "Каша очень вкусная!":("tikhon","А ка'ша то'же о'чень вку'сная!","And the kasha is also so yummy!"),
 "Вот блинчики и сметана. Хочешь, Тихон?":("dedushka","Вот бли'нчики и смета'на. Хо'чешь, Е'ва?","Here are pancakes and sour cream. Want some, Yeva?"),
 "Блинчики! Да, хочу! Спасибо, дедушка!":("yeva","Бли'нчики! Да, хочу'! Спаси'бо, де'душка!","Pancakes! Yes, please! Thank you, Grandpa!"),
 "Тихон, это суп, не сметана!":("babushka","Тихо'н, э'то суп, а не смета'на!","Tikhon, this is soup, not sour cream!"),
 "Привет! Что это?":("dedushka","Что э'то?","What’s this?"),
 "Спасибо, бабушка! Отлично!":("tikhon","Спаси'бо, ба'бушка! О'чень кла'ссно!","Thank you, Grandma! So cool!"),
}
data=[];n=0
for si,(t,ls) in enumerate(stories):
    unit="Unit A: At Grandma’s table" if si<4 else "Unit B: Merry Christmas!"
    for who,ru,en in ls:
        plain=ru.replace("'","").replace("\u0301","")
        ch=plain in NEWP
        if plain in EDIT: who,ru,en=EDIT[plain]; ch=True
        n+=1; ru=R(ru) if "'" in ru else ru
        data.append({"id":n,"story":t,"unit":unit,"who":who,"name":WHO[who],"col":COL[who],"ru":ru,"en":en,"ch":ch})
J=json.dumps(data,ensure_ascii=False)
page='''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Christmas special: line-by-line review</title>
<meta name="claude:search" content="A line-by-line review page for short Russian dialogues about family meals and Christmas. Each phrase has Good, Fix and Remove buttons and a box for a correction, and one button copies all notes. Cream cards with coloured speaker tags.">
<style>
*{box-sizing:border-box}body{font-family:system-ui,sans-serif;background:#FBF5EA;color:#3A2A1F;margin:0;padding:0 0 90px}
header{position:sticky;top:0;background:#B5352E;color:#fff;padding:10px 14px;z-index:5;box-shadow:0 2px 6px rgba(0,0,0,.2)}header h1{font-size:18px;margin:0 0 4px}header .cnt{font-size:13px;opacity:.95;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
header button{border:0;border-radius:10px;padding:6px 10px;font:inherit;font-size:13px;font-weight:700;background:#fff;color:#B5352E}
main{max-width:720px;margin:auto;padding:0 12px}h2{margin:26px 0 4px;font-size:16px;color:#fff;background:#1F7A4D;padding:8px 12px;border-radius:12px}h2.a{background:#B5352E}.u{margin:20px 0 -14px;color:#86705E;font-size:13px;font-weight:700}
.card{background:#fff;border:2px solid #EADCC6;border-radius:16px;padding:10px 12px;margin:10px 0}.card.good{border-color:#1F7A4D;background:#F1FAF3}.card.fix{border-color:#E0A21B;background:#FFF8E6}.card.rm{border-color:#B5352E;background:#FDEEEC}.card.rm .ru{text-decoration:line-through;opacity:.6}
.chg{background:#E0A21B;color:#fff;font-weight:800;border-radius:8px;padding:2px 8px}.top{display:flex;gap:8px;align-items:center;font-size:12px;color:#86705E}.who{color:#fff;font-weight:700;border-radius:8px;padding:2px 8px}.ru{font-size:21px;font-weight:700;margin:6px 0 2px}.en{font-size:14px;color:#86705E}
.btns{display:flex;gap:6px;margin-top:8px}.btns button{flex:1;border:2px solid #E2C98A;background:#fff;border-radius:12px;padding:8px 4px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}
.btns .play{flex:none;width:46px}.btns .on.g{background:#1F7A4D;color:#fff;border-color:#1F7A4D}.btns .on.f{background:#E0A21B;color:#fff;border-color:#E0A21B}.btns .on.r{background:#B5352E;color:#fff;border-color:#B5352E}
textarea{width:100%;margin-top:8px;border:2px solid #E2C98A;border-radius:10px;padding:8px;font:inherit;font-size:15px;min-height:54px;display:none}.card.fix textarea,.card.rm textarea{display:block}
.bar{position:fixed;left:0;right:0;bottom:0;background:#fff;border-top:2px solid #EADCC6;padding:10px 12px;display:flex;gap:8px;z-index:6}.bar button{flex:1;border:0;border-radius:12px;padding:12px;font:inherit;font-weight:800;font-size:15px;background:#1F7A4D;color:#fff}.bar button.s{background:#EADCC6;color:#3A2A1F}
#out{display:none;max-width:720px;margin:14px auto;padding:0 12px}#out textarea{display:block;min-height:260px;font-size:14px}
</style></head><body>
<header><h1>🎄 Christmas special: review every line</h1><div class="cnt"><span id="k1">0 good</span><span id="k2">0 to fix</span><span id="k3">0 to remove</span><span id="k4"></span></div></header>
<main id="m"></main>
<div id="out"><p><b>Your notes</b> (tap Copy, then paste them in the chat):</p><textarea id="ta" readonly></textarea></div>
<div class="bar"><button class="s" id="flag">Show only marked</button><button id="cp">Copy my notes</button></div>
<script>
const D=__DATA__;let st={};try{st=JSON.parse(localStorage.getItem("xmrev5")||"{}")}catch(e){}
const save=()=>{try{localStorage.setItem("xmrev5",JSON.stringify(st))}catch(e){}};
const strip=s=>s.replace(/\\u0301/g,"");
function say(t){try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(strip(t));u.lang="ru-RU";u.rate=.85;speechSynthesis.speak(u)}catch(e){}}
function render(){const m=document.getElementById("m");let h="",lastS="",lastU="";
 for(const x of D){ if(x.unit!==lastU){h+=`<div class="u">${x.unit}</div>`;lastU=x.unit}
  if(x.story!==lastS){h+=`<h2 class="${x.unit[5]=='A'?'a':''}">${x.story}</h2>`;lastS=x.story}
  const s=st[x.id]||{};const k=s.m||"";
  h+=`<div class="card ${k}" id="r${x.id}" data-id="${x.id}"><div class="top"><span>#${x.id}</span><span class="who" style="background:${x.col}">${x.name}</span>${x.ch?'<span class="chg">edited</span>':""}</div><div class="ru">${x.ru}</div><div class="en">${x.en}</div>
  <div class="btns"><button class="play" data-a="p">🔊</button><button class="${k=='good'?'on g':''}" data-a="good">👍 Good</button><button class="${k=='fix'?'on f':''}" data-a="fix">✏️ Fix</button><button class="${k=='rm'?'on r':''}" data-a="rm">🗑 Remove</button></div>
  <textarea data-t="1" placeholder="${k=='rm'?'Why remove? (optional)':'How should it say? Write the new line or what to change'}">${(s.t||"").replace(/</g,"&lt;")}</textarea></div>`}
 m.innerHTML=h;count()}
function count(){const v=Object.values(st);k1.textContent=v.filter(a=>a.m=="good").length+" good";k2.textContent=v.filter(a=>a.m=="fix").length+" to fix";k3.textContent=v.filter(a=>a.m=="rm").length+" to remove";k4.textContent=(D.length-v.filter(a=>a.m).length)+" not marked yet"}
document.getElementById("m").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const c=b.closest(".card"),id=c.dataset.id,a=b.dataset.a,x=D.find(z=>z.id==id);
 if(a=="p"){say(x.ru);return}
 st[id]=st[id]||{};st[id].m=st[id].m==a?"":a;save();const keep=document.getElementById("r"+id).querySelector("textarea").value;st[id].t=keep||st[id].t;save();render();
 const t=document.querySelector("#r"+id+" textarea");if(t&&getComputedStyle(t).display!="none")t.focus()});
document.getElementById("m").addEventListener("input",e=>{if(!e.target.dataset.t)return;const id=e.target.closest(".card").dataset.id;st[id]=st[id]||{};st[id].t=e.target.value;save()});
let only=false;flag.onclick=()=>{only=!only;flag.textContent=only?"Show all":"Show only marked";document.querySelectorAll(".card").forEach(c=>{const s=st[c.dataset.id]||{};c.style.display=(only&&!s.m)?"none":""})};
function notes(){const L=["MY REVIEW 4 OF THE CHRISTMAS SPECIAL LINES",""];const grp=(k,t)=>{const a=D.filter(x=>(st[x.id]||{}).m==k);if(!a.length)return;L.push(t+":");a.forEach(x=>{const s=st[x.id];L.push(`#${x.id} [${x.story}] ${x.name}: ${strip(x.ru)}`+(s.t?`\\n    -> ${s.t}`:""))});L.push("")};
 grp("rm","REMOVE ENTIRELY");grp("fix","CORRECT");const g=D.filter(x=>(st[x.id]||{}).m=="good").map(x=>"#"+x.id);if(g.length)L.push("GOOD AS IS: "+g.join(", "));const u=D.filter(x=>!(st[x.id]||{}).m).length;if(u)L.push("","NOT MARKED: "+u+" lines");return L.join("\\n")}
cp.onclick=async()=>{const t=notes();ta.value=t;out.style.display="block";ta.select();try{await navigator.clipboard.writeText(t);cp.textContent="Copied ✓"}catch(e){cp.textContent="Press and hold the text to copy"}setTimeout(()=>cp.textContent="Copy my notes",2500);out.scrollIntoView({behavior:"smooth"})};
render();
</script></body></html>'''.replace("__DATA__",J)
open('review5.html','w',encoding='utf-8').write(page); print(n,len(page))
