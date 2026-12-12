/* ---------- 🎄 Seasonal specials (hidden behind a grown-up code) ----------
   One entry per special. To hide a special for good set on:false (or give it from/to dates, "MM-DD", every year).
   A new special = a new entry here + its own content set (see XM_UNITS below) + its own course id.
   Each special keeps its own progress for every learner, separate from the Russian and Spanish courses. */
const SEASONALS = [
  {id:"xmas", course:"xm", on:true, label:"Christmas special", emoji:"🎄", code:"", from:null, to:null}
];
function seasonActive(s){
  if (!s || !s.on) return false;
  if (s.from && s.to){
    const d = new Date(), m = String(d.getMonth()+1).padStart(2,"0") + "-" + String(d.getDate()).padStart(2,"0");
    return s.from <= s.to ? (m >= s.from && m <= s.to) : (m >= s.from || m <= s.to);   /* a window may wrap over New Year */
  }
  return true;
}
const COURSES_SYNC = () => ["ru", "es", ...SEASONALS.map(s => s.course)];          /* every course that has saved progress */
const COURSES_ALL = () => ["ru", "es", ...SEASONALS.filter(seasonActive).map(s => s.course)];   /* courses shown to grown-ups */
const seasonOf = course => SEASONALS.find(s => s.course === course);
const SEASON_ICON = {xm:"🎄"};
const SPARKS = [[8,6,0,2.6,15,"✦"],[88,10,.7,3.1,11,"✧"],[20,24,1.5,2.4,10,"✦"],[78,34,.3,3.4,16,"✦"],[6,48,2.1,2.8,12,"✧"],[90,58,1.1,2.5,10,"✦"],[30,66,.5,3.2,14,"✧"],[72,78,1.9,2.7,15,"✦"],[12,90,1.3,3,11,"✦"],[84,94,.2,2.9,13,"✧"],[48,40,2.4,3.3,9,"✦"],[52,14,1.7,2.6,9,"✧"]];
function seasonTabsHTML(){
  if (COURSE === "xm") return "";
  return SEASONALS.filter(seasonActive).map(s => `<button class="seasontab ${esc(s.id)}" data-season="${esc(s.id)}" aria-label="${esc(s.label)}${s.code ? ", grown-ups only" : ""}">
    ${SPARKS.map(([x,y,d,t,z,ch]) => `<i class="sp" aria-hidden="true" style="left:${x}%;top:${y}%;animation-delay:${d}s;animation-duration:${t}s;font-size:${z}px">${ch}</i>`).join("")}
    <span class="em">${s.emoji}</span><span class="tx">${esc(s.label)}</span></button>`).join("");
}
function wireSeasonTabs(){
  app.querySelectorAll("[data-season]").forEach(b => b.onclick = () => { sfx.tap(); seasonGate(SEASONALS.find(s => s.id === b.dataset.season)); });
}
/* the code box: only digits count, so "7791" and "$7791" both open it */
function seasonGate(s){
  if (!s) return;
  if (!s.code){ sfx.good(); enterSeason(s); return; }   /* open to everyone; set a code to lock a season again */
  const bg = document.createElement("div"); bg.className = "seasongate";
  bg.innerHTML = `<div class="sgbox" role="dialog" aria-label="Grown-ups only"><div class="sgem">${s.emoji}</div><h3>${esc(s.label)}</h3><p>Grown-ups only. Enter the code.</p>
    <input id="sgIn" type="password" inputmode="numeric" autocomplete="off" maxlength="12" aria-label="Code"><div class="sgerr" id="sgErr" aria-live="polite"></div>
    <div class="sgrow"><button class="btn ghost" id="sgNo">Cancel</button><button class="btn" id="sgOk">Open</button></div></div>`;
  document.body.appendChild(bg);
  const inp = bg.querySelector("#sgIn"), err = bg.querySelector("#sgErr");
  const close = () => bg.remove();
  const tryIt = () => {
    if (inp.value.replace(/\D/g, "") === s.code){ close(); sfx.good(); enterSeason(s); }
    else { err.textContent = "That is not the code."; inp.value = ""; bg.querySelector(".sgbox").classList.remove("shake"); void bg.offsetWidth; bg.querySelector(".sgbox").classList.add("shake"); sfx.bad(); }
  };
  bg.querySelector("#sgOk").onclick = tryIt; bg.querySelector("#sgNo").onclick = close;
  inp.onkeydown = e => { if (e.key === "Enter") tryIt(); };
  bg.onclick = e => { if (e.target === bg) close(); };
  setTimeout(() => { try { inp.focus(); } catch(_){} }, 80);
}
const LEVELS_NORMAL = LEVELS.map(l => l.lessons), LEVELS_XM = [1, 3, 1, 1, 1];   /* a special: one unit per dialogue */
const LEVEL_META_NORMAL = LEVELS.map(l => ({title:l.title, icon:l.icon})), LEVEL_META_XM = [{title:"Dialogue", icon:"💬"}, {title:"New words", icon:"✨"}, {title:"Hear & repeat", icon:"👂"}, {title:"Say it", icon:"🎙️"}, {title:"Unit review", icon:"🏆"}];
function setLevelCounts(c){ const a = c === "xm" ? LEVELS_XM : LEVELS_NORMAL, m = c === "xm" ? LEVEL_META_XM : LEVEL_META_NORMAL; LEVELS.forEach((l, i) => { l.lessons = a[i]; l.title = m[i].title; l.icon = m[i].icon; }); }
function enterSeason(s){
  if (!P.current) return;
  try { save(); } catch(_){}
  const C = COURSES[s.course]; if (!C) return;
  L = null; COURSE = s.course; CC = "ru"; CONTENT = s.course;
  UNITS = C.units; UNIT_IDS = C.unitIds; ALLWORDS = UNIT_IDS.flatMap(u => UNITS[u].words); ALLSENT = UNIT_IDS.flatMap(u => UNITS[u].sentences);
  GLOSS = C.gloss; LETTERS = C.letters; ABC = C.abc; ALPHA = C.alpha; ITEMS = C.items; SHOP_LINE = C.shopLine; WHO = C.who;
  setLevelCounts(s.course);
  S = withAz(loadS(P.current, s.course));
  if (S.xmLayout !== 2){ UNIT_IDS.forEach(u => delete S[doneKey(u)]); delete S.resume; S.xmLayout = 2; }   /* the course was rebuilt around dialogues */
  if (!S.xmInit){ S.xmInit = true; S.alpha = ALPHA.length; S.dayLessons = 0; S.itemsReset1 = true; }
  setUnit(UNIT_IDS[0]); document.body.classList.add("xmode"); save(); home(); window.scrollTo(0, 0);
}
function leaveSeason(){
  if (COURSE !== "xm" && !seasonOf(COURSE)) return;
  try { save(); } catch(_){}
  L = null; COURSE = courseOf(P.current); useCourse(COURSE); setLevelCounts(COURSE);
  S = withAz(loadS(P.current, COURSE)); document.body.classList.remove("xmode"); home(); window.scrollTo(0, 0);
}
const storyTitleNow = () => { const u = UNITS[CU]; return (u.storyTitles && L && u.storyTitles[L.n]) || u.storyTitle; };

