import json,subprocess,time,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8774"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
JS=r"""
async (u) => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const issues = []; const add = (kind, d) => issues.push({kind, ...d});
  if (!window.__log){ window.__log = []; const o = say; say = function(t,s,w){ window.__log.push([String(t), !!s, w||null]); return o(t,s,w); }; }
  S.unlockAll = true; setUnit(u); xmReady.add(UNITS[u]);
  const lines = UNITS[u].lines, key = t => VKEY(t), byKey = new Map(lines.map(l => [key(l.t), l]));
  const engs = lines.map(l => l.e).filter(e => e.length > 7);
  const steps = {};
  const check = async (lv, tag) => {
    const t = L.queue[L.i], type = t.type; steps[type] = (steps[type]||0) + 1;
    const n0 = window.__log.length; await sleep(260);
    const rc = window.__log.slice(n0);
    if (rc.length > 1) add("double-play-at-open", {lv, type, tag, calls: rc.map(c => c[0].slice(0,25))});
    rc.forEach(c => { const l = byKey.get(key(c[0])); if (l && c[2] !== l.who) add("wrong-voice-at-open", {lv, type, text: c[0].slice(0,25), who: c[2], expect: l.who}); });
    const faces = document.querySelectorAll(".xmface:not(.xmbody)").length; if (faces) add("head-only-figure", {lv, type, n: faces});
    const vis = [...document.querySelectorAll(".body *")].filter(e => !e.children.length && e.offsetParent !== null && !e.closest("[hidden]") && !e.hidden).map(e => e.textContent);
    engs.forEach(e => { if (!(lv === 3 && type === "speak") && vis.some(v => v.includes(e))) add("english-visible-before-tap", {lv, type, english: e.slice(0,30)}); });
    const f = document.querySelector("#footer"); if (f){ const fr = f.getBoundingClientRect();
      document.querySelectorAll("#rec,#recLbl,#recNote,#hintBtn,.speaker,.tile,.dbub,#rep").forEach(e => { const r = e.getBoundingClientRect(); if (r.height && e.offsetParent !== null && r.bottom > fr.top + 2 && r.top < fr.top - 2 + 0 && r.top < fr.bottom) add("covered-by-bottom-bar", {lv, type, el: e.id || e.className}); }); }
    /* tap every sound button and the translation lines */
    for (const el of [...document.querySelectorAll("[data-say],[data-slow],[data-hear],#rep,#hintBtn")]){
      const n1 = window.__log.length; el.click(); await sleep(90);
      window.__log.slice(n1).forEach(c => { const l = byKey.get(key(c[0])); if (l && c[2] !== l.who) add("wrong-voice-on-tap", {lv, type, el: el.id || el.className, text: c[0].slice(0,25), who: c[2], expect: l.who}); });
    }
    for (const el of [...document.querySelectorAll(".dtap")]){ const n1 = window.__log.length; el.click(); await sleep(200); if (window.__log.length > n1) add("translation-tap-replays", {lv, type}); const b = el.closest(".dbub"); if (!b || !b.querySelector(".den") || b.querySelector(".den").hidden) add("english-not-in-bubble", {lv, type}); }
  };
  for (const lv of [2]){
    startLesson(lv, u); await sleep(200);
    for (let i = 0; i < 80 && L && L.queue[L.i]; i++){ await check(lv, "i"+L.i); const before = L.i; advance(); await sleep(60); if (!L || L.i === before || L.i >= L.queue.length) break; if (document.querySelector(".xmload")) break; }
  }
  const roles = [...new Set(lines.map(l => l.who))];
  for (const role of roles){
    startLesson(3, u); await sleep(250);
    const rb = document.querySelector(`.rolebtn[data-r="${role}"]`); if (!rb){ add("no-role-button", {role}); continue; }
    if (!rb.querySelector(".xmbody img")) add("role-without-body", {role});
    rb.click(); document.querySelector('#play').click(); await sleep(200);
    for (let i = 0; i < 60 && L && L.queue[L.i] && L.queue[L.i].type !== "dlgRole"; i++){ await check(3, role+":"+L.i); advance(); await sleep(60); }
  }
  /* every line must have its own character clip, otherwise the phone voice would speak it */
  lines.forEach(l => { const m = VP.ru.maps[l.who]; const ks = vVariants(VKEY(l.t)); if (!m || !ks.some(k => m.get(k))) add("line-without-character-clip", {who: l.who, text: l.t.slice(0,30)}); });
  return {steps, issues};
}
"""
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":780}); pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8774/index.html"); pg.wait_for_timeout(800)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(300); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'", timeout=90000); pg.wait_for_timeout(500)
    units=pg.evaluate("UNIT_IDS")
    allv={}
    for u in units:
        r=pg.evaluate(JS,u)
        print("unit",u,"steps",json.dumps(r["steps"]),flush=True)
        for i in r["issues"]:
            k=i["kind"]; allv.setdefault(k,[]).append((u,i))
    print("\n=== ISSUE SUMMARY ===")
    for k,v in allv.items():
        print(k,len(v)); 
        seen=set()
        for u,i in v:
            sig=(i.get("type"),i.get("lv"),i.get("el"),i.get("english"),i.get("role"))
            if sig in seen: continue
            seen.add(sig); print("   u%s"%u,json.dumps({a:b for a,b in i.items() if a!="kind"},ensure_ascii=False)[:230])
    print("page errors:",errs[:3])
    b.close()
srv.terminate()
