from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":780}); pg=ctx.new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append("PE:"+str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.click(".seasontab"); pass; pg.wait_for_timeout(600)
    pg.screenshot(path="s_home.png")
    pg.evaluate("S.unlockAll=true; S.azKey=null; startLesson(0,7)"); pg.wait_for_timeout(500)
    pg.screenshot(path="s_show.png")
    pg.click(".dline:nth-child(4) .dbub"); pg.wait_for_timeout(300); pg.click(".dline:nth-child(6) .dbub"); pg.wait_for_timeout(300)
    pg.screenshot(path="s_show2.png")
    pg.evaluate("startLesson(2,7)"); pg.wait_for_timeout(600)
    pg.screenshot(path="s_hear.png")
    pg.evaluate("speaker='tikhon'; setTalking(true)"); pg.wait_for_timeout(250)
    pg.screenshot(path="s_hear_talk.png")
    print(pg.evaluate("document.querySelector('.xmface').dataset.f"))
    pg.evaluate("setTalking(false); next()")
    pg.evaluate("L.queue.splice(L.i,0,{type:'dlgHearBuild',i:0,n:1,who:'tikhon',t:'Я сейча́с хочу́ конфе́ты!',e:'x',tiles:['Я','сейча́с','хочу́','конфе́ты!','борщ']}); showExercise()"); 
    errs and print(errs)
    b.close()
