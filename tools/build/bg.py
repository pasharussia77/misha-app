import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":390,"height":780})
        await pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
        await pg.goto("file:///home/claude/misha-app/index.html"); await pg.wait_for_timeout(2000)
        await pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
        await pg.click(".seasontab"); await pg.fill("#sgIn","$7791"); await pg.click("#sgOk"); await pg.wait_for_timeout(700)
        print(await pg.evaluate("""()=>{const o=[];let e=document.querySelector('.top')||document.body;while(e){const cs=getComputedStyle(e);o.push(e.tagName+'.'+e.className+'#'+e.id+' bg='+cs.backgroundColor+' img='+cs.backgroundImage.slice(0,30));e=e.parentElement}
          return document.body.className+'\\n'+o.join('\\n')}"""))
        await b.close()
asyncio.run(main())
