import subprocess,time,shutil,sys
from playwright.sync_api import sync_playwright
LOG="/tmp/srv2.log"
srv=subprocess.Popen(["python3","-m","http.server","8776"],cwd="/home/claude/misha-app",stdout=open(LOG,"w"),stderr=subprocess.STDOUT); time.sleep(1)
def hits(): return sum(1 for l in open(LOG) if "GET /voices/ru/" in l and ".mp3" in l)
def run(tag,UD,down,lat):
  with sync_playwright() as p:
    ctx=p.chromium.launch_persistent_context(UD,headless=True,viewport={"width":390,"height":780},service_workers="block")
    pg=ctx.pages[0]
    cdp=ctx.new_cdp_session(pg); cdp.send("Network.enable"); cdp.send("Network.emulateNetworkConditions",{"offline":False,"latency":lat,"downloadThroughput":down,"uploadThroughput":down})
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8776/index.html"); pg.wait_for_timeout(300)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(100); h0=hits()
    t0=time.time(); pg.click(".seasontab")
    seen=False
    for i in range(1200):
        if pg.evaluate("!!document.querySelector('.xmload')"): seen=True
        elif pg.evaluate("COURSE")=="xm": break
        pg.wait_for_timeout(100)
    dt=time.time()-t0
    # now open a level in each of two units: should be instant
    t1=time.time(); pg.evaluate("S.unlockAll=true; setUnit(2); startLesson(0,2)"); pg.wait_for_timeout(400)
    lvl=pg.evaluate("!!document.querySelector('.xmload')")
    print(f"{tag}: loading screen on tab tap: {seen} | seconds until the special opened: {dt:.1f} | clips downloaded: {hits()-h0} | loading screen when opening a level: {lvl}")
    ctx.close()
for name,down,lat in (("wifi ~20 Mbps",2500000,60),("mobile ~5 Mbps",625000,120)):
    UD=f"/tmp/ud_{name[:4]}"; shutil.rmtree(UD,ignore_errors=True)
    print("==",name); run("1st time",UD,down,lat); run("2nd time (app restarted)",UD,down,lat)
srv.terminate()
