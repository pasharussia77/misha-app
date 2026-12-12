import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8793"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
FAILS=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg=b.new_page(viewport={"width":390,"height":780})
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8793/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(400)
    pg.evaluate("""()=>{S.unlockAll=true; window.__calls=[]; window.__pl=[]; const op=HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play=function(){ __pl.push((this.src||'').split('/').pop().slice(0,24)); const r=op.apply(this,arguments); return r}; const oc=HTMLMediaElement.prototype.pause; HTMLMediaElement.prototype.pause=function(){ __pl.push('pause'); return oc.apply(this,arguments)}; const os=window.say; window.say=function(t,sl,w){__calls.push([t.slice(0,20),w||'']); return os.apply(this,arguments)}; const u=UNIT_IDS[0]; setUnit(u); startLesson(2,u);}""")
    pg.wait_for_timeout(2500)
    def calls(): return pg.evaluate("()=>{const c=__calls.slice(); __calls.length=0; return c}")
    print("open",calls())
    def rep(label):
        pg.evaluate("()=>{__calls.length=0;__pl.length=0}"); dis=pg.evaluate("()=>document.querySelector('#rep').disabled"); pg.click("#rep"); pg.wait_for_timeout(400); (FAILS.append(label) if dis else None); print(label,"disabled=",dis,calls(),pg.evaluate('()=>{const a=__pl.slice();__pl.length=0;return a}'))
    rep("before tiles")
    pg.click("#bank .tile >> nth=0"); pg.wait_for_timeout(300); calls(); rep("after one tile")
    pg.click("#bank .tile >> nth=1"); pg.wait_for_timeout(100); rep("right after 2nd tile")
    pg.click("#checkBtn"); pg.wait_for_timeout(500); calls(); rep("after wrong check")
    pg.click("#nextBtn"); pg.wait_for_timeout(400); calls(); rep("after Try again")
    pg.click("#bank .tile >> nth=0"); pg.wait_for_timeout(200); rep("Try again then tile")
    b.close()
srv.terminate()
print('REPEAT BUTTON','PASS' if not FAILS else 'FAIL '+str(FAILS))
