from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={"width":390,"height":780}).new_page()
    logs=[]; pg.on("console", lambda m: logs.append(m.text)); pg.on("pageerror", lambda e: logs.append("PE:"+str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();
      const o=seasonGate; window.seasonGate=function(s){console.log('gate called',!!s); return o(s)};
      const orig=document.body.appendChild.bind(document.body);
      new MutationObserver(m=>m.forEach(x=>{x.removedNodes.forEach(n=>console.log('removed',n.className||n.tagName)); x.addedNodes.forEach(n=>console.log('added',n.className||n.tagName))})).observe(document.body,{childList:true});
      ['pointerdown','pointerup','click','touchstart'].forEach(t=>document.addEventListener(t,e=>console.log(t,e.target.tagName,e.target.className,!!e.target.closest('.seasontab')),true)); new MutationObserver(m=>console.log('app mutated',m.length)).observe(document.getElementById('app'),{childList:true});}""")
    pg.wait_for_timeout(300)
    box=pg.locator('.seasontab').bounding_box(); x=box['x']+box['width']/2; y=box['y']+box['height']/2
    pg.mouse.move(x,y); pg.mouse.down()
    print(pg.evaluate("(()=>{const t=document.querySelector('.seasontab');const r=t.getBoundingClientRect();const e=document.elementFromPoint(%f,%f);return [JSON.stringify(r), e&&e.className, getComputedStyle(t).pointerEvents, getComputedStyle(t).transform, document.body.className]})()"%(x,y)))
    pg.wait_for_timeout(100)
    print(pg.evaluate("(()=>{const t=document.querySelector('.seasontab');return t?JSON.stringify(t.getBoundingClientRect()):'gone'})()"))
    pg.mouse.up(); pg.wait_for_timeout(300); print(logs)
