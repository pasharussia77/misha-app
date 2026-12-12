import subprocess,time,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8782"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]; errs=[]
def fail(m): bad.append(m); print("FAIL",m)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780})
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    def boot():
        pg.goto("http://localhost:8782/index.html"); pg.wait_for_timeout(500)
        pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
        pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(400)
        pg.evaluate("()=>{S.unlockAll=true; window.say=()=>Promise.resolve(); window.speak=()=>{}; }")
    boot()
    # 1. tile redo: wrong then right
    for lv in (1,4):
        pg.evaluate(f"()=>{{const u=UNIT_IDS[0]; setUnit(u); const n=LEVELS[{lv}].lessons-1; runQueue(buildLesson({lv},n),{{level:{lv},n,unit:u}});}}"); pg.wait_for_timeout(1500)
        idx=pg.evaluate("()=>L.queue.findIndex(e=>e.type==='tilesRu'||e.type==='tilesEn')")
        got=idx>=0
        if got: pg.evaluate(f"()=>{{L.i={idx}; showExercise();}}")
        if not got: fail(f"level {lv}: no tile exercise found"); continue
        pg.wait_for_timeout(800)
        n=pg.evaluate("()=>document.querySelectorAll('#bank .tile').length")
        pg.click("#bank .tile >> nth=0"); pg.wait_for_timeout(100)
        pg.click("#checkBtn")
        ok1=pg.evaluate("()=>document.querySelector('#footer').className")
        if "no" not in ok1:
            # the first tile happened to be right alone; place the rest in reverse until wrong
            pass
        txt=pg.inner_text("#footer")
        if "Try again" not in txt and "no" in ok1: fail(f"level {lv}: no Try again after mistake: {txt!r}")
        if "no" in ok1:
            g0=pg.evaluate("()=>L.graded"); q0=pg.evaluate("()=>L.queue.length")
            pg.click("#nextBtn"); pg.wait_for_timeout(200)
            if pg.evaluate("()=>document.querySelectorAll('#ans .tile').length")!=0: fail(f"level {lv}: answer not cleared")
            if pg.evaluate("()=>[...document.querySelectorAll('#bank .tile')].some(b=>b.disabled)"): fail(f"level {lv}: tiles still disabled")
            # build the right answer
            ans=pg.evaluate("()=>{const e=L.queue[L.i];return {t:e.tiles,s:(e.s.ru&&e.type==='tilesRu')?e.s.ru:e.s.en}}")
            words=[w for w in ans['s'].replace('́','').split()]
            order=pg.evaluate("""()=>{const e=L.queue[L.i];const tgt=(e.type==='tilesRu'?e.s.ru:e.s.en).split(' ');const used=new Set();return tgt.map(w=>{const k=e.tiles.findIndex((t,i)=>!used.has(i)&&t.replace(/[.,!?]/g,'').toLowerCase()===w.replace(/[.,!?]/g,'').toLowerCase());used.add(k);return k})}""")
            for k in order:
                pg.click(f"#bank .tile[data-k='{k}']"); pg.wait_for_timeout(30)
            pg.click("#checkBtn"); pg.wait_for_timeout(150)
            if "ok" not in pg.evaluate("()=>document.querySelector('#footer').className"): fail(f"level {lv}: right answer not accepted after redo")
            if pg.evaluate("()=>L.queue.length")!=q0: fail(f"level {lv}: redone item was also requeued")
            print("level",lv,"tile redo ok")
        else: print("level",lv,"(first tile alone was right, skipped)")
    # 2. Say it: role picker every time, resume, two roles
    for u in range(0,2):
        pg.evaluate(f"()=>{{const u=UNIT_IDS[{u}]; setUnit(u); startLesson(3,u);}}"); pg.wait_for_timeout(1200)
        if pg.evaluate("()=>L.queue[L.i].type")!="dlgRole": fail("say-it does not start with role picker"); continue
        roles=pg.evaluate("()=>[...document.querySelectorAll('.rolebtn')].map(b=>b.dataset.r)")
        if pg.evaluate("()=>document.querySelectorAll('.rolebtn.done').length")!=0: fail("fresh start shows ticks")
        # pick first role, play 2 steps, quit
        pg.click(f".rolebtn[data-r='{roles[0]}']"); pg.click("#play"); pg.wait_for_timeout(500)
        pg.evaluate("()=>{L.i+=2; showExercise(); saveResume();}"); pg.wait_for_timeout(300)
        pg.evaluate("()=>home()"); pg.wait_for_timeout(300)
        pg.evaluate(f"()=>{{const u=UNIT_IDS[{u}]; startLesson(3,u);}}"); pg.wait_for_timeout(1200)
        if pg.evaluate("()=>L.queue[L.i].type")!="dlgRole": fail(f"unit {u}: after quit and return, no role picker")
        if pg.evaluate("()=>document.querySelectorAll('.rolebtn.done').length")!=0: fail(f"unit {u}: ticks after return")
        # pick role 1 and finish it (jump to dlgDone), then role 2
        for r in roles[:2]:
            pg.click(f".rolebtn[data-r='{r}']"); pg.click("#play"); pg.wait_for_timeout(400)
            n=pg.evaluate("()=>L.queue.slice(L.i).filter(e=>e.type==='speak'||e.type==='dlgHear'||e.type==='dlgBuild').length")
            pg.evaluate("()=>{while(L.queue[L.i].type!=='dlgDone'){L.i++;} showExercise();}"); pg.wait_for_timeout(500)
            if pg.evaluate("()=>L.queue[L.i].type")!="dlgRole" and not pg.query_selector(".rolebtn"):
                pg.evaluate("()=>{ if(L.queue[L.i].type==='dlgDone') advance(); }"); pg.wait_for_timeout(400)
            if not pg.query_selector(".rolebtn"): fail(f"unit {u}: no picker after role {r}")
            if n<2: fail(f"unit {u}: role {r} has only {n} steps")
        nd=pg.evaluate("()=>document.querySelectorAll('.rolebtn.done').length")
        if nd!=2: fail(f"unit {u}: expected 2 ticks, got {nd}")
        # ticked role still tappable
        pg.click(f".rolebtn[data-r='{roles[0]}']"); pg.click("#play"); pg.wait_for_timeout(300)
        if pg.evaluate("()=>L.queue[L.i].type")=="dlgRole": fail(f"unit {u}: ticked role not tappable")
        print("unit",u,"say-it journey checked")
    if errs: fail("page errors: "+"; ".join(errs[:3]))
    b.close()
srv.terminate()
print("JOURNEY","PASS" if not bad else "FAIL %d"%len(bad))
