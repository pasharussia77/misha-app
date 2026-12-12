import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":390,"height":780})
        errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
        await pg.goto("file:///home/claude/misha-app/index.html"); await pg.wait_for_timeout(2000)
        await pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
        await pg.wait_for_timeout(500)
        await pg.screenshot(path="/home/claude/build/s_home.png")
        # enter xm
        await pg.evaluate("enterSeason('xmas')") if False else None
        await pg.click(".seasontab"); await pg.wait_for_timeout(300)
        await pg.fill("#sgIn","$7791"); await pg.click("#sgOk")
        await pg.wait_for_timeout(700); await pg.screenshot(path="/home/claude/build/s_xm.png")
        r=await pg.evaluate("""()=>{ // finish a few lessons in xm then leave and read dashboard
          S.stars=5; save(); return COURSE+':'+UNIT_IDS.join(',');}""")
        print(r)
        await pg.evaluate("leaveSeason()")
        res=await pg.evaluate("""()=>{
          const out={};
          out.report=(()=>{ try{ const h=childReportC(P.profiles[0], "xm"); return (typeof h==="string"&&h.includes("Christmas units"))?'ok':'noprog'; }catch(e){return 'ERR '+e.message}})();
          out.course=COURSE+':'+CC+':'+CONTENT+':'+UNIT_IDS.length;
          return out;}""")
        print(res)
        pm=await pg.evaluate("""()=>{ try{ progressManager(P.profiles[0].id,'xm',()=>home()); return document.body.innerText.slice(0,300);}catch(e){return 'ERR '+e.message}}""")
        print(pm.replace("\n"," | "))
        await pg.screenshot(path="/home/claude/build/s_pm.png")
        print("levels",await pg.evaluate("LEVELS.map(l=>l.lessons).join()"))
        await pg.evaluate("useCourse('ru')")
        print("after ru levels",await pg.evaluate("LEVELS.map(l=>l.lessons).join()+' units '+UNIT_IDS.length"))
        print("errs",errs)
        await b.close()
asyncio.run(main())
