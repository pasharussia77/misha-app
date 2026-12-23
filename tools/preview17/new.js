/* =====================================================================================
   Unit routines, polished by Claude on top of ChatGPT's 17.0.0-preview.3 (Dec 21 2026).
   Same activities and saved progress; the screens now use the app's own bubbles, word bank and microphone.
   A unit can carry extra data (gaps, earsQ, last, tale...). Units without it keep ChatGPT's content in the new look.
   ===================================================================================== */
Object.assign(PATH_DATA.ru[2], {
  scenePic: "../img/@PIC@.webp",
  gaps: [
    {t:"Я ___ сыр.", o:["хочу́","хо́чешь"], pic:"syr", line:["Я хочу́ сыр.","I want cheese.","@1@","teacher"], rule:"Talking about yourself? я → хочу́"},
    {t:"Ты ___ чай?", o:["хо́чешь","хочу́"], pic:"chay", line:["Ты хо́чешь чай?","Do you want tea?","c0bdcc7950b8","teacher"], rule:"Talking to a friend? ты → хо́чешь"},
    {t:"Я ___ сок.", o:["хочу́","хо́чешь"], pic:"sok", line:["Я хочу́ сок.","I want juice.","ec77eb26e725","teacher"], rule:"я → хочу́"},
    {t:"Ма́ма, ты ___ я́блоко?", o:["хо́чешь","хочу́"], pic:"yabloko", line:["Ма́ма, ты хо́чешь я́блоко?","Mom, do you want an apple?","@2@","teacher"], rule:"ты → хо́чешь"}
  ],
  twists: [
    ["Па́па, ты хо́чешь чай?","Dad, do you want tea?","@3@","teacher"],
    ["Я хочу́ хлеб и молоко́.","I want bread and milk.","@4@","teacher"],
    ["Нет, это не молоко́. Это сок.","No, this isn’t milk. This is juice.","@5@","teacher"],
    ["Ма́ма, это не мяч! Это я́блоко!","Mom, this isn’t a ball! This is an apple!","@6@","teacher"]
  ],
  ears: [
    ["Чай? Нет, спаси́бо. Я хочу́ сок и я́блоко.","Tea? No, thank you. I want juice and an apple.","@7@","tima"],
    ["Ми́ша, ты хо́чешь хлеб и сыр?","Misha, do you want bread and cheese?","@8@","mama"],
    ["Это не сыр. Это хлеб. Вку́сно!","This isn’t cheese. This is bread. Yummy!","@9@","papa"]
  ],
  earsQ: [
    {ask:"What does Tima want?", o:["Juice and an apple","Tea and an apple","Juice and tea"], pics:[["sok","yabloko"],["chay","yabloko"],["sok","chay"]]},
    {ask:"What is Mom offering?", o:["Bread and cheese","Bread and milk","Tea and cheese"], pics:[["hleb","syr"],["hleb","moloko"],["chay","syr"]]},
    {ask:"What is Dad eating?", o:["Bread","Cheese","An apple"], pics:[["hleb"],["syr"],["yabloko"]]}
  ],
  last: {line:["Я хочу́ хлеб, сыр и чай.","I want bread, cheese, and tea.","@20@","misha"], ask:"What does Misha want to drink?", o:["Tea","Juice","Milk"], pics:[["chay"],["sok"],["moloko"]]},
  change: ["Это не дом. Это шко́ла!","This isn’t a house. This is a school!","@10@","misha"],
  tale: {from:"Unit 2", before:"dom", after:"shkola", o:["The house is a school now","The house is a phone now","The house is a book now"]},
  pairs: [
    ["Я хочу́ сыр.","I want cheese.","@1@","teacher","syr"],
    ["Я хочу́ хлеб.","I want bread.","@11@","teacher","hleb"],
    ["Я хочу́ сок.","I want juice.","ec77eb26e725","teacher","sok"],
    ["Я хочу́ молоко́.","I want milk.","@12@","teacher","moloko"]
  ].map(x => x.slice(0,4)),
  pairPics: ["syr","hleb","sok","moloko"],
  replies: [
    ["Сыр? Это вку́сно!","Cheese? That’s yummy!","@13@","misha"],
    ["Хлеб и сыр? Вку́сно!","Bread and cheese? Yummy!","@14@","misha"],
    ["Сок? И я хочу́ сок!","Juice? I want juice too!","@15@","misha"],
    ["Молоко́? Да!","Milk? Sure!","@16@","misha"]
  ],
  follow: ["А чай хо́чешь?","And do you want tea?","@17@","misha"],
  yesno: [["Да, хочу́.","Yes, I do.","7d0376fef03e","teacher"],["Нет, спаси́бо.","No, thank you.","c8e3d51d0c7d","teacher"]],
  end: [["Вот чай!","Here’s the tea!","@18@","misha"],["Нет? А я хочу́ чай!","No? Well, I want tea!","@19@","misha"]]
});
/* Story preview, Unit 3: start where the story starts, and ask a question the lines lead to (Galina, Dec 22) */
PATH_DATA.ru[2].preview.unshift(["Приве́т, Ми́ша! Что это?","Hi, Misha! What is this?","1f16c675e902","tima"]);
PATH_DATA.ru[2].hook.question = "Misha wants an apple. He grabs something round from the basket. What do you think it is?";
const WPIC17 = {};
function wpic17(id){
  if (!(CONTENT + id in WPIC17)){ let p = ""; for (const u of UNIT_IDS){ const w = (UNITS[u].words||[]).find(x => x.id === id); if (w){ p = w.pic || ""; break; } } WPIC17[CONTENT + id] = p; }
  return WPIC17[CONTENT + id];
}
const face17 = who => who === "me" ? avHTML((P.profiles.find(x => x.id === P.current)||{}).avatar, 44) : AV[who]();
const name17 = who => who === "me" ? "You" : WHO[who];
/* one chat line, same look as the Full story. en: "show" | "tap" | "none"; hide: only dots until the words are opened */
function talk17(l, i, en = "tap", hide, chat){
  const who = l[3] === "teacher" ? "me" : l[3], right = who === "me" || (who === "misha" && !chat);   /* in a talk with the child, Misha sits on the left and the child on the right */
  return `<div class="line ${right ? "right" : ""}" data-row17="${i}"><div class="av" aria-hidden="true">${face17(who)}</div>
    <div class="bcol"><button class="bub" data-clip17="${i}" aria-label="Hear ${esc(name17(who))}"><span class="who">${name17(who)}</span>${hide ? `<span class="nxdots">🔊 • • •</span>` : `<b>${esc(l[0])}</b>${en === "show" ? `<small>${esc(l[1])}</small>` : ""}`}</button>${!hide && en === "tap" ? `<button class="trbtn" data-en17="${i}">See translation</button>` : ""}</div></div>`;
}
const notice17 = '<small role="status" id="missing17"></small>';
function screen17(title, body, footer){ lessonShell(`<div class="nx"><p class="prompt">${esc(title)}</p>${body}${notice17}</div>`, footer || ""); }
function wire17(lines, {rate = 1, auto = true, done} = {}){
  const owner = L, pos = L.i, live = () => owner === L && L && L.i === pos;
  const lit = i => app.querySelectorAll("[data-row17]").forEach(r => r.classList.toggle("on", +r.dataset.row17 === i));
  async function run(from, to){
    const gen = ++clipSequence17;
    for (let i = from; i < to; i++){
      if (!live() || gen !== clipSequence17 || document.hidden) return;
      lit(i); const ok = await clip17(lines[i], rate);
      if (!live() || gen !== clipSequence17) return;
      if (!ok) break;
    }
    lit(-1); if (done && live() && gen === clipSequence17) done();
  }
  app.querySelectorAll("[data-clip17]").forEach(b => b.onclick = () => run(+b.dataset.clip17, +b.dataset.clip17 + 1));
  app.querySelectorAll("[data-en17]").forEach(b => b.onclick = () => { const l = lines[+b.dataset.en17]; b.parentNode.querySelector(".bub").insertAdjacentHTML("beforeend", `<small>${esc(l[1])}</small>`); b.remove(); sfx.tap(); });
  if (auto && S.listenOn !== false && lines.length) run(0, lines.length);
  return {all: () => run(0, lines.length), stop: () => { ++clipSequence17; stopAudio(); lit(-1); }};
}
const hush17 = () => { ++clipSequence17; stopAudio(); };
function options17(opts, grid){
  return `<div class="opts ${grid ? "grid2" : ""}">${opts.map((o,k) => `<button class="opt ${o.pics ? "row" : ""}" data-k="${k}" aria-pressed="false">${(o.pics||[]).map(wpic17).join("")}<span>${esc(o.t)}</span></button>`).join("")}</div>`;
}
const opts17 = (o, pics) => shuffle(o.map((t,i) => ({t, ok: i === 0, pics: pics && pics[i]})));

