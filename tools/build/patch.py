import re,hashlib,json,os,sys
from PIL import Image
SRC="/home/claude/misha-app/index.html"
ORIG="/home/claude/build/index.orig.html"
if not os.path.exists(ORIG): open(ORIG,"w").write(open(SRC).read())
h=open(ORIG,encoding="utf-8").read()
def sub1(old,new,cnt=1):
    global h
    assert h.count(old)==cnt, (h.count(old), old[:80])
    h=h.replace(old,new)
# --- hooks ---
sub1('const stKey = (id, c) => c==="es" ? profKey(id) + ":es" : profKey(id);','const stKey = (id, c) => (c && c!=="ru") ? profKey(id) + ":" + c : profKey(id);')
sub1('const COURSE_NAMES = {ru:"Russian", es:"Spanish"}, COURSE_FLAGS = {ru:"🇷🇺", es:"🇪🇸"};','const COURSE_NAMES = {ru:"Russian", es:"Spanish", xm:"Christmas"}, COURSE_FLAGS = {ru:"🇷🇺", es:"🇪🇸", xm:"🎄"};')
sub1('function ensureCourse(){ const c =','function ensureCourse(){ if (COURSE==="xm") return; const c =')
sub1('''  const tabs = [["home","🏠","Learn"],["quests","🎯","Quests"],["practice","🏋️","Practice"],["badges","🏅","Badges"],["misha","🐿️",MN()]];''','''  const tabs = COURSE==="xm" ? [["home","🎄","Christmas"],["xmexit","🏠","Back to Misha"]] : [["home","🏠","Learn"],["quests","🎯","Quests"],["practice","🏋️","Practice"],["badges","🏅","Badges"],["misha","🐿️",MN()]];''')
sub1('''  const go = {home:() => home(),''','''  const go = {xmexit:() => leaveSeason(), home:() => home(),''')
sub1('''  app.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => { sfx.swoosh(); go[b.dataset.tab](); });
}''','''  app.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => { sfx.swoosh(); go[b.dataset.tab](); });
  wireSeasonTabs();
}''')
sub1('''function home(){
  if (L) L = null;
  document.body.classList.remove("popopen");''','''function home(){
  if (L) L = null;
  document.body.classList.remove("popopen");
  document.body.classList.toggle("xmode", COURSE==="xm");''')
sub1('''  else { mood = "sleepy"; msg = "I missed you! Ready for a quick lesson?"; }
  app.innerHTML = `
    <div class="top">''','''  else { mood = "sleepy"; msg = "I missed you! Ready for a quick lesson?"; }
  if (COURSE==="xm"){ mood = "hello"; msg = "Merry Christmas! Stories from Grandma and Grandpa’s house."; }
  app.innerHTML = `
    <div class="top">''')
sub1('''    ${navHTML("home")}`;
  app.querySelectorAll("[data-level]")''','''    ${seasonTabsHTML()}
    ${navHTML("home")}`;
  app.querySelectorAll("[data-level]")''')
sub1("    return STORY.map((st, i) => st.q ? {type:\"storyQ\", step:i, ...st} : {type:\"storyLine\", step:i, ...st});","    const un = UNITS[CU], ST = (un.stories && un.stories[Math.min(n, un.stories.length-1)]) || STORY;\n    return ST.map((st, i) => st.q ? {type:\"storyQ\", step:i, ...st} : {type:\"storyLine\", step:i, ...st});")
sub1('<p class="prompt">${UNITS[CU].storyTitle}</p>','<p class="prompt">${storyTitleNow()}</p>',2)
sub1(':not(.badstart):not(script):not(style):not(link){display:none!important',':not(.badstart):not(.seasongate):not(.xmload):not(script):not(style):not(link){display:none!important')
sub1('.party,.badstart,script,style,link,noscript,meta,title"));','.party,.badstart,.seasongate,.xmload,script,style,link,noscript,meta,title"));')

