import json,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":780}); pg=ctx.new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append("PE:"+str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(500)
    print("tab present:", pg.evaluate("!!document.querySelector('.seasontab')"))
    pg.screenshot(path="s_home.png")
    pg.click(".seasontab", timeout=5000); pg.wait_for_timeout(300); print("after click:", pg.evaluate("[...document.body.children].map(e=>e.className).join(\"/\")"), errs)
    pass; pg.wait_for_timeout(800)
    print("course now:", pg.evaluate("COURSE+'/'+CC"), "units:", pg.evaluate("UNIT_IDS.join(',')"), "levels:", pg.evaluate("LEVELS.map(l=>l.lessons).join(',')"))
    print("alpha block hidden:", pg.evaluate("(()=>{const e=document.querySelector('.unitcard.alpha');return !e||getComputedStyle(e.closest('.ublk')).display==='none'})()"), "| nav buttons:", pg.evaluate("[...document.querySelectorAll('.tabbar button')].map(b=>b.innerText.replace(/\\n/g,' ')).join(' | ')"))
    pg.screenshot(path="s_xmhome.png", full_page=False)
    # run every lesson of every unit
    res=pg.evaluate("""()=>{const out=[];S.unlockAll=true;
      for(const u of UNIT_IDS){ for(let lv=0;lv<LEVELS.length;lv++){ for(let n=0;n<LEVELS[lv].lessons;n++){
        try{ setUnit(u); const q=buildLesson(lv,n); if(!q.length) throw new Error('empty'); 
             startLesson(lv,u); const L0=L; let types=new Set();
             if(!L0) throw new Error('no L');
             for(let i=0;i<L.queue.length;i++){ L.i=i; types.add(L.queue[i].type); showExercise(); }
             out.push([u,lv,n,q.length,'ok']);
        }catch(e){ out.push([u,lv,n,0,String(e&&e.stack||e).slice(0,200)]); } } } }
      return out}""")
    bad=[r for r in res if r[4]!='ok']; print("lessons run:",len(res),"bad:",bad[:6])
    print("errors:",errs[:5])
    b.close()
