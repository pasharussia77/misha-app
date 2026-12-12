from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={"width":390,"height":780}); pg=ctx.new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append("PE:"+str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.click(".seasontab"); pass; pg.wait_for_timeout(600)
    pg.evaluate("S.unlockAll=true; S.azKey=null; startLesson(3,3)"); pg.wait_for_timeout(400)
    seen=[]; shots=0
    for step in range(260):
        if pg.evaluate("!!document.querySelector('.splash')"): pg.click('#go'); pg.wait_for_timeout(100); continue
        t=pg.evaluate("L ? (L.i>=L.queue.length ? 'END' : L.queue[L.i].type) : 'NOL'")
        if not seen or seen[-1]!=t: seen.append(t)
        if t in("END","NOL"): break
        if pg.evaluate("!!document.querySelector('.donescreen, .finish, #finishWrap')"): break
        if t=="dlgShow":
            for _ in range(40):
                if pg.evaluate("document.querySelector(\"#go\").textContent")=="Continue": break
                pg.click("#go"); pg.wait_for_timeout(60)
            pg.click("#go")
        elif t=="dlgHear": pg.click("#go")
        elif t=="storyQ":
            k=pg.evaluate("L.queue[L.i].answer"); pg.click(f'.opts .opt[data-k="{k}"]'); pg.click("#checkBtn"); pg.click("#footer .btn, #go, .footer .btn >> nth=0")
        elif t in ("dlgBuild","dlgHearBuild"):
            tiles=pg.evaluate("(()=>{const ex=L.queue[L.i];return (ex.ln?ex.ln.t:ex.t).split(/\\s+/).map(x=>x.replace(/[.,!?¿¡«»]/g,'')).filter(Boolean)})()")
            for w in tiles:
                idx=pg.evaluate("""(w)=>{const ex=L.queue[L.i]; const used=[...document.querySelectorAll('#ans .tile')].map(b=>+b.dataset.a); return ex.tiles.findIndex((t,k)=>t===w && !used.includes(k))}""",w)
                try: pg.click(f'#bank .tile[data-k="{idx}"]', timeout=3000)
                except Exception as e:
                    print('CLICKFAIL',w,idx,pg.evaluate('L.i+":"+JSON.stringify(L.queue[L.i].tiles)'),pg.evaluate('document.querySelector("#app").innerText.slice(0,200)')); pg.screenshot(path='s_fail.png'); raise SystemExit
            pg.click("#checkBtn"); 
            ok=pg.evaluate("document.querySelector('#ans').classList.contains('ok')"); 
            if not ok: print("BUILD FAIL",tiles)
            if shots==0: pg.screenshot(path="s_build.png"); shots=1
            pg.click("#footer .btn, .footer .btn >> nth=0")
        elif t=="dlgRole":
            if pg.evaluate("document.querySelector('#fin').disabled"):
                pg.screenshot(path="s_role.png"); pg.click('.rolebtn[data-r="tikhon"]')
            else: pg.click("#fin")
        elif t=="speak":
            pass
            if shots<2: pg.screenshot(path="s_say1.png")
            pg.click("#skip"); pg.wait_for_timeout(250)
            if shots<2: pg.screenshot(path="s_say2.png"); shots=2
            pg.evaluate("1")
            # judge buttons after skip
            try: pg.click("#right", timeout=1500)
            except Exception as e: pass
            try: pg.click("#footer .btn >> nth=0", timeout=1000)
            except Exception: pass
        elif t=="dlgDone": pass
        else: print("unknown step",t); break
        pg.wait_for_timeout(120)
    print("seen:",seen); print("roles:",pg.evaluate("JSON.stringify(S.xmRoles)")); print("L.i/total",pg.evaluate("L?L.i+'/'+L.queue.length:'-'"), "errs",errs[:3])
    b.close()
