import subprocess,time,shutil
from playwright.sync_api import sync_playwright
LOG="/tmp/srv3.log"
srv=subprocess.Popen(["python3","-m","http.server","8778"],cwd="/home/claude/misha-app",stdout=open(LOG,"w"),stderr=subprocess.STDOUT); time.sleep(1)
UD="/tmp/ud_phone"; shutil.rmtree(UD,ignore_errors=True)
def hits(): return sum(1 for l in open(LOG) if "GET /voices/ru/" in l and ".mp3" in l)
def run(tag, fill=False, wait=3000):
  with sync_playwright() as p:
    ctx=p.chromium.launch_persistent_context(UD,headless=True,viewport={"width":390,"height":780},service_workers="block")
    pg=ctx.pages[0]; cdp=ctx.new_cdp_session(pg)
    cdp.send("Emulation.setCPUThrottlingRate",{"rate":6})      # a modest phone is several times slower than this computer
    cdp.send("Network.enable"); cdp.send("Network.emulateNetworkConditions",{"offline":False,"latency":100,"downloadThroughput":1500000,"uploadThroughput":1500000})
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8778/index.html"); pg.wait_for_timeout(300)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.evaluate("xmWarmStarted=true")
    if fill:
        pg.evaluate("""async()=>{ const xm=new Set((await xmNeedAll()).ids); const c=await caches.open(VCACHE); for(const L of ['ru','es']){ await vpLoad(L); for(const id of VP[L].ids){ if(L==='ru'&&xm.has(id)) continue; if(!(await c.match(vUrl(L,id)))) await c.put(vUrl(L,id), new Response(new Blob(['x'.repeat(2000)]),{headers:{'content-type':'audio/mpeg'}})); } } const ic=await caches.open(ICACHE); for(let i=0;i<600;i++) await ic.put(new URL('img/fake'+i+'.webp',location.href).href,new Response('x')); }""")
    pg.wait_for_timeout(wait); h0=hits(); t0=time.time(); pg.click(".seasontab"); seen=False
    for i in range(1500):
        if pg.evaluate("!!document.querySelector('.xmload')"): seen=True
        if pg.evaluate("COURSE")=="xm": break
        pg.wait_for_timeout(50)
    dt=time.time()-t0; pg.wait_for_timeout(1500)
    print(f"{tag}: sleigh screen: {seen} | seconds from tap to the special opening: {dt:.1f} | clips downloaded: {hits()-h0}")
    ctx.close()
run("1st time on this phone (storage already holds both full courses)", fill=True, wait=300)
run("2nd time (app restarted)", wait=300)
run("3rd time (app restarted)", wait=300)
srv.terminate()
