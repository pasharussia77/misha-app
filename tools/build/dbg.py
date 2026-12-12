from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={"width":390,"height":780}).new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append("PE:"+str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(500)
    print(pg.evaluate("(()=>{const t=document.querySelector('.seasontab');const r=t.getBoundingClientRect();const e=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return [r.x,r.y,r.width,r.height,e&&e.className, typeof t.onclick]})()"))
    pg.evaluate("document.querySelector('.seasontab').click()"); pg.wait_for_timeout(300)
    print("gate:",pg.evaluate("!!document.querySelector('.seasongate')"), errs)
    print(pg.evaluate("[...document.body.children].map(e=>e.tagName+'.'+e.className).join(' ')"))
    pg.evaluate("window.__e=[];window.addEventListener('error',e=>__e.push(e.message)); try{ seasonGate(SEASONALS[0]); }catch(e){ __e.push('X'+e.message+e.stack) }")
    print(pg.evaluate("__e"), pg.evaluate("!!document.querySelector('.seasongate')"))
    print(pg.evaluate("[typeof seasonGate, String(seasonGate).slice(0,120), JSON.stringify(SEASONALS), document.body.children.length]"))
    print(pg.evaluate("""()=>{const log=[];const bg=document.createElement('div');bg.className='seasongate';document.body.appendChild(bg);log.push(document.body.children.length);
      log.push(!!document.querySelector('.seasongate'));
      seasonGate(SEASONALS[0]); log.push(document.body.children.length); log.push([...document.body.children].map(e=>e.className));
      return log}"""))
    pg.evaluate("document.querySelectorAll('.seasongate').forEach(e=>e.remove()); seasonGate(SEASONALS[0]); window.__t=[]; [0,50,150,400].forEach(t=>setTimeout(()=>__t.push([t,document.querySelectorAll('.seasongate').length, document.activeElement&&document.activeElement.id]),t))")
    pg.wait_for_timeout(700); print(pg.evaluate("__t"))
    print(pg.evaluate("document.querySelector('.seasongate') && getComputedStyle(document.querySelector('.seasongate')).display"))