/* ---------- 🎄 Christmas special: two units for visiting Grandma and Grandpa ----------
   The story people are the children and the grandparents (not Misha). Everything is taught in the same
   words, sentences, speaking and story circles as the main course. Voices are added later; until then the
   app falls back to the Microsoft or phone voice. */
const R = s => s.replace(/'/g, "́");
const XPIC = {{PICMAP}};
const xw = (id, ru, en, tr, pic) => ({id:"xm_" + id, ru:R(ru), en, tr, pic: pic && XPIC[pic] ? `<img class='wp xm' src='img/${XPIC[pic]}.webp' alt=''>` : ""});
const xs = (ru, en, set, src) => ({ru:R(ru), en, set, src});
const xl = (who, ru, en) => ({who, ru:R(ru), en});
const xq = (q, options, answer) => ({q, options, answer});
/* faces: three frames per character (closed, half open, open); the talking animation swaps them */
const FACE_IMG = {dedushka:"dedushka3"};
const FACE_WHO = ["sasha", "yeva", "tikhon", "babushka", "dedushka"];
const faceHTML = (who, act) => FACE_WHO.includes(who) ? `<span class="xmface${act ? " act" : ""}" data-who="${who}" data-f="0">${[0,1,2].map(k => `<img src="img/xf_${FACE_IMG[who] || who}_${k}.webp" alt="" draggable="false">`).join("")}</span>` : who === "dedushka" ? `<span class="xmav" style="background:none"></span>` : "";
const bodyHTML = (who, act) => FACE_WHO.includes(who) ? `<span class="xmbody xmface${act ? " act" : ""}" data-who="${who}" data-f="0">${[0,1,2].map(k => `<img src="img/xb_${FACE_IMG[who] || who}_${k}.webp" alt="" draggable="false">`).join("")}</span>` : `<span class="xmbody xmoji"></span>`;
Object.assign(AV, {sasha:() => faceHTML("sasha"), yeva:() => faceHTML("yeva"), tikhon:() => faceHTML("tikhon"), babushka:() => faceHTML("babushka"), dedushka:() => faceHTML("dedushka")});
Object.assign(WHO, {sasha:R("Са'ша"), yeva:R("Е'ва"), tikhon:R("Тихо'н"), babushka:R("Ба'бушка"), dedushka:R("Де'душка")});

/* ---------- the words ---------- */
const XW = {};
[
 ["kasha","ка'ша","oatmeal (kasha)","kasha","kasha"], ["borsch","борщ","borscht","borshch","borsch"], ["blinchiki","бли'нчики","little pancakes","blinchiki","blinchiki"],
 ["smetana","смета'на","sour cream","smyetana","smetana"], ["golodny","голо'дный","hungry (boy)","galodny",""], ["golodnaya","голо'дная","hungry (girl)","galodnaya",""],
 ["vkusny","вку'сный","yummy (masc.)","fkoosny",""], ["vkusnaya","вку'сная","yummy (fem.)","fkoosnaya",""], ["podozhdi","подожди'","wait","padazhdi",""],
 ["sup","суп","soup","soop","sup"], ["chyorny_hleb","чёрный хлеб","dark rye bread","chyorny khleb","chyorny_hleb"], ["golubtsy","голубцы'","stuffed cabbage rolls","galubtsy","golubtsy"],
 ["umnitsa","у'мница","clever one, good job","oomnitsa",""], ["hochesh","хо'чешь","you want (do you want)","khocheesh",""], ["naelsya","нае'лся","I’m full (boy)","nayelsya",""],
 ["naelas","наела'сь","I’m full (girl)","nayelas",""], ["molodets","молоде'ц","well done, good job","maladyets",""], ["posuda","посу'да","dishes","pasooda",""],
 ["rozhdestvo","Рождество'","Christmas","razhdistvo","rozhdestvo"], ["podarok","пода'рок","present","padarak","podarok"], ["podarki","пода'рки","presents","padarki","podarki"],
 ["klassno","кла'ссно","cool, awesome","klassna",""], ["bolshoe","большо'е спаси'бо","thank you very much","balshoye spaseeba",""],
 ["novy_god","Но'вый год","New Year","noviy got","novy_god"], ["pozdravlyayu","поздравля'ю","congratulations (I congratulate you)","pazdravlyayu",""], ["kogda","когда'","when","kagda",""],
 ["spat","спать","to sleep","spat",""], ["seychas","сейча'с","now, right now","seychas",""], ["eshche","ещё'","still, yet","yeshchyo",""],
 ["konfety","конфе'ты","candy","kanfyety","konfety"], ["kushay","ку'шай","eat! (say it to one person)","kooshay",""], ["potom","пото'м","later, after","patom",""],
 ["davay","дава'й","let’s, come on","davai",""], ["pomenyaemsya","поменя'емся","let’s swap","pamenyayemsya",""], ["beri","бери'","take!","beri",""],
 ["day","дай","give!","dai",""], ["est","есть","(I) have, there is","yest",""]
].forEach(([id, ru, en, tr, pic]) => XW[id] = xw(id, ru, en, tr, pic));

/* ---------- the seven dialogues: one unit each. A line is who + one or more [Russian, English] sentences ---------- */
const DL = (who, ...p) => ({who, p});
const XM_DIALOGUES = [
 { title:"Breakfast", dtitle:"Dialogue at breakfast", icon:"🥣", cls:"ux1",
   groups:[["kasha","borsch","blinchiki","smetana"], ["golodny","vkusnaya","podozhdi"]],
   lines:[
    DL("tikhon", ["Ба'бушка, я голо'дный!", "Grandma, I’m hungry!"]),
    DL("babushka", ["Хорошо', иди'те ку'шать!", "OK, come and eat!"]),
    DL("tikhon", ["Уже' иду'!", "I’m coming!"]),
    DL("babushka", ["Вот ка'ша.", "Here is kasha."], ["Хо'чешь?", "Do you want some?"]),
    DL("tikhon", ["Нет.", "No."], ["Я хочу' борщ!", "I want borscht!"]),
    DL("babushka", ["Борщ?", "Borscht?"], ["Хорошо'.", "OK."], ["Подожди', э'то не борщ, э'то ка'ша.", "Wait, this isn’t borscht, it’s kasha."]),
    DL("tikhon", ["А ка'ша то'же о'чень вку'сная!", "But kasha is very yummy too!"]),
    DL("yeva", ["И я хочу' ку'шать!", "I want to eat too!"]),
    DL("dedushka", ["Вот бли'нчики и смета'на.", "Here are blinchiki and sour cream."], ["Хо'чешь, Е'ва?", "Do you want some, Yeva?"]),
    DL("yeva", ["Бли'нчики!", "Blinchiki!"], ["Да, хочу'!", "Yes, I do!"], ["Спаси'бо, де'душка!", "Thank you, Grandpa!"])
   ],
   tips:["Boys say «голо'дный». Girls say «голо'дная».", "«Ку'шать» is the friendly home word for “to eat”. Grandmas love it!", "«Вку'сная» goes with «ка'ша», because «ка'ша» is a girl word."] },
 { title:"Lunch", dtitle:"Dialogue at lunch", icon:"🍲", cls:"ux1",
   groups:[["sup","chyorny_hleb","golodnaya","vkusny"]],
   lines:[
    DL("yeva", ["Ба'бушка, я голо'дная!", "Grandma, I’m hungry!"]),
    DL("babushka", ["Хорошо', вот суп.", "OK, here is soup."], ["И вот чёрный хлеб.", "And here is dark bread."]),
    DL("tikhon", ["А смета'на?", "What about sour cream?"]),
    DL("babushka", ["Вот смета'на.", "Here is the sour cream."]),
    DL("tikhon", ["Смета'на! Смета'на! Смета'на!", "Sour cream! Sour cream! Sour cream!"]),
    DL("babushka", ["Ти'хон, э'то суп, а не смета'на!", "Tikhon, this is soup, not sour cream!"]),
    DL("yeva", ["Суп о'чень вку'сный!", "The soup is very yummy!"], ["Спаси'бо, ба'бушка!", "Thank you, Grandma!"]),
    DL("sasha", ["Да!", "Yes!"], ["И чёрный хлеб о'чень вку'сный!", "And the dark bread is very yummy too!"])
   ],
   tips:["«Суп» and «хлеб» are boy words, so we say «вку'сный».", "Say «не» to mean “not”: «э'то не суп»."] },
 { title:"Dinner", dtitle:"Dialogue at dinner", icon:"🥬", cls:"ux1",
   groups:[["golubtsy","umnitsa","hochesh"]],
   lines:[
    DL("dedushka", ["Что э'то?", "What is this?"]),
    DL("babushka", ["Э'то голубцы'.", "These are stuffed cabbage rolls."], ["Хо'чешь?", "Do you want some?"]),
    DL("dedushka", ["Да, хочу'!", "Yes, I do!"]),
    DL("tikhon", ["А э'то борщ?", "Is this borscht?"]),
    DL("babushka", ["Нет, Ти'хон, э'то не борщ.", "No, Tikhon, this isn’t borscht."], ["Э'то голубцы'.", "These are stuffed cabbage rolls."]),
    DL("tikhon", ["Де'душка, я то'же хочу' голубцы'!", "Grandpa, I want stuffed cabbage rolls too!"]),
    DL("dedushka", ["Хорошо'!", "OK!"], ["Вот голубцы', Ти'хон.", "Here are your stuffed cabbage rolls, Tikhon."]),
    DL("yeva", ["Ба'бушка, ты у'мница!", "Grandma, you’re so clever!"], ["О'чень вку'сно!", "It’s so yummy!"]),
    DL("babushka", ["Спаси'бо, Е'ва!", "Thank you, Yeva!"])
   ],
   tips:["«Хо'чешь?» means “Do you want some?”. You say it to one person.", "«Ты у'мница» is a warm “you’re so smart!” for a girl or a woman."] },
 { title:"After dinner", dtitle:"Dialogue after dinner", icon:"🧽", cls:"ux1",
   groups:[["naelsya","naelas","molodets","posuda"]],
   lines:[
    DL("tikhon", ["Я нае'лся!", "I’m full!"]),
    DL("yeva", ["И я наела'сь!", "I’m full too!"], ["О'чень вку'сно, ба'бушка!", "It was so yummy, Grandma!"]),
    DL("sasha", ["Спаси'бо, ба'бушка!", "Thank you, Grandma!"]),
    DL("yeva", ["Я уберу' со стола'.", "I’ll clear the table."]),
    DL("sasha", ["А я помо'ю посу'ду.", "And I’ll wash the dishes."]),
    DL("dedushka", ["А я подмету'!", "And I’ll sweep!"]),
    DL("tikhon", ["Де'душка, ты молоде'ц!", "Grandpa, good job!"]),
    DL("babushka", ["Спаси'бо, Са'ша!", "Thank you, Sasha!"], ["Спаси'бо, Е'ва!", "Thank you, Yeva!"], ["Спаси'бо, де'душка!", "Thank you, Grandpa!"], ["А Ти'хон?", "And Tikhon?"]),
    DL("tikhon", ["А я нае'лся!", "And I’m full!"])
   ],
   tips:["Boys say «нае'лся». Girls say «наела'сь».", "«А я…» means “and I…”. It is a nice way to take your turn."] },
 { title:"Christmas morning", dtitle:"Dialogue: Christmas morning", icon:"🎁", cls:"ux2",
   groups:[["rozhdestvo","podarok","podarki"], ["klassno","bolshoe"]],
   lines:[
    DL("babushka", ["Са'ша, Е'ва, Ти'хон, с Рождество'м!", "Sasha, Yeva, Tikhon, Merry Christmas!"]),
    DL("sasha", ["Ба'бушка, де'душка, с Рождество'м!", "Grandma, Grandpa, Merry Christmas!"]),
    DL("tikhon", ["Что э'то?", "What is this?"], ["Э'то пода'рки?", "Are these presents?"]),
    DL("babushka", ["Да, э'то пода'рки!", "Yes, these are presents!"], ["Вот твой пода'рок, Ти'хон.", "Here is your present, Tikhon."]),
    DL("tikhon", ["Спаси'бо, ба'бушка!", "Thank you, Grandma!"], ["О'чень кла'ссно!", "That’s so cool!"]),
    DL("yeva", ["А э'то мой пода'рок?", "And is this my present?"]),
    DL("babushka", ["Да, Е'ва.", "Yes, Yeva."]),
    DL("yeva", ["Спаси'бо, ба'бушка!", "Thank you, Grandma!"]),
    DL("sasha", ["Де'душка, большо'е спаси'бо!", "Grandpa, thank you so much!"])
   ],
   tips:["«С Рождество'м!» means “Merry Christmas!”.", "«Пода'рок» is one present, «пода'рки» is many."] },
 { title:"Happy New Year", dtitle:"Dialogue: New Year", icon:"🎆", cls:"ux2",
   groups:[["novy_god","pozdravlyayu","kogda"], ["spat","seychas","eshche"]],
   lines:[
    DL("sasha", ["Ба'бушка, де'душка, с Но'вым го'дом!", "Grandma, Grandpa, Happy New Year!"]),
    DL("babushka", ["Спаси'бо, Са'ша!", "Thank you, Sasha!"]),
    DL("yeva", ["Де'душка, поздравля'ю!", "Grandpa, congratulations!"]),
    DL("dedushka", ["Спаси'бо, Е'ва!", "Thank you, Yeva!"], ["С Но'вым го'дом!", "Happy New Year!"]),
    DL("yeva", ["Когда' мы идём спать?", "When are we going to sleep?"]),
    DL("dedushka", ["Дава'йте пойдём спать сейча'с.", "Let’s go to sleep now."]),
    DL("tikhon", ["Я ещё' не хочу' спать!", "I don’t want to sleep yet!"], ["Ба'бушка, я голо'дный!", "Grandma, I’m hungry!"]),
    DL("babushka", ["Хорошо', вот бли'нчики.", "OK, here are blinchiki."], ["Хо'чешь?", "Do you want some?"]),
    DL("tikhon", ["Да, хочу'!", "Yes, I do!"], ["Спаси'бо, ба'бушка!", "Thank you, Grandma!"])
   ],
   tips:["«С Но'вым го'дом!» means “Happy New Year!”.", "«Спать» means “to sleep”, and «не хочу' спать» means “I don’t want to sleep”."] },
 { title:"Christmas dinner", dtitle:"Dialogue at Christmas dinner", icon:"🍬", cls:"ux2",
   groups:[["konfety","kushay","potom","davay"], ["pomenyaemsya","beri","day","est"]],
   lines:[
    DL("sasha", ["Ба'бушка, э'то голубцы'?", "Grandma, are these stuffed cabbage rolls?"]),
    DL("babushka", ["Да, Са'ша.", "Yes, Sasha."], ["И вот борщ.", "And here is borscht."]),
    DL("tikhon", ["Ба'бушка, я не хочу' борщ!", "Grandma, I don’t want borscht!"], ["Я хочу' конфе'ты!", "I want candy!"]),
    DL("babushka", ["Нет, Ти'хон.", "No, Tikhon."], ["Вот борщ.", "Here is borscht."]),
    DL("tikhon", ["Борщ?", "Borscht?"], ["А конфе'ты?", "What about the candy?"]),
    DL("yeva", ["Ку'шай борщ.", "Eat your borscht."], ["Конфе'ты пото'м.", "Candy comes later."]),
    DL("tikhon", ["Я сейча'с хочу' конфе'ты!", "I want candy right now!"]),
    DL("tikhon", ["Е'ва, у тебя' есть конфе'ты?", "Yeva, do you have any candy?"]),
    DL("yeva", ["Есть.", "I do."]),
    DL("tikhon", ["Дава'й поменя'емся.", "Let’s swap."], ["Бери' мой борщ и дай мне конфе'ты.", "Take my borscht and give me candy."]),
    DL("yeva", ["Нет, я уже' наела'сь.", "No, I’m already full."]),
    DL("dedushka", ["Вот конфе'ты, Ти'хон.", "Here is candy, Tikhon."]),
    DL("tikhon", ["Спаси'бо, де'душка!", "Thank you, Grandpa!"]),
    DL("babushka", ["Де'душка, ты не молоде'ц!", "Grandpa, that’s not good!"]),
    DL("tikhon", ["Де'душка молоде'ц!", "Grandpa is great!"]),
    DL("yeva", ["А ба'бушка у'мница!", "And Grandma is so smart!"])
   ],
   tips:["«Ку'шай!», «бери'!» and «дай!» are friendly commands for one person.", "«Пото'м» means “later”, «сейча'с» means “now”."] }
];

/* ---------- build the course units ---------- */
const plainRu = s => s.replace(/[́]/g, "").toLowerCase().replace(/ё/g, "е").replace(/[^а-я ]/g, "").trim();
const XM_UNITS = {}, XM_SEEN = new Set();
XM_DIALOGUES.forEach((d, i) => {
  const u = i + 1, words = d.groups.flat().map(id => XW[id]);
  const lines = d.lines.map(l => ({who:l.who, t:R(l.p.map(x => x[0]).join(" ")), e:l.p.map(x => x[1]).join(" "), p:l.p.map(x => ({ru:R(x[0]), en:x[1]}))}));
  const sentences = [];
  lines.forEach(l => l.p.forEach(x => {
    const k = plainRu(x.ru); if (k.split(" ").length < 2 || XM_SEEN.has(k)) return;
    XM_SEEN.add(k); sentences.push({ru:x.ru, en:x.en, set:0, src:"C"});
  }));
  const story = lines.map(l => ({who:l.who, ru:l.t, en:l.e}));
  XM_UNITS[u] = {
    title:d.title, cls:d.cls, icon:d.icon, dtitle:d.dtitle, storyTitle:d.dtitle,
    doneLine:"You can follow and say the whole dialogue: " + d.dtitle.replace("Dialogue: ", "").replace("Dialogue ", "").toLowerCase() + "!",
    words, groups:d.groups.map(g => g.map(id => "xm_" + id)), sentences,
    blankable:[...new Set(sentences.flatMap(s => s.ru.split(/\s+/).map(t => t.replace(/[.,!?]/g, "")).filter(t => t.length > 3)))],
    lines, story, stories:[story], qa:[], tips:d.tips,
    chat:lines.slice(0, 6).map((l, k) => [k % 2 ? "r" : "l", l.t, l.e])
  };
});
/* tap-translations for the words of the Christmas special */
const XM_GLOSS_EXTRA = {{GLOSS}};
const XM_GLOSS = Object.assign({}, GLOSS, XM_GLOSS_EXTRA);

/* ---------- Talking faces: only the face marked .act (the line being spoken) moves, and it keeps moving until the voice has finished ---------- */
{
  let xmT = null, pend = null, wantOn = false;
  const frame = () => {
    document.querySelectorAll(".xmface").forEach(e => e.dataset.f = "0");
    if (!wantOn) return;
    let up = true;
    (function step(){
      const f = up ? (Math.random() < .22 ? 2 : 1) : (Math.random() < .45 ? 0 : 1);   /* calm: mostly the small opening, the wide one only now and then */
      document.querySelectorAll(`.xmface.act[data-who="${speaker}"]`).forEach(e => e.dataset.f = f);
      up = !up; xmT = setTimeout(step, 170 + Math.random() * 110);
    })();
  };
  const go = on => { clearTimeout(xmT); wantOn = on; frame(); };
  const _say = say;
  say = function(t, s, w){
    if (w && COURSE === "xm") speaker = w;
    const p = _say(t, s, w); pend = p;
    if (COURSE === "xm" && /\p{L}/u.test(String(t || ""))){
      /* the mouth starts moving only when the sound really starts (setTalking below), so a slow download never gets ahead of the voice */
      Promise.resolve(p).then(() => setTimeout(() => { if (pend === p) go(false); }, 150), () => { if (pend === p) go(false); });
    }
    return p;
  };
  const _st = setTalking;
  setTalking = function(on){ _st(on); if (on){ if (!curAudio || COURSE !== "xm") go(true); /* with a recording the mouth waits for the real sound ("playing") */ } else if (!pend || !document.querySelector(".xmface.act")) go(false); /* otherwise say() decides when the voice is done */ };
  const _pu = playUrl;
  playUrl = function(url, rate){
    const pr = _pu(xmMem.get(url) || url, rate), a = curAudio;   /* a clip already waiting in memory plays at once */
    if (a && COURSE === "xm") a.addEventListener("playing", () => { if (curAudio === a) go(true); }, {once:true});
    return pr;
  };
}

/* ---------- One unit = one dialogue ----------
   1 Dialogue (listen, tap a line to see English) · 2 New words and sentences · 3 Hear it, build it, repeat it · 4 Say it from English · 5 Review */
const dlgCtxHTML = p => p ? `<div class="dctx"><span class="dav">${faceHTML(p.who, true)}</span><button class="dbub" data-hear="${esc(p.t)}" data-who="${p.who}"><small>${WHO[p.who]}</small><b class="ru">${esc(p.t)}</b></button></div>` : `<div class="dctx"><small>You start the conversation!</small></div>`;
const sideOf = (ls, i) => { let s = 1; for (let k = 1; k <= i; k++) if (ls[k].who !== ls[k - 1].who) s = 1 - s; return s; };
/* the lines already spoken stay above, one under the other, and the current step sits a little above the middle of the screen */
const histHTML = (ls, upTo, act) => `<div class="dhist">${ls.slice(0, upTo).map((l, k) => `<div class="dhl ${sideOf(ls, k) ? "sl" : "sr"}"><span class="dav">${faceHTML(l.who, act && k === upTo - 1)}</span><button class="dbub" data-hear="${esc(l.t)}" data-who="${l.who}"><small>${WHO[l.who]}</small><b class="ru">${esc(l.t)}</b></button></div>`).join("")}</div><div class="dfocus"></div>`;
const scrollTo38 = (el, f = .36) => { const go = () => { if (el) window.scrollTo(0, Math.max(0, el.getBoundingClientRect().top + window.scrollY - innerHeight * f)); }; go(); requestAnimationFrame(go); setTimeout(go, 160); };
const focusNow = () => scrollTo38(document.querySelector(".dfocus"), .24);
const wireHear = () => app.querySelectorAll("[data-hear]").forEach(b => b.onclick = () => speak(b.dataset.hear, false, b.dataset.who));
const dlgLines = () => UNITS[CU].lines.map(l => ({who:l.who, t:l.t, e:l.e}));
const dlgTiles = (l, ls) => {
  const mine = tokensRu(l.t), extra = shuffle(ls.flatMap(x => tokensRu(x.t))).filter((t, k, a) => !mine.some(mm => norm(mm) === norm(t)) && a.findIndex(u => norm(u) === norm(t)) === k).slice(0, 3);
  return shuffle([...mine, ...extra]);
};
function sentenceLesson(list, un){
  const pool = un.sentences, ex = [];
  list.forEach(s => { ex.push(tilesRuEx(s, pool)); ex.push(speakEx(s.ru, s.en, "read", {after:true})); });
  sample(list, Math.min(2, list.length)).forEach(s => ex.push(tilesEnEx(s, pool)));
  return ex;
}
/* The Christmas voices are loaded when the app opens (into memory and the saved copy), so a tap plays at once */
const XL_IMGS = ["ea0da725c241","4b058ca3a5ac","f673e34e06e3","5355d92d428f","c3165ca00726","65d7e7d78fee","b15d206ac1fc","14725eeb0dbe","1a95b137934a","9c90c05ae283","0bb7c3cf1422","3c822a51cf86","587b12b425f1"];
const xmMem = new Map(), xmImgs = [], xmFetching = new Map(), xmReady = new Set();
let xmWarmStarted = false, xmImgP = null;
const xmOnline = () => /^https?:/.test(location.protocol) && navigator.onLine;
function xmImages(){
  if (xmImgP) return xmImgP;
  const imgs = [];
  FACE_WHO.forEach(w => [0, 1, 2].forEach(k => ["xf", "xb"].forEach(t => imgs.push(`img/${t}_${FACE_IMG[w] || w}_${k}.webp`))));
  /* the little pictures of the words, and everything the loading screen draws */
  Object.values(COURSES.xm.units).forEach(un => un.words.forEach(w => { const s = (/src='([^']+)'/.exec(w.pic || "") || [])[1]; if (s) imgs.push(s); }));
  XL_IMGS.forEach(h => imgs.push(`img/${h}.webp`));
  return xmImgP = Promise.all(imgs.map(u => { const im = new Image(); xmImgs.push(im); im.src = u; return im.decode ? im.decode().catch(() => {}) : Promise.resolve(); }));
}
/* every clip a unit can speak: story lines, words, sentences, and each single word of them (the word-bank taps) */
async function xmIds(un){
  vpLoad("ru"); await VP.ru.ready; const o = VP.ru; if (!o || !o.maps) return [];
  const find = (text, slow, who) => { const ks = vVariants(VKEY(text)), look = r => { const m = o.maps[r]; if (!m) return null; for (const k of ks){ const id = m.get(k); if (id) return id; } return null; };
    return (slow && look("teacher_slow")) || (who && who !== "teacher" && look(who)) || look("teacher"); };
  const ids = [], add = (t, sl, w) => { const id = find(t, sl, w); if (id && !ids.includes(id)) ids.push(id); };
  un.lines.forEach(l => { add(l.t, false, l.who); tokensRu(l.t).forEach(k => add(k)); });
  un.sentences.forEach(x => { add(x.ru); add(x.ru, true); tokensRu(x.ru).forEach(k => add(k)); });
  un.words.forEach(x => { add(x.ru); add(x.ru, true); });
  /* anything else Russian that a unit shows (tips, chat, notes) and could be tapped */
  const cyr = /[\u0400-\u04FF]/, walk = o => { if (typeof o === "string"){ if (cyr.test(o)){ add(o); tokensRu(o).forEach(k => add(k)); } } else if (o && typeof o === "object") for (const k in o) walk(o[k]); };
  walk(un);
  return ids;
}
const xmGet = id => {
  const u = vUrl("ru", id); if (xmMem.has(u)) return Promise.resolve();
  if (!xmFetching.has(u)) xmFetching.set(u, fetch(u).then(async r => { if (r.ok) xmMem.set(u, URL.createObjectURL(await r.blob())); }).catch(() => {}).then(() => xmFetching.delete(u)));
  return xmFetching.get(u);
};
async function xmEnsure(un, onProg){
  await xmImages(); const ids = await xmIds(un); let done = 0, k = 0;
  const tick = () => { done++; if (onProg) onProg(done, ids.length); };
  const worker = async () => { while (k < ids.length){ await xmGet(ids[k++]); tick(); } };
  if (onProg) onProg(0, ids.length);
  await Promise.all([worker(), worker(), worker(), worker()]);
}
/* the rest of the course, quietly, after the app opens */
async function xmWarmAll(){
  try {
    if (xmWarmStarted || !xmOnline()) return;
    xmWarmStarted = true; await xmImages();
    for (const un of Object.values(COURSES.xm.units)) await xmEnsure(un);
  } catch(_){}
}
setTimeout(xmWarmAll, 1200);
/* Opening a Christmas level waits (with a little animation) until every voice of the unit is on the phone, so no tap ever waits */
const _startLesson = startLesson;
startLesson = function(level, u = CU){
  if (COURSE !== "xm" || !xmOnline()) return _startLesson(level, u);
  const un = UNITS[u]; if (!un || xmReady.has(un)) return _startLesson(level, u);
  const ov = document.createElement("div"); ov.className = "xmload";
  const im = (h, c) => `<img class="${c}" src="img/${h}.webp" alt="" draggable="false">`;
  ov.innerHTML = `<div class="xl-box"><div class="xl-scene">
    <div class="xl-snow">${Array.from({length:14}, (_, k) => `<i style="left:${(k * 7.3 + 3) % 100}%;animation-delay:${-(k * 0.37) % 3}s;animation-duration:${2.6 + (k % 4) * .5}s;--s:${3 + k % 3}px"></i>`).join("")}</div>
    ${im("9c90c05ae283", "xl-t t1")}<div class="xl-ground"></div>
    <div class="xl-sled">${["ea0da725c241", "4b058ca3a5ac", "f673e34e06e3", "5355d92d428f", "c3165ca00726"].map((h, k) => im(h, "xl-st" + (k ? "" : " on"))).join("")}</div>
    <div class="xl-mish">${["0bb7c3cf1422", "3c822a51cf86", "587b12b425f1", "3c822a51cf86"].map((h, k) => `<img src="img/${h}.webp" alt="" draggable="false" style="animation-delay:${(k * .3 - 1.2).toFixed(1)}s">`).join("")}</div>
  </div><b>Misha is packing your voices…</b><small>Only the first time. Next time it opens at once!</small><div class="xl-bar"><i></i></div><div class="xl-cnt"></div></div>`;
  document.body.appendChild(ov);
  const bar = ov.querySelector(".xl-bar i"), cnt = ov.querySelector(".xl-cnt"), sled = ov.querySelector(".xl-sled"), scene = ov.querySelector(".xl-scene"), stages = [...ov.querySelectorAll(".xl-st")];
  const GIFTS = ["65d7e7d78fee", "b15d206ac1fc", "14725eeb0dbe", "1a95b137934a"];
  let shown = 0, finished = false, chain = Promise.resolve();
  /* a present flies from Misha into the sleigh, then the sleigh picture with one more present (drawn as a whole) takes over */
  const dropOne = () => new Promise(res => {
    const k = ++shown, fly = document.createElement("img"); fly.src = `img/${GIFTS[k - 1]}.webp`; fly.className = "xl-fly"; scene.appendChild(fly);
    const done = () => { fly.remove(); stages.forEach((s, n) => s.classList.toggle("on", n === k)); sled.animate([{transform:"translateY(0) scale(1,1)"}, {transform:"translateY(3px) scale(1.03,.96)"}, {transform:"none"}], {duration: 260}); res(); };
    if (!fly.animate) return done();
    fly.animate([{transform:"translate(0,0) scale(.6) rotate(-20deg)"}, {transform:"translate(52px,-40px) scale(1) rotate(8deg)", offset:.5}, {transform:"translate(104px,34px) scale(.85) rotate(14deg)"}], {duration: 520, easing:"ease-in-out", fill:"forwards"}).onfinish = done;
  });
  const fill = f => { const want = Math.min(4, Math.floor(f * 4.2)); while (shown + (queued || 0) < want) { queued = (queued || 0) + 1; chain = chain.then(() => { queued--; return dropOne(); }); } };
  let queued = 0;
  const fin = () => {
    if (finished) return; finished = true; xmReady.add(un);
    bar.style.width = "100%"; ov.querySelector("b").textContent = "All packed! 🎁";
    while (shown + queued < 4){ queued++; chain = chain.then(() => { queued--; return dropOne(); }); }
    chain = chain.then(() => new Promise(r => setTimeout(r, 450))).then(() => { sled.classList.add("go"); return new Promise(r => setTimeout(r, 850)); }).then(() => { ov.remove(); _startLesson(level, u); });
  };
  setTimeout(fin, 40000);   /* never trap the learner on a bad connection */
  xmEnsure(un, (d, n) => { const f = n ? d / n : 1; bar.style.width = Math.round(100 * f) + "%"; cnt.textContent = n ? `${d} of ${n}` : ""; if (!finished) fill(f); }).then(fin, fin);
};
const _buildLessonBase = buildLesson;
buildLesson = function(level, n){
  if (CONTENT !== "xm") return _buildLessonBase(level, n);
  const un = UNITS[CU], ls = dlgLines();
  if (level === 0) return [{type:"dlgShow", title:un.dtitle, lines:ls}];
  if (level === 1){
    const g = un.groups.length;
    if (n < g) return _buildLessonBase(0, n);
    const sents = un.sentences.length ? un.sentences : [], k = n - g, parts = 3 - g;   /* 1 group: two sentence lessons, 2 groups: one */
    const per = Math.ceil(sents.length / parts), list = sents.slice(k * per, (k + 1) * per);
    return sentenceLesson(list.length ? list : sents.slice(0, 5), un);
  }
  if (level === 2){
    const q = [];
    ls.forEach((l, i) => {
      q.push({type:"dlgHearBuild", i, n:ls.length, who:l.who, t:l.t, e:l.e, hl:ls.map(x => ({who:x.who, t:x.t})), tiles:dlgTiles(l, ls)});
      q.push({type:"speak", mode:"repeat", text:l.t, en:l.e, who:l.who, title:`Now say it · ${i + 1} of ${ls.length}`, ctx:`${histHTML(ls, i)}<div class="dctx"><span class="dav big">${faceHTML(l.who, true)}</span><small>${WHO[l.who]} says:</small></div>`});
    });
    return q;
  }
  if (level === 3) return [{type:"dlgRole", key:String(CU), lines:ls, roles:[...new Set(ls.map(l => l.who))]}];
  const ex = [], pool = un.sentences.length ? un.sentences : ls.map(l => ({ru:l.t, en:l.e}));
  sample(pool, 3).forEach(s => ex.push(tilesRuEx(s, pool)));
  sample(pool, 2).forEach(s => ex.push(tilesEnEx(s, pool)));
  sample(pool, 3).forEach(s => ex.push(speakEx(s.ru, s.en, "recall")));
  ex.push(matchEx(un.words.length >= 3 ? un.words : ALLWORDS.filter(w => w.pic)));
  return shuffle(ex).map(e => ({...e, review:true}));
};
let dlgPlayGen = 0;
Object.assign(RENDER, {
  dlgShow(ex){
    const n = ex.lines.length; let shown = 0, side = 1;
    lessonShell(`<p class="prompt">${esc(ex.title)}</p><p class="sub" style="text-align:center;margin:0 0 8px">Listen. Tap a line to hear it again and see what it means.</p><div class="dlg" id="dlg"></div><div class="dpad"></div>`, `<button class="btn" id="go">Next line</button>`);
    const box = $("#dlg"), mark = r => box.querySelectorAll(".dline").forEach(x => { x.classList.toggle("on", x === r); x.querySelector(".xmface")?.classList.toggle("act", x === r); });
    const add = i => {
      const l = ex.lines[i]; if (i && l.who !== ex.lines[i - 1].who) side = 1 - side;
      box.insertAdjacentHTML("beforeend", `<div class="dline ${side ? "sl" : "sr"} fresh"><span class="dfig">${bodyHTML(l.who)}</span><button class="dbub"><small>${WHO[l.who]}</small><b class="ru">${esc(l.t)}</b><em class="den" hidden>${esc(l.e)}</em><em class="dtap">Tap to see translation</em></button></div>`);
      const r = box.lastElementChild;
      r.querySelector(".dbub").onclick = () => { r.querySelector(".den").hidden = false; r.querySelector(".dtap").hidden = true; mark(r); speak(l.t, false, l.who); };
      mark(r); requestAnimationFrame(() => { const y = Math.max(0, r.getBoundingClientRect().top + window.scrollY - innerHeight * .36); window.scrollTo({top:y, behavior:"smooth"}); }); speak(l.t, false, l.who);   /* one calm scroll, no slide-in, so nothing jumps */
      $("#go").textContent = i === n - 1 ? "Continue" : "Next line";
    };
    add(0);
    $("#go").onclick = () => { if (shown < n - 1) add(++shown); else advance(); };
  },
  dlgHearBuild(ex){
    tiles({tiles:ex.tiles, s:{ru:ex.t, en:ex.e}}, `Listen, then build it · ${ex.i + 1} of ${ex.n}`,
      `${histHTML(ex.hl, ex.i)}<div class="card dhear"><span class="dav huge">${faceHTML(ex.who, true)}</span><div><small>${WHO[ex.who]} says…</small><br><button class="btn ghost" id="rep" type="button">🔊 Hear again</button></div></div>`, true);
    $("#rep").onclick = () => speak(ex.t, false, ex.who);
    wireHear(); focusNow(); speak(ex.t, false, ex.who);
  },
  dlgBuild(ex){
    tiles({tiles:ex.tiles, s:{ru:ex.ln.t, en:ex.ln.e}}, `Build the dialogue · ${ex.i + 1} of ${ex.n}`, `${ex.hist || dlgCtxHTML(ex.prev)}<div class="card"><div class="dwho"><span class="dav">${AV[ex.who]()}</span><b>${WHO[ex.who]} says:</b></div><div class="ru" style="font-size:24px;font-family:var(--font-head)">${esc(ex.ln.e)}</div></div>`, true);
    wireHear(); if (ex.hist) focusNow();
    if (ex.prev) speak(ex.prev.t, false, ex.prev.who);
  },
  dlgHear(ex){
    lessonShell(`<p class="prompt">${WHO[ex.who]} says…</p>${ex.hist ? ex.hist : ""}${dlgCtxHTML({who:ex.who, t:ex.t})}<div class="sub" id="dhe" hidden style="text-align:center">${esc(ex.e)}</div><div class="sub" id="dht" style="text-align:center;font-style:italic;opacity:.65">Tap to see translation</div>`, `<button class="btn" id="go">Continue</button>`);
    app.querySelectorAll(".dbub").forEach(b => b.addEventListener("click", () => { const d = $("#dhe"), t = $("#dht"); if (d) d.hidden = false; if (t) t.hidden = true; }));
    wireHear(); if (ex.hist) focusNow(); speak(ex.t, false, ex.who); $("#go").onclick = advance;
  },
  dlgDone(ex){
    S.xmRoles = S.xmRoles || {}; (S.xmRoles[ex.key] = S.xmRoles[ex.key] || {})[ex.role] = true; save();
    sfx.good(); next();
  },
  dlgRole(ex){
    S.xmRoles = S.xmRoles || {}; const done = (S.xmRoles[ex.key] = S.xmRoles[ex.key] || {});
    const nDone = ex.roles.filter(r => done[r]).length, all = nDone === ex.roles.length;
    lessonShell(`<p class="prompt">${all ? "You know every part! 🎉" : "Now speak a part!"}</p>
      <p class="sub" style="text-align:center">${all ? "Practise any part again, or finish." : "Pick who you will be. For your lines you only see the English. Say them in Russian from memory!"}</p>
      <div class="rolegrid">${ex.roles.map(r => `<button class="rolebtn ${done[r] ? "done" : ""}" data-r="${r}"><span class="dav">${AV[r]()}</span><b>${WHO[r]}</b>${done[r] ? "<i>✓</i>" : ""}</button>`).join("")}</div>`,
      `<button class="btn" id="fin" ${nDone ? "" : "disabled"}>${nDone ? "Finish" : "Speak one part to finish"}</button>`);
    $("#fin").onclick = () => { if (nDone) advance(); };
    app.querySelectorAll(".rolebtn").forEach(b => b.onclick = () => {
      const role = b.dataset.r, steps = [];
      ex.lines.forEach((l, i) => {
        const prev = i ? ex.lines[i-1] : null;
        const hist = histHTML(ex.lines, i, true);
        if (l.who !== role) steps.push({type:"dlgHear", who:l.who, t:l.t, e:l.e, hist:i ? hist : ""});
        else if (S.speakOn === false) steps.push({type:"dlgBuild", i, n:ex.lines.length, who:l.who, ln:{t:l.t, e:l.e}, prev, hist:i ? hist : "", tiles:shuffle(tokensRu(l.t))});
        else steps.push({type:"speak", mode:"recall", text:l.t, en:l.e, who:l.who, title:`Say it as ${WHO[role]} · ${i + 1} of ${ex.lines.length}`, ctx:i ? hist : dlgCtxHTML(null), ctxRu:prev ? prev.t : "", ctxWho:prev ? prev.who : ""});
      });
      steps.push({type:"dlgDone", key:ex.key, role});
      steps.push({...ex});
      L.queue.splice(L.i + 1, 0, ...steps); L.total = L.queue.length; sfx.pop(); next();
    });
  }
});
{ const _sp = RENDER.speak; RENDER.speak = ex => { _sp(ex); if (ex.ctx){ wireHear(); if (/dfocus/.test(ex.ctx)) focusNow(); if (ex.ctxRu) speak(ex.ctxRu, false, ex.ctxWho); } }; }
