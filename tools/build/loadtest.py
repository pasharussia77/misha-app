import json,subprocess,time,sys,shutil
from playwright.sync_api import sync_playwright
LOG="/tmp/srv.log"; open(LOG,"w").close()
srv=subprocess.Popen(["python3","-m","http.server","8773"],cwd="/home/claude/misha-app",stdout=open(LOG,"w"),stderr=subprocess.STDOUT); time.sleep(1)
def hits():
    return sum(1 for l in open(LOG) if "GET /voices/ru/" in l and ".mp3" in l), sum(1 for l in open(LOG) if "GET /img/" in l)
def session(tag, UD, sw):
  with sync_playwright() as p:
    ctx=p.chromium.launch_persistent_context(UD,headless=True,viewport={"width":390,"height":780},service_workers=sw)
    pg=ctx.pages[0] if ctx.pages else ctx.new_page()
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    h0=hits()
    pg.goto("http://localhost:8773/index.html"); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(300); pg.click(".seasontab"); pg.wait_for_timeout(500)
    h1=hits()   # includes the quiet background warm-up that starts after the app opens
    t0=time.time(); pg.evaluate("S.unlockAll=true; setUnit(3); startLesson(0,3)")
    seen=False
    for i in range(300):
        if pg.evaluate("!!document.querySelector('.xmload')"): seen=True
        elif (seen or i>15) and pg.evaluate("!!L && L.queue.length>0"): break
        pg.wait_for_timeout(100)
    dt=time.time()-t0
    pg.wait_for_timeout(4000)
    h2=hits()
    print(f"{tag}: loading screen shown: {seen} | seconds to open: {dt:.1f} | mp3 downloaded from server: {h2[0]-h0[0]} | images: {h2[1]-h0[1]}")
    ctx.close()
for sw in ("allow","block"):
    UD=f"/tmp/ud_{sw}"; shutil.rmtree(UD,ignore_errors=True)
    print("== service worker:",sw)
    session("1st open",UD,sw); session("2nd open (restart)",UD,sw); session("3rd open (restart)",UD,sw)
srv.terminate()
