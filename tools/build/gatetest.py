"""Christmas warm-up review: appears before every new lesson (16.40.0), covers words AND sentences, plays with real say()."""
import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8795"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]
def fail(m): bad.append(m); print("FAIL",m,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780}); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8795/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(400)
    pg.evaluate("()=>{window.__c=[]; const os=window.say; window.say=function(t,sl,w){__c.push([t.slice(0,18),w||'']); return os.apply(this,arguments)};}")
    # 1. nothing learned yet: no warm-up
    r=pg.evaluate("()=>{S.revDay=null;S.revCirc=[];S.lvStarted=[];const u=UNIT_IDS[0];setUnit(u);return gateNeeded(u,0)}")
    if r: fail("warm-up before anything is learned")
    # 2. new day, words learned: warm-up shows, with words and sentences
    pg.evaluate("()=>{const u=UNIT_IDS[0]; D(u).splice(0,5,1,3,0,0,0); UNITS[u].sentences.forEach(x=>{S.mem['s:'+x.ru]={r:2,w:0,t:Date.now()}}); S.revDay=null; S.revCirc=[]; S.lvStarted=[]; setUnit(u); startLesson(2,u);}"); pg.wait_for_timeout(2500)
    info=pg.evaluate("()=>[L&&L.practice, L&&L.queue.map(e=>e.type+(e.mode?':'+e.mode:'')).join(',')]"); print(info)
    if info[0]!="gate": fail("no warm-up on a new day")
    types=info[1]
    if "tilesRu" not in types and "tilesEn" not in types: fail("warm-up has no sentences")
    if "meaning" not in types and "listen" not in types: fail("warm-up has no words")
    if "speak:recall" not in types: fail("warm-up has no say-it part")
    # 3. play it through
    pg.click('.splash'); pg.click('#go'); pg.wait_for_timeout(1200)
    for _ in range(200):
        t=pg.evaluate("()=>L&&L.practice==='gate'&&L.queue[L.i]&&L.queue[L.i].type")
        if not t: break
        if pg.query_selector('.splash'): pg.click('#go'); pg.wait_for_timeout(900); continue
        if t in("tilesRu","tilesEn"):
            order=pg.evaluate("""()=>{const e=L.queue[L.i];const tgt=(e.type==='tilesEn'?e.s.en:e.s.ru).split(' ');const u=new Set();return tgt.map(w=>{const k=e.tiles.findIndex((t,i)=>!u.has(i)&&t.replace(/[.,!?]/g,'').toLowerCase()===w.replace(/[.,!?]/g,'').toLowerCase());u.add(k);return k})}""")
            for k in order: pg.click(f"#bank .tile[data-k='{k}']")
            pg.click("#checkBtn"); pg.wait_for_timeout(150); pg.click("#nextBtn")
        elif t=="speak": pg.evaluate("()=>advance()")
        else:
            pg.evaluate("()=>{const o=[...document.querySelectorAll('.body .opt')].filter(b=>!b.disabled);const w=L.queue[L.i].word||{}; const strip=x=>(x||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase(); (o.find(b=>strip(b.textContent).includes(strip(w.en))||strip(b.textContent).includes(strip(w.ru)))||o[0]||{click(){}}).click()}"); pg.wait_for_timeout(120)
            pg.evaluate("()=>{const b=document.querySelector('#nextBtn')||document.querySelector('#footer button'); if(b) b.click()}")
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(1500)
    print(pg.evaluate("()=>document.querySelector('.body')&&document.querySelector('.body').outerHTML.slice(0,700)"), pg.evaluate("()=>(document.querySelector('#footer')||{innerHTML:'NOFOOTER'}).innerHTML.slice(0,200)"))
    print("left",pg.evaluate("()=>L&&L.queue[L.i]&&[L.i,L.queue.length,L.queue[L.i].type]"))
    after=pg.evaluate("()=>[L&&L.practice, L&&L.level, L&&L.unit, S.revDay===todayKey()]"); print("after",after)
    if after[0]=="gate": fail("warm-up did not finish")
    if not after[3]: fail("warm-up not marked done for today")
    voices=pg.evaluate("()=>__c.filter(c=>c[1]).map(c=>c[1])"); print("character voices",sorted(set(voices)))
    # 4. same day, same circle again: no second warm-up
    r=pg.evaluate("()=>{const u=UNIT_IDS[0]; return gateNeeded(u,2)}")
    if r: fail("second warm-up in the same day/circle")
    # 5. quit mid-warm-up and return: it starts again (no stale resume)
    pg.evaluate("()=>{S.revDay=null;S.revCirc=[];S.lvStarted=[]; const u=UNIT_IDS[0]; startLesson(2,u);}"); pg.wait_for_timeout(2000)
    pg.evaluate("()=>{home()}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const u=UNIT_IDS[0]; startLesson(2,u);}"); pg.wait_for_timeout(2000)
    if pg.evaluate("()=>L&&L.practice")!="gate": fail("warm-up missing after quitting it and coming back")
    if errs: fail("page errors "+"; ".join(errs[:2]))
    b.close()
srv.terminate()
print("GATE TEST","PASS" if not bad else "FAIL %d"%len(bad))
