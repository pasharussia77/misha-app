"""Say-it part picker: tap = visible selection, several parts at once all get played, taps never silently do nothing."""
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8796"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]
def fail(m): bad.append(m); print("FAIL",m,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780}); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8796/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(400)
    pg.evaluate("()=>{S.unlockAll=true; window.say=()=>Promise.resolve(); window.speak=()=>{};}")
    for u in range(7):
        pg.evaluate(f"()=>{{const u=UNIT_IDS[{u}]; setUnit(u); startLesson(3,u);}}"); pg.wait_for_timeout(700)
        roles=pg.evaluate("()=>[...document.querySelectorAll('.rolebtn')].map(b=>b.dataset.r)")
        if pg.query_selector("#play:not([hidden])"): fail(f"u{u}: Play visible with nothing selected")
        pg.click(f".rolebtn[data-r='{roles[0]}']"); pg.click(f".rolebtn[data-r='{roles[1]}']")
        if pg.evaluate("()=>document.querySelectorAll('.rolebtn.picked').length")!=2: fail(f"u{u}: two taps did not show two selected")
        pg.click(f".rolebtn[data-r='{roles[1]}']")
        if pg.evaluate("()=>document.querySelectorAll('.rolebtn.picked').length")!=1: fail(f"u{u}: tapping again did not deselect")
        pg.click(f".rolebtn[data-r='{roles[1]}']")
        pg.click("#play"); pg.wait_for_timeout(300)
        q=pg.evaluate("()=>L.queue.slice(L.i).filter(e=>['speak','dlgHear','dlgBuild'].includes(e.type)).map(e=>e.type+':'+e.who)")
        lines=pg.evaluate("()=>L.queue.find(e=>e.type==='dlgRole'||e.type==='dlgDone').lines||null")
        mine=set(roles[:2]); 
        n_hear=[x for x in q if x.startswith('dlgHear')]; n_my=[x for x in q if x.startswith('speak')]
        if not n_my: fail(f"u{u}: no speaking steps")
        if any(x.split(':')[1] not in mine for x in n_my): fail(f"u{u}: speaking step for a part that was not picked")
        if any(x.split(':')[1] in mine for x in n_hear): fail(f"u{u}: picked part is spoken by the app")
        roles_spoken={x.split(':')[1] for x in n_my}
        if roles_spoken!=mine: fail(f"u{u}: only {roles_spoken} of {mine} are played")
        # play through and check ticks for both
        pg.evaluate("()=>{while(L.queue[L.i].type!=='dlgDone'){L.i++;} showExercise();}"); pg.wait_for_timeout(500)
        d=pg.evaluate("()=>[...document.querySelectorAll('.rolebtn.done')].map(b=>b.dataset.r)")
        if set(d)!=mine: fail(f"u{u}: ticks {d} instead of {mine}")
        if pg.evaluate("()=>document.querySelectorAll('.rolebtn.picked').length")!=0: fail(f"u{u}: selection not cleared for next round")
        # third round: pick a role not yet done
        rest=[r for r in roles if r not in mine]
        if rest:
            pg.click(f".rolebtn[data-r='{rest[0]}']"); pg.click("#play"); pg.wait_for_timeout(300)
            if pg.evaluate("()=>L.queue[L.i].type")=="dlgRole": fail(f"u{u}: third pick did nothing")
    if errs: fail("page errors "+"; ".join(errs[:2]))
    b.close()
srv.terminate()
print("PICKER TEST","PASS" if not bad else "FAIL %d"%len(bad))
