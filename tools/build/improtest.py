"""Fun impro circle: record lines (fake microphone), skip one, watch the show, saved on the phone, Done completes the circle. Also: the regular course is unchanged (5 circles)."""
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8798"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]
def fail(m): bad.append(m); print("FAIL",m,flush=True)
BOOT="""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream","--autoplay-policy=no-user-gesture-required"])
    ctx=b.new_context(viewport={"width":390,"height":780},permissions=["microphone"]); pg=ctx.new_page(); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8798/index.html"); pg.wait_for_timeout(500)
    pg.evaluate(BOOT); pg.wait_for_timeout(300)
    n=pg.evaluate("()=>document.querySelectorAll(\"button[data-unit='1'][data-level]\").length")
    if n!=5: fail(f"regular course map shows {n} circles, expected 5")
    if pg.evaluate("()=>LEVELS.length")!=6: fail("LEVELS length")
    pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(500)
    nodes=pg.evaluate("()=>document.querySelectorAll(`button[data-unit='${UNIT_IDS[0]}'][data-level]`).length")
    if nodes!=6: fail(f"Christmas map shows {nodes} circles, expected 6")
    pg.evaluate("()=>{window.NOSAVE=false}")
    # unit 2 should not need impro to open
    pg.evaluate("()=>{const u=UNIT_IDS[0]; D(u).splice(0,6,1,3,1,1,1,0)}")
    if not pg.evaluate("()=>prereq(UNIT_IDS[1])"): fail("next unit blocked by the optional Fun impro")
    pg.evaluate("()=>{const u=UNIT_IDS[0]; setUnit(u); startLesson(5,u);}"); pg.wait_for_timeout(1200)
    if pg.evaluate("()=>L.queue[L.i].type")!="improPick": fail("level 5 does not open the picker")
    roles=pg.evaluate("()=>[...document.querySelectorAll('.rolebtn')].map(b=>b.dataset.r)")
    pg.click(f".rolebtn[data-r='{roles[0]}']"); pg.click(f".rolebtn[data-r='{roles[1]}']")
    if pg.evaluate("()=>document.querySelectorAll('.rolebtn.picked').length")!=2: fail("two parts not shown as selected")
    pg.click("#play"); pg.wait_for_timeout(500)
    rec=0; skipped=0; guard=0
    while guard<40:
        guard+=1
        t=pg.evaluate("()=>L&&L.queue[L.i]&&L.queue[L.i].type")
        if t=="improSay":
            if rec==1 and not skipped:
                pg.click("#skipBtn"); skipped=1; pg.wait_for_timeout(300); continue
            pg.click("#recBtn"); pg.wait_for_timeout(900); pg.click("#recBtn"); pg.wait_for_timeout(500)
            if "Got it" not in pg.inner_text("#recLbl"): fail("recording not accepted: "+pg.inner_text("#recLbl"))
            pg.click("#recBtn"); rec+=1; pg.wait_for_timeout(300)
        elif t=="dlgHear": pg.click("#go"); pg.wait_for_timeout(250)
        else: break
    if pg.evaluate("()=>L.queue[L.i].type")!="improShow": fail("did not reach the show")
    pg.wait_for_timeout(3500)
    rows=pg.evaluate("()=>document.querySelectorAll('#show .dline').length")
    if rows<2: fail(f"show is not playing ({rows} rows)")
    clips=pg.evaluate("()=>Object.keys(L.impro.clips).length")
    if clips!=rec: fail(f"{clips} clips kept, {rec} recorded")
    pg.wait_for_timeout(500)
    saved=pg.evaluate("""async()=>{const r=await improList(); return r.length?Object.keys(r[0].clips).length:-1}""")
    if saved!=rec: fail(f"saved on phone: {saved} instead of {rec}")
    pg.screenshot(path="/tmp/impro_show.png")
    # video export
    if pg.evaluate("()=>!!wakeSrc"): fail("keep-alive running on the show screen")
    pk=pg.evaluate("""async()=>{const r=(await improList())[0]; let best=0; for(const k in r.clips){const d=new Int16Array((await r.clips[k].arrayBuffer()).slice(44)); let m=0; for(const v of d) m=Math.max(m,Math.abs(v)); best=Math.max(best,m)} return best}""")
    if pk<20000: fail(f"recorded clip is quiet (peak {pk})")
    pg.click("#vid"); pg.wait_for_function("window.__lastVideo", timeout=90000)
    vid=pg.evaluate("async()=>{const v=window.__lastVideo; const buf=new Uint8Array(await v.blob.arrayBuffer()); return {name:v.name,size:v.blob.size,type:v.blob.type,head:Array.from(buf.slice(0,4))}}")
    print("video",vid)
    if vid["size"]<8000: fail(f"video too small {vid['size']}")
    open("/tmp/impro_video."+vid["name"].split(".")[-1],"wb").write(bytes(pg.evaluate("async()=>Array.from(new Uint8Array(await window.__lastVideo.blob.arrayBuffer()))")))
    # record again goes back to the picker
    pg.click("#redo"); pg.wait_for_timeout(500)
    if pg.evaluate("()=>L.queue[L.i].type")!="improPick": fail("Record again did not return to the picker")
    # only the newest 10 shows are kept
    n=pg.evaluate("""async()=>{for(let i=0;i<12;i++) await improAdd({unit:'1',title:'t'+i,roles:['tikhon'],lines:[{who:'tikhon',t:'а',e:'a'}],clips:{},t:Date.now()+i+1000}); return (await improList()).length}""")
    if n!=10: fail(f"{n} shows kept, expected 10")
    # leave and come back: the shows are listed, watching works
    pg.evaluate("()=>{home()}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const u=UNIT_IDS[0]; setUnit(u); startLesson(5,u);}"); pg.wait_for_timeout(1500)
    if not pg.query_selector("[data-w]"): fail("saved shows not listed after returning")
    else:
        cnt=pg.evaluate("()=>document.querySelectorAll('[data-w]').length")
        if cnt!=10: fail(f"{cnt} shows listed")
        pg.click("[data-w] >> nth=0"); pg.wait_for_timeout(1200)
        if pg.evaluate("()=>L.queue[L.i].type")!="improShow": fail("saved show did not open")
        pg.click("#done"); pg.wait_for_timeout(1500)
        d=pg.evaluate("()=>D(UNIT_IDS[0])[5]")
        if d!=1: fail(f"Fun impro not marked done ({d})")
    # audio keep-alive follows the lesson
    pg.evaluate("()=>{const u=UNIT_IDS[0]; setUnit(u); startLesson(1,u);}"); pg.wait_for_timeout(800)
    if not pg.evaluate("()=>!!wakeSrc"): fail("audio keep-alive not running in a lesson")
    pg.evaluate("()=>home()"); pg.wait_for_timeout(200)
    if pg.evaluate("()=>!!wakeSrc"): fail("audio keep-alive still running at home")
    if errs: fail("page errors "+"; ".join(errs[:3]))
    b.close()
srv.terminate()
print("IMPRO TEST","PASS" if not bad else "FAIL %d"%len(bad))