# --- v2: content marker, course lists, dashboard ---
sub1('let CC = "ru";                  /* the course whose content is loaded right now */','let CC = "ru";                  /* the language course whose content is loaded right now */\nlet CONTENT = "ru";             /* the content set loaded right now (ru, es or a seasonal special) */')
sub1('const C = COURSES[c] || COURSES.ru; CC = COURSES[c] ? c : "ru";','const C = COURSES[c] || COURSES.ru; CC = COURSES[c] ? (seasonOf(c) ? "ru" : c) : "ru"; CONTENT = COURSES[c] ? c : "ru"; setLevelCounts(CONTENT);')
sub1('if (CC !== COURSE) useCourse(COURSE); }','if (CC !== COURSE || CONTENT !== COURSE) useCourse(COURSE); }')
sub1('function withContent(c, fn){ const old = CC, oldU = CU;','function withContent(c, fn){ const old = CONTENT, oldU = CU;')
sub1('const bothAll = ["ru","es"].every(c => stateOf(p.id, c).unlockAll);','const bothAll = COURSES_ALL().every(c => stateOf(p.id, c).unlockAll);')
sub1('P.profiles.filter(p => ["ru","es"].every(c => stateOf(p.id, c).unlockAll)).length','P.profiles.filter(p => COURSES_ALL().every(c => stateOf(p.id, c).unlockAll)).length')
sub1('const id = el.dataset.p; ["ru","es"].forEach(c => editKidState(id, c, s2 => { s2.unlockAll = el.checked; }));','const id = el.dataset.p; COURSES_ALL().forEach(c => editKidState(id, c, s2 => { s2.unlockAll = el.checked; }));')
sub1('Each tick applies to both languages of that student.','Each tick applies to both languages and the Christmas special of that student.')
sub1('${["ru","es"].map(x => `<button data-dc=','${COURSES_ALL().map(x => `<button data-dc=')
sub1('${["ru","es"].map(x => `<button data-pmc=','${COURSES_ALL().map(x => `<button data-pmc=')
sub1('P.profiles.forEach(p => ["ru","es"].forEach(c => { try { const raw = localStorage.getItem(stKey(p.id, c));','P.profiles.forEach(p => COURSES_SYNC().forEach(c => { try { const raw = localStorage.getItem(stKey(p.id, c));')
sub1('for (const p of P.profiles) for (const c of ["ru","es"]){','for (const p of P.profiles) for (const c of COURSES_SYNC()){')
sub1('localStorage.removeItem(stKey(p.id, "es"));','COURSES_SYNC().forEach(c => localStorage.removeItem(stKey(p.id, c)));',2)
sub1('es = clone(stateOf(p.id, "es")); delete s.azKey; delete es.azKey; return {profile:p, state:s, stateEs:es};','es = clone(stateOf(p.id, "es")), xm = clone(stateOf(p.id, "xm")); delete s.azKey; delete es.azKey; delete xm.azKey; return {profile:p, state:s, stateEs:es, stateXm:xm};')
sub1('if (x.stateEs) writeS(x.profile.id, "es", x.stateEs);','if (x.stateEs) writeS(x.profile.id, "es", x.stateEs); if (x.stateXm) writeS(x.profile.id, "xm", x.stateXm);')
sub1('fs("prog", c==="es" ? "📚 Sounds and units" : "📚 Letters and units", `${bar(c==="es" ? "Sounds of Spanish" : "Letters", Math.min(s.alpha||0, ALPHA.length), ALPHA.length)}','fs("prog", c==="xm" ? "🎄 Christmas units" : c==="es" ? "📚 Sounds and units" : "📚 Letters and units", `${c==="xm" ? "" : bar(c==="es" ? "Sounds of Spanish" : "Letters", Math.min(s.alpha||0, ALPHA.length), ALPHA.length)}')
sub1('plus ${c==="es" ? "the sounds" : "the 33 letters"}.','plus ${c==="xm" ? "stories and dialogues" : c==="es" ? "the sounds" : "the 33 letters"}.')
sub1('  const sections = [\n    {id:"alpha", icon:"🔤"','  const sections = [\n    ...(pmC==="xm" ? [] : [{id:"alpha", icon:"🔤"')
sub1('d:(s.alpha||0) > i ? 1 : 0, n:1}))},','d:(s.alpha||0) > i ? 1 : 0, n:1}))}]),')


# --- v3: speak step shows a title override and a context line in recall mode ---
sub1('const title = ex.lt ? (','const title = ex.title ? ex.title : ex.lt ? (')
sub1('else if (mode==="recall") top = `<div class="card">','else if (mode==="recall") top = `${ex.ctx||""}<div class="card">')

# --- content module ---
mod=open("/home/claude/build/xm_module.js",encoding="utf-8").read()
mod=re.sub(r'"([^"]*)"\.replace\("\'", "[^"]*"\)', lambda m: 'R("%s")'%m.group(1), mod)
assert ".replace(\"'\"" not in mod
# pictures -> webp
os.makedirs("/home/claude/misha-app/img",exist_ok=True)
pics={}
for f in os.listdir("/home/claude/xmpics/raw"):
    k=f[:-4]; hid=hashlib.sha1(("xm_"+k).encode()).hexdigest()[:12]
    im=Image.open("/home/claude/xmpics/raw/"+f).convert("RGB").resize((512,512),Image.LANCZOS)
    im.save(f"/home/claude/misha-app/img/{hid}.webp","WEBP",quality=82,method=6); pics[k]=hid
for k,v in pics.items(): mod=mod.replace("{{PIC:%s}}"%k,v)
missing=re.findall(r"\{\{PIC:(\w+)\}\}",mod); print("missing pics:",missing)
gl=json.load(open("/home/claude/build/gloss.json",encoding="utf-8")) if os.path.exists("/home/claude/build/gloss.json") else {}
mod=mod.replace("{{PICMAP}}",json.dumps(pics))
mod=mod.replace("{{GLOSS}}",json.dumps(gl,ensure_ascii=False))
mod=mod.replace('const XM_GLOSS = Object.assign({}, GLOSS, XM_GLOSS_EXTRA);','const XM_GLOSS = Object.assign({}, COURSES.ru.gloss, XM_GLOSS_EXTRA);\nCOURSES.xm = {units:XM_UNITS, unitIds:[1,2,3,4,5,6,7], gloss:XM_GLOSS, letters:COURSES.ru.letters, abc:COURSES.ru.abc, alpha:COURSES.ru.alpha, items:COURSES.ru.items, shopLine:COURSES.ru.shopLine, who:COURSES.ru.who};')
anchor="/* ---------- Tablet: when installed on a big screen"
assert h.count(anchor)==1
h=h.replace(anchor, mod+"\n"+anchor)
# --- css ---
css=open("/home/claude/build/xm.css",encoding="utf-8").read()
i=h.index("</style>"); h=h[:i]+css+"\n"+h[i:]
# --- version ---
ver=sys.argv[1] if len(sys.argv)>1 else "16.16.0 (December 10, 2026, 11:00 PM EST)"
sub1('const APP_VERSION = "16.15.0 (December 10, 2026, 9:43 AM EST)";','const APP_VERSION = "%s";'%ver)
open(SRC,"w",encoding="utf-8").write(h)
s=open("/home/claude/misha-app/sw.js").read().replace('misha-app-v80','misha-app-v82').replace('misha-app-v81','misha-app-v82'); open("/home/claude/misha-app/sw.js","w").write(s)
print("patched",len(h))
