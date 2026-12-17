"""Report for Claude: contains every part, restores the app state afterwards, has the weakest-words lists, never contains keys or the family code."""
import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8803"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]
def fail(m): bad.append(m); print("FAIL",m,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(accept_downloads=True,viewport={"width":390,"height":780}); pg=ctx.new_page(); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8803/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.current='pt'; P.az={key:'SECRETKEY123',region:'eastus'}; P.sync={code:'FAMCODE999'}; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(500)
    # give the learner some Christmas progress and answers
    pg.evaluate("""()=>{const u=UNIT_IDS[0]; D(u).splice(0,6,1,3,0,0,0,0); S.mem=S.mem||{}; learnedWords().slice(0,12).forEach((w,i)=>{S.mem['w:'+w.id]={r:i%4,w:(i*3)%5,t:Date.now()-i*864e5*2}}); S.mistakes=['w:'+learnedWords()[2].id]; }""")
    before=pg.evaluate("()=>[COURSE,CONTENT,CU,P.current,Object.keys(S).length]")
    rep=pg.evaluate("async()=>await reportData()")
    after=pg.evaluate("()=>[COURSE,CONTENT,CU,P.current,Object.keys(S).length]")
    if before!=after: fail(f"state changed by the report: {before} -> {after}")
    for k in ["version","device","settings","weakLists","backup","recentErrors","caches"]:
        if k not in rep: fail(f"report lacks {k}")
    xm=rep["weakLists"]["Tikhon"].get("xm",{})
    if "error" in xm: fail("xm weak list error "+xm["error"])
    if not xm.get("weakestWords"): fail("no Christmas weakest words")
    else:
        print("top3",[(w["ru"],w["score"]) for w in xm["weakestWords"][:3]], "count",len(xm["weakestWords"]))
        sc=[w["score"] if w["score"] is not None else 50 for w in xm["weakestWords"]]
    txt=json.dumps(rep)
    for secret in ["SECRETKEY123","FAMCODE999"]:
        if secret in txt: fail(f"report leaks {secret}")
    if "ru" not in rep["weakLists"]["Tikhon"] or "es" not in rep["weakLists"]["Tikhon"]: fail("missing ru/es lists")
    # the button exists and works (download fallback in headless)
    pg.evaluate("()=>{try{grownSettings()}catch(e){}}"); pg.wait_for_timeout(500)
    if not pg.query_selector("#rpBtn"):
        pg.evaluate("()=>{dashOpen['g:backup']=true; try{grownSettings()}catch(e){}}"); pg.wait_for_timeout(500)
    if pg.query_selector("#rpBtn"):
        with pg.expect_download(timeout=30000) as d: pg.evaluate("()=>document.querySelector('#rpBtn').click()")
        path=d.value.path(); j=json.load(open(path)); print("downloaded",d.value.suggested_filename, len(json.dumps(j))//1024,"KB")
        if j.get("kind")!="claude-report": fail("downloaded file is not a report")
    else: print("note: button not reachable in this harness (grown-up gate)")
    if errs: fail("page errors "+"; ".join(errs[:2]))
    b.close()
srv.terminate(); print("REPORT TEST","PASS" if not bad else "FAIL %d"%len(bad))