/* ---- circle 1: Story preview (ChatGPT's preview.3 idea and texts) ---- */
showTeaser = function(ex){
  const u = ex.topic, p = pack17(u), h = p.hook, lines = p.preview;
  const cast = [...new Set(lines.map(l => l[3]))].map(storyFace).join("");
  if (ex.kind === "scene"){
    screen17("Story preview", `${p.scenePic ? `<img class="nxpic" src="${p.scenePic}" alt="">` : `<div class="peekCast">${cast}</div>`}
      <p class="nxhead">${esc(h.title)}</p><p style="margin:0;font-size:18px">${esc(h.setup)}</p><p class="sub">Make a guess for fun. You won’t be graded.</p>`);
    return storyButton(S.listenOn === false ? "Read the scene" : "Listen to the scene", next);
  }
  if (ex.kind === "payoff"){
    const g = previewChoice(u); if (g === null) return next();
    screen17("Remember your guess?", `<p class="nxhead">${esc(h.question)}</p>
      <div class="card"><div class="sub" style="margin:0">You picked</div><div style="font-size:22px;font-weight:800">${esc(h.options[g])}</div></div>
      <div class="story">${talk17(h.proof, 0, "show")}</div>
      <p class="nxhead">${g === h.answer ? "🎉 You called it!" : "Here’s how it turned out"}</p><p style="margin:0;font-size:18px">${esc(h.result)}</p>`);
    wire17([h.proof]); return storyButton("Continue", next);
  }
  let words = S.listenOn === false ? 1 : 0;   /* 0 = only listen, 1 = words, 2 = words and English */
  const draw = first => {
    screen17("What happens next?", `<div class="story">${lines.map((l,i) => talk17(l, i, words === 2 ? "show" : "none", !words)).join("")}</div>
      <button class="nxlink" id="nxw">${["Show the words","Show the English","Hide the words"][words]}</button>
      <p class="nxhead">${esc(h.question)}</p>
      <div class="opts">${h.options.map((s,i) => `<button class="opt" style="min-height:54px;padding:8px" data-guess="${i}">${esc(s)}</button>`).join("")}</div>`);
    wire17(lines, {auto: first});
    $("#nxw").onclick = () => { hush17(); words = (words + 1) % 3; draw(false); };
    app.querySelectorAll("[data-guess]").forEach(b => b.onclick = () => { hush17(); sfx.pop(); (S.storyGuesses ??= {})[u] = +b.dataset.guess; save(); next(); });
  };
  draw(true);
};

