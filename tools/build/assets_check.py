# Release check: opens every Christmas lesson on a clean phone and fails if a picture or voice it shows/plays
# was NOT part of the "get ready" list (the loading screen + background download).
import re,json,sys,subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8769"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":780}); pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("http://localhost:8769/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(300); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'", timeout=90000); pg.wait_for_timeout(500)   # the tab now saves the whole special first (loading screen), then opens it
    res=pg.evaluate("""async()=>{
      xmWarmStarted=true; await xmImages(); const warmIds=new Set();
      for(const un of Object.values(COURSES.xm.units)){ (await xmIds(un)).forEach(i=>warmIds.add(i)); await xmEnsure(un); xmReady.add(un); }
      const abs=u=>new URL(u,location.href).href; const warmImgs=new Set(xmImgs.map(i=>i.src));
      const appImgs=new Set([...Object.values(CHIP),...Object.values(SCENE_IMG),...Object.values(DRESS).flatMap(o=>Object.values(o))].filter(u=>/^img\\//.test(u)).map(abs));
      const seen=new Set(); const mo=new MutationObserver(ms=>ms.forEach(m=>{ const scan=n=>{ if(n.nodeType!==1) return; if(n.tagName==='IMG') seen.add(n.src); n.querySelectorAll&&n.querySelectorAll('img').forEach(i=>seen.add(i.src)); }; m.addedNodes.forEach(scan); if(m.type==='attributes'&&m.target.tagName==='IMG') seen.add(m.target.src); }));
      mo.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['src']});
      const played=new Set(); const _pu=playUrl; playUrl=function(u,r){ played.add(u); return _pu(u,r); };
      const cyr=/[\\u0400-\\u04FF]/; const txt=new Set(); const walk=(o)=>{ if(typeof o==='string'){ if(cyr.test(o)) txt.add(o); } else if(o&&typeof o==='object'){ for(const k in o) walk(o[k]); } };
      S.unlockAll=true; let lessons=0;
      for(const u of UNIT_IDS){ for(let lv=0;lv<LEVELS.length;lv++){ for(let n=0;n<LEVELS[lv].lessons;n++){
        setUnit(u); startLesson(lv,u); lessons++; walk(L.queue);
        for(let i=0;i<L.queue.length;i++){ L.i=i; showExercise(); await new Promise(r=>setTimeout(r,5)); } } } }
      const missImg=[...seen].filter(s=>/\\/img\\/[^/]+\\.webp/.test(s)&&!warmImgs.has(s)&&!appImgs.has(s));
      const missAud=[...played].filter(u=>!xmMem.has(u));
      const missTxt=[]; txt.forEach(t=>{ const pieces=[t,...tokensRu(t)]; pieces.forEach(x=>{ const id=vpFind(x,false,null); if(id&&!warmIds.has(id)) missTxt.push(x); }); });
      return {lessons,imgsSeen:seen.size,missImg,missAud,missTxt:[...new Set(missTxt)].slice(0,20),warmIds:warmIds.size,warmImgs:warmImgs.size};
    }""")
    print(json.dumps(res,ensure_ascii=False)[:1500]); print("errors:",errs[:3])
    ok=not(res['missImg'] or res['missAud'] or res['missTxt']); print("ASSET CHECK:", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
finally: srv.terminate()
