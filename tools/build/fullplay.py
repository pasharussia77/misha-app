"""Plays every level of every Christmas unit through the real buttons, quits at random steps and resumes. Usage: python3 fullplay.py [seed]"""
import subprocess,time,sys,random,json
from playwright.sync_api import sync_playwright
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
srv=subprocess.Popen(["python3","-m","http.server","8791"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]; errs=[]
def fail(m):
    if m not in bad: bad.append(m); print("FAIL",m,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780})
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8791/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(400)
    pg.evaluate("()=>{S.unlockAll=true; window.NOSAVE=false; window.say=()=>Promise.resolve(); window.speak=()=>{};}")
    pg.set_default_timeout(4000)
    FB="()=>{const b=[...document.querySelectorAll('#footer button')].find(x=>x.offsetParent&&!x.disabled); if(b) b.click(); return !!b}"
    STEP="""()=>{
      const e=L&&L.queue&&L.queue[L.i]; if(!e) return {t:null};
      const vis=s=>[...document.querySelectorAll(s)].filter(b=>b.offsetParent&&!b.disabled);
      return {t:e.type,i:L.i,n:L.queue.length,tiles:vis('#bank .tile').length,opts:vis('.body .opt').length,btn:((vis('#footer button')[0]||{}).id)||(vis('#footer button')[0]?'x':null),btnTxt:((vis('#footer button')[0]||{}).textContent||'').trim(),btnOff:false,pick:vis('.body .pic, .body .pickpic, .body [data-k]').length}}"""
    def act(info):
        t=info["t"]
        if t=="speak" and pg.evaluate("()=>L.queue[L.i].mode==='recall'"):
            pg.evaluate("()=>advance()"); pg.wait_for_timeout(150); return   # stands in for a spoken answer (no microphone here)
        if info["tiles"]:
            order=pg.evaluate("""()=>{const e=L.queue[L.i];const isRu=!(e.type==='tilesEn');const tgt=(e.s? (isRu?e.s.ru:e.s.en):(e.ln&&e.ln.t)||e.t||'').split(' ');const used=new Set();return tgt.map(w=>{const k=e.tiles.findIndex((t,i)=>!used.has(i)&&t.replace(/[.,!?]/g,'').toLowerCase()===w.replace(/[.,!?]/g,'').toLowerCase());used.add(k);return k})}""")
            if random.random()<.3:  # wrong first on purpose
                pg.click("#bank .tile >> nth=0"); pg.click("#checkBtn"); pg.wait_for_timeout(100)
                if pg.query_selector("#nextBtn"): pg.click("#nextBtn"); pg.wait_for_timeout(120)
                if pg.evaluate("()=>document.querySelectorAll('#ans .tile').length")>0 and COURSE_XM(): fail(f"{t}: answer not cleared after Try again")
            for k in order:
                loc=pg.query_selector(f"#bank .tile[data-k='{k}']")
                if loc and loc.is_enabled(): loc.click()
            pg.wait_for_timeout(50)
            if pg.query_selector("#checkBtn") and pg.query_selector("#checkBtn").is_enabled(): pg.click("#checkBtn"); pg.wait_for_timeout(120)
            return
        if t=="match":
            ids=pg.evaluate("()=>[...document.querySelectorAll('.opt[data-side=l]')].map(b=>b.dataset.id)")
            for i in ids:
                if random.random()<.25:
                    pg.evaluate("(i)=>{const l=[...document.querySelectorAll('.opt[data-side=l]')].find(b=>!b.disabled&&b.dataset.id!==i);const r=[...document.querySelectorAll('.opt[data-side=r]')].find(b=>!b.disabled&&b.dataset.id!==i);if(l&&r){l.click();r.click()}}",i); pg.wait_for_timeout(250)
                pg.evaluate("(i)=>{for(const sd of ['l','r']){const b=document.querySelector(`.opt[data-side=${sd}][data-id='${i}']`); if(b&&!b.disabled) b.click();}}",i); pg.wait_for_timeout(200)
            pg.wait_for_timeout(100); pg.evaluate(FB); pg.wait_for_timeout(150); return
        if info["opts"]:
            pg.evaluate("()=>{const o=[...document.querySelectorAll('.body .opt')].filter(b=>b.offsetParent&&!b.disabled);(o.find(x=>x.dataset.c==='1'||x.classList.contains('right'))||o[0]).click()}"); pg.wait_for_timeout(100)
        if info["btn"] and not info["btnOff"]:
            pg.evaluate(FB); pg.wait_for_timeout(150); return
        # nothing obvious: try a generic clickable thing
        pg.evaluate("()=>{const c=[...document.querySelectorAll('.body button, .body .opt, .body .card, .body [data-k]')].filter(b=>b.offsetParent&&!b.disabled);if(c.length)c[0].click()}"); pg.wait_for_timeout(150)
    def COURSE_XM(): return True
    for u in range(7):
        for lv in range(5):
            nl=pg.evaluate(f"()=>LEVELS[{lv}].lessons")
            for n in range(nl if lv in (1,) else 1):
                pg.evaluate(f"()=>{{const u=UNIT_IDS[{u}]; setUnit(u); S.resume={{}}; const nn={n}; D(u)[{lv}]=nn; startLesson({lv},u);}}"); pg.wait_for_timeout(500)
                tag=f"u{u} L{lv}.{n}"; stuck=0; last=None; steps=0; quit_at=random.randint(3,15) if random.random()<.6 else -1; quit_done=False
                while steps<400:
                    steps+=1
                    info=pg.evaluate(STEP)
                    if info["t"] is None:
                        break
                    if not pg.evaluate("()=>!!document.querySelector('#app .body, .body')"): break
                    key=(info["t"],info["i"],info["n"],info["btnTxt"])
                    stuck = stuck+1 if key==last else 0; last=key
                    if stuck>(25 if info['t']=='dlgShow' else 6): fail(f"{tag}: stuck on {info['t']} step {info['i']} (btn '{info['btnTxt']}')"); break
                    if steps==quit_at and not quit_done and lv!=0:
                        quit_done=True; pg.evaluate("()=>{saveResume(); home();}"); pg.wait_for_timeout(300)
                        pg.evaluate(f"()=>{{const u=UNIT_IDS[{u}]; startLesson({lv},u);}}"); pg.wait_for_timeout(600)
                        t2=pg.evaluate("()=>L&&L.queue[L.i]&&L.queue[L.i].type")
                        if lv==3 and t2!="dlgRole": fail(f"{tag}: after quit Say it did not start at the picker ({t2})")
                        continue
                    if info["t"]=="dlgRole":
                        rs=pg.evaluate("()=>[...document.querySelectorAll('.rolebtn')].map(b=>b.dataset.r)")
                        nd=pg.evaluate("()=>document.querySelectorAll('.rolebtn.done').length")
                        if nd>=2 or (nd>=1 and random.random()<.5):
                            pg.evaluate(FB); pg.wait_for_timeout(200); continue
                        todo=pg.evaluate("()=>[...document.querySelectorAll('.rolebtn:not(.done)')].map(b=>b.dataset.r)")
                        for r in random.sample(todo, random.randint(1,min(2,len(todo)))): pg.click(f".rolebtn[data-r='{r}']")
                        pg.click("#play"); pg.wait_for_timeout(300); continue
                    try: act(info)
                    except Exception as ex: fail(f"{tag}: {info['t']} step {info['i']}: {str(ex).splitlines()[0][:80]}"); break
                if steps>=400: fail(f"{tag}: did not finish in 400 steps; last {info}; text {pg.evaluate('()=>document.body.innerText.slice(0,160)')!r}")
                done=pg.evaluate("()=>{const t=document.body.innerText; return !L || L.i>=L.queue.length || /Continue|Done|Finish|lesson|Lesson|Great|XP|%/.test(t.slice(0,400)) && !document.querySelector('.body .prompt')}")
                if not done: fail(f"{tag}: ended on an unexpected screen: {pg.evaluate('()=>document.body.innerText.slice(0,120)')!r}")
                print(tag,"steps",steps,"end",done,flush=True)
    if errs: fail("page errors: "+"; ".join(sorted(set(errs))[:3]))
    b.close()
srv.terminate()
print("FULLPLAY","PASS" if not bad else "FAIL %d"%len(bad))