/* ---- circle 3: pattern ---- */
function gap17(ex){
  const g = ex.g, opts = opts17(g.o);
  screen17(ex.n === 0 ? "Which word fits?" : "Now try this one", `<div class="card">${g.pic ? `<div class="nxbig">${wpic17(g.pic)}</div>` : ""}<div class="nxgap ru">${esc(g.t).replace("___", "<i>?</i>")}</div>${g.line ? `<div class="sub" style="margin:0;text-align:center">${esc(g.line[1])}</div>` : ""}</div>${options17(opts, true)}`, checkFooter());
  choice(opts, o => o.ok, () => g.line ? esc(g.line[0]) : esc(g.t.replace("___", g.o[0])), null, () => {
    const i = app.querySelector(".nxgap i"); if (i) i.textContent = g.o[0];
    if (g.line && S.listenOn !== false) setTimeout(() => clip17(g.line), 350);
  });
  const chk = $("#checkBtn").onclick; $("#checkBtn").onclick = () => { chk(); const d = app.querySelector("#footer .fb div"); if (d) d.insertAdjacentHTML("beforeend", `<p>${esc(g.rule)}</p>`); };
}
/* ---- circles 4 and 9: our word bank. Tap a word to place it, tap it again to send it back ---- */
const bare17 = w => w.replace(/[^\p{L}\p{M}-]/gu, "");
buildLine17 = function(ex){
  const p = pack17(CU); if (ex.kind === "retell" && p.change && ex.line && ex.line[2] !== p.change[2]){ ex.line = p.change; ex.bank = null; }
  const retell = ex.kind === "retell", line = ex.line;
  const names = /^(Ми́ша|Ти́ма|Misha|Tima|Lena|А́ня|Ana)$/;
  const need = line[0].split(/\s+/).map(bare17).filter(Boolean).map(w => names.test(w) ? w : w.toLowerCase());
  if (!ex.bank){
    const have = new Set(need.map(clean17)), pool = [];
    p.twists.concat(p.pairs).forEach(l => l[0].split(/\s+/).map(bare17).forEach(w => { const k = clean17(w); if (k && !have.has(k) && !names.test(w)){ have.add(k); pool.push(w.toLowerCase()); } }));
    ex.bank = shuffle(need.concat(sample(pool, Math.min(2, pool.length))));
  }
  const bank = ex.bank, order = [];
  const top = retell ? `<div class="story">${talk17(p.past[0], 0, "show")}</div><p class="sub">What did Misha say this time? <b>${esc(line[1])}</b></p>` : `<div class="card"><div style="font-family:var(--font-head);font-weight:700;font-size:23px">${esc(line[1])}</div></div>`;
  screen17(retell ? "Yesterday’s Story: tell it yourself" : "Surprise! Build a new sentence", `${top}<div class="answer" id="ans" aria-label="Your answer"></div><div class="bank" id="bank">${bank.map((t,k) => `<button class="tile" data-k="${k}">${esc(t)}</button>`).join("")}</div>`, checkFooter());
  if (retell) wire17([p.past[0]]);
  const draw = () => {
    $("#ans").innerHTML = order.map(k => `<button class="tile" data-a="${k}">${esc(bank[k])}</button>`).join("");
    app.querySelectorAll("#bank .tile").forEach(b => b.classList.toggle("used", order.includes(+b.dataset.k)));
    app.querySelectorAll("#ans .tile").forEach(b => b.onclick = () => { order.splice(order.indexOf(+b.dataset.a), 1); sfx.remove(); draw(); });
    setReady(order.length > 0);
  };
  app.querySelectorAll("#bank .tile").forEach(b => b.onclick = () => { const k = +b.dataset.k; if (order.includes(k)) return; if (!order.length) hush17(); order.push(k); sfx.place(); if (S.listenOn !== false && vpFind(bank[k])) speakQ(bank[k]); draw(); });
  $("#checkBtn").onclick = () => {
    clearQueue(); hush17();
    const ok = clean17(order.map(k => bank[k]).join(" ")) === clean17(line[0]);
    $("#ans").classList.add(ok ? "ok" : "no");
    feedback(ok, esc(line[0]), ok ? esc(line[1]) : "");
    if (S.listenOn !== false) setTimeout(() => clip17(line), 350);
  };
};
/* ---- circles 5 and 9: listening ---- */
function ears17(ex){
  const l = ex.line, who = l[3] === "teacher" ? "misha" : l[3], q = ex.q, opts = opts17(q ? q.o : ex.choices, q && q.pics);
  screen17(ex.kind === "ears" ? "Detective Ears" : "Listen closely", `<div class="nxears"><div><div class="nxface">${who === "misha" ? chip("happy-sitting") : AV[who]()}</div><div class="nxwho">${WHO[who]}</div></div>
      <button class="speaker" data-clip17="0" aria-label="Listen again" style="width:76px;height:76px;font-size:34px">🔊</button></div>
    <button class="nxlink" id="nxw">Show the words</button>
    <p class="nxhead">${esc(q ? q.ask : "What did you hear?")}</p>${options17(opts)}`, checkFooter());
  wire17([l], {rate: ex.rate || 1});
  const show = () => { ex.assisted = true; $("#nxw").outerHTML = `<div class="ru" style="text-align:center;font-weight:800;font-size:19px">${esc(l[0])}</div>`; };
  $("#nxw").onclick = show; if (S.listenOn === false) show();
  choice(opts, o => o.ok, () => esc(opts.find(o => o.ok).t));
  const chk = $("#checkBtn").onclick;
  $("#checkBtn").onclick = () => {
    hush17(); const pick = app.querySelector(".opts .opt[aria-pressed='true']"), ok = pick && opts[+pick.dataset.k].ok;
    if (ok && ex.kind === "ears" && !ex.assisted && S.listenOn !== false){ bumpCnt("listen"); questProgress("listen", 1); }
    chk(); const d = app.querySelector("#footer .fb div"); if (d) d.insertAdjacentHTML("beforeend", `<p>${esc(l[0])}</p>`);
  };
}
/* ---- circle 7: Yesterday's Story ---- */
function past17(ex){
  const p = pack17(CU), t = p.tale; if (p.past) ex.lines = p.past;   /* a lesson saved before an update keeps old lines: always use the current ones */
  screen17("Yesterday’s Story", `<p class="nxhead">Remember this ${t ? "from " + t.from : "scene"}?</p><p class="sub">Listen carefully. Next time, one thing will be different!</p><div class="story">${ex.lines.map((l,i) => talk17(l, i, "show")).join("")}</div>`);
  wire17(ex.lines); storyButton("What’s different?", next);
}
function change17(ex){
  const p0 = pack17(CU); if (p0.change && p0.past) ex.lines = [p0.past[0], p0.change];
  const p = p0, t = p.tale, opts = t ? opts17(t.o) : opts17([ex.choices[0], ...ex.choices.slice(1).filter(x => x !== ex.lines[0][1])]);
  screen17("What changed?", `<div class="nxtwo"><div><b class="t">BEFORE</b>${t ? wpic17(t.before) : ""}<div class="ru">${esc(p.past[1][0])}</div></div><div><b class="t">NOW</b><div style="font-size:44px;height:${t ? 64 : 50}px">❓</div><div class="sub" style="margin:6px 0 0">Listen to Misha</div></div></div>
    <div class="story">${ex.lines.map((l,i) => talk17(l, i, "none")).join("")}</div>${options17(opts)}`, checkFooter());
  wire17(ex.lines); choice(opts, o => o.ok, () => esc(opts.find(o => o.ok).t));
  const chk = $("#checkBtn").onclick; $("#checkBtn").onclick = () => { hush17(); chk(); if (t){ const q = app.querySelector(".nxtwo>div:last-child"); q.innerHTML = `<b class="t">NOW</b>${wpic17(t.after)}<div class="ru">${esc(ex.lines[1][0])}</div>`; } };
}
/* ---- circle 8: a real back-and-forth, microphone first ---- */
function heard17(options, raw){
  const n = clean17(raw), exact = answer17(options, raw); if (exact >= 0) return exact;
  const words = options.map(l => clean17(l[0]).split(" ")), said = new Set(n.split(" "));
  const hit = words.map((w,i) => { const own = w.filter(x => !words.some((o,j) => j !== i && o.includes(x))); return own.length && own.some(x => said.has(x)) ? i : -1; }).filter(i => i >= 0);
  return hit.length === 1 ? hit[0] : -1;
}
branch17 = function(ex, i){
  const p = pack17(ex.topic), said = (ex.stage ? p.yesno : p.pairs)[i], past = (ex.past || []).concat(ex.stage ? [ex.response, ex.line] : [ex.line], [said]);
  return ex.stage ? [card17("reply", {past, lines:[p.end[i]]})] : [card17("mission", {topic:ex.topic, stage:1, line:p.follow, response:p.replies[i], past})];
};
function reply17(ex){
  const past = ex.past || [], all = past.concat(ex.lines);
  screen17("Talk with Misha", `<div class="story">${all.map((l,i) => talk17(l, i, i < past.length ? "none" : "show", false, true)).join("")}</div>`);
  wire17(all, {auto:false}); if (S.listenOn !== false) setTimeout(() => { const b = app.querySelector(`[data-clip17="${all.length-1}"]`); if (b) b.click(); }, 250);
  storyScroll(); storyButton("Continue", next);
}
mission17 = function(ex){
  const p = pack17(ex.topic), options = ex.stage ? p.yesno : p.pairs, pics = ex.stage ? null : p.pairPics;
  const hints = ex.topic <= 8 ? 2 : ex.topic <= 18 ? 1 : 0, past = (ex.past || []).slice(-2), fresh = [ex.response, ex.line].filter(Boolean), all = past.concat(fresh);
  const canMic = azOn() && S.speakOn !== false && navigator.onLine && !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
  let tap = !canMic, open = hints === 2 || tap, sent = false, rec = null, timer = null, busy = false;
  const ideas = () => `<p class="nxlbl">${tap ? "Say it out loud, then tap your answer" : "You can say (tap to hear it)"}</p><div class="nxsay">${options.map((l,i) => `<button data-idea="${i}">${pics ? wpic17(pics[i]) : ""}<span>${tap || hints ? `<b>${tap || hints === 2 ? esc(l[0]) : esc(l[1])}</b>${tap || hints === 2 ? `<small>${esc(l[1])}</small>` : ""}` : `<b>${esc(l[1])}</b>`}</span></button>`).join("")}</div>`;
  screen17(ex.stage ? "Talk with Misha" : "Talk with Misha: " + p.task.toLowerCase(), `<div class="story">${all.map((l,i) => talk17(l, i, i < past.length ? "none" : hints === 2 ? "show" : "tap", false, true)).join("")}</div>
    <div class="nxmic" id="nxmic" ${tap ? "hidden" : ""}><button class="recbtn" id="rec17" aria-label="Tap to speak">🎙️</button><div class="reclbl" id="lbl17">Tap and answer Misha</div></div>
    <div class="note" id="help17" role="status" style="text-align:center"></div><div id="ideas17"></div>`, `<button class="btn ghost" id="cant17">Can’t speak now</button>`);
  const help = $("#help17"), btn = $("#rec17"), lbl = $("#lbl17"), owner = L, pos = L.i, live = () => owner === L && L.i === pos && btn.isConnected;
  const player = wire17(all, {auto:false});
  if (S.listenOn !== false) (async () => { const gen = ++clipSequence17; for (let i = past.length; i < all.length; i++){ if (gen !== clipSequence17 || !live() || document.hidden) return; if (!await clip17(all[i])) return; } })();
  const accept = i => {
    if (sent) return; sent = true; L.graded++; if (!ex.missed) L.firstTry++;
    hush17(); sfx.good(); buzz(25);
    L.queue.splice(L.i + 1, 0, ...branch17(ex, i)); L.total = L.queue.length; next();
  };
  const paint = () => {
    $("#nxmic").hidden = tap; $("#cant17").classList.toggle("hidden", tap);
    $("#ideas17").innerHTML = open ? ideas() : `<button class="nxlink" id="show17" style="display:block;margin:0 auto">💡 Give me an idea</button>`;
    const sh = $("#show17"); if (sh) sh.onclick = () => { open = true; paint(); };
    app.querySelectorAll("[data-idea]").forEach(b => b.onclick = () => { const i = +b.dataset.idea; if (busy || rec) return; if (tap) return accept(i); ++clipSequence17; clip17(options[i]); });
  };
  paint(); if (past.length) storyScroll();
  $("#cant17").onclick = () => { if (rec){ clearTimeout(timer); try { rec.stop(); } catch(_){} rec = null; } tap = open = true; help.textContent = ""; paint(); };
  const ui = on => { btn.classList.toggle("on", on); lbl.classList.toggle("on", on); lbl.textContent = on ? "Listening… tap when done" : "Tap and answer Misha"; };
  const miss = t => { help.innerHTML = t; open = true; paint(); };
  async function finish(){
    clearTimeout(timer); const r = rec; if (!r) return; rec = null; busy = true; ui(false); lbl.textContent = "Checking…"; btn.disabled = true;
    const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), ASSESS_MS);
    try {
      const wav = await r.stop(); if (!live()) return;
      const res = await fetch(`https://${S.azRegion}.stt.speech.microsoft.com/speech/recognition/conversation/cognitiveservices/v1?language=${COURSE_LANG[CC]}&format=detailed`, {method:"POST", body:wav, signal:ctl.signal, headers:{"Ocp-Apim-Subscription-Key":S.azKey, "Content-Type":"audio/wav; codecs=audio/pcm; samplerate=16000", "Accept":"application/json"}});
      if (!res.ok) throw Error("speech"); const j = await res.json(); if (!live()) return;
      P.stt = P.stt || {}; const m = todayKey().slice(0,7); P.stt[m] = (P.stt[m]||0) + wav.size/32000; saveP();
      const tries = (j.NBest||[]).flatMap(x => [x.Lexical, x.Display]).concat(j.DisplayText).filter(Boolean);
      const hit = tries.map(t => heard17(options, t)).find(i => i >= 0);
      if (hit !== undefined) return accept(hit);
      ex.missed = true; miss(tries.length ? `I heard: <b>${esc(tries[tries.length-1])}</b><br>Try one of these.` : "I couldn’t hear you. Try again a little closer to the phone.");
    } catch(e){ if (live()) miss("I couldn’t check that. Try again, or tap “Can’t speak now”."); }
    finally { clearTimeout(tm); busy = false; if (live()){ btn.disabled = false; ui(false); } }
  }
  btn.onclick = async () => {
    if (busy) return; if (rec) return finish();
    hush17(); help.textContent = ""; busy = true;
    try { const r = await startRec(); if (!live() || tap){ r.stop(); return; } rec = r; ui(true); sfx.mic(); buzz(20); timer = setTimeout(finish, 7000); }
    catch(e){ if (live()){ tap = open = true; help.textContent = "The microphone isn’t available. Say it out loud, then tap your answer."; paint(); } }
    finally { busy = false; }
  };
  const onHush = () => { if (!btn.isConnected){ window.removeEventListener("mishahush", onHush); return; } if (rec){ rec = null; clearTimeout(timer); ui(false); } };
  window.addEventListener("mishahush", onHush);
};

const nineBase17 = nineBuild;
nineBuild = function(level, n){
  const p = pack17(CU), q = nineBase17(level, n);
  if (level === 2) return (p.gaps || q.map(c => ({t:c.phrase, o:c.choices, rule:c.rule}))).map((g,i) => card17("gap", {g, n:i}));
  if (level === 4 && p.earsQ) q.forEach(c => { c.q = p.earsQ[p.ears.indexOf(c.line)]; });
  if (level === 8 && p.last){ const c = q.find(x => x.kind === "challenge"); if (c){ c.line = p.last.line; c.q = p.last; } }
  return q;
};
const pathRender17 = RENDER.path17;
RENDER.path17 = ex => {
  switch (ex.kind){
    case "gap": return gap17(ex);
    case "ears": case "challenge": return ears17(ex);
    case "remember": return past17(ex);
    case "change": return change17(ex);
    case "reply": return reply17(ex);
    default: return pathRender17(ex);
  }
};
