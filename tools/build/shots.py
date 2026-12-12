from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={"width":390,"height":780}).new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; enterSeason(SEASONALS[0]); S.unlockAll=true; home();}""")
    pg.wait_for_timeout(400)
    pg.evaluate("startLesson(0,1)"); pg.wait_for_timeout(500); pg.screenshot(path="x_words.png")
    pg.evaluate("L.i=2; showExercise()"); pg.wait_for_timeout(500); pg.screenshot(path="x_pick.png")
    pg.evaluate("startLesson(3,1)"); pg.wait_for_timeout(400)
    for i in range(7):
        pg.evaluate("(()=>{const b=document.querySelector('#go'); if(b) b.click();})()"); pg.wait_for_timeout(250)
    pg.screenshot(path="x_story.png")
    pg.evaluate("home()"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('[data-guide=\"2\"]').click()"); pg.wait_for_timeout(600); pg.screenshot(path="x_guide.png")
    print(errs)
