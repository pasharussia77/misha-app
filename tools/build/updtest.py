"""Update flow (one press, dance screen stays up, later updates install by themselves) and the warm-up log. Release check, added 16.39.0."""
import subprocess, time, json
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(["python3", "-m", "http.server", "8798"], cwd="/home/claude/misha-app", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
bad = []
def fail(m): bad.append(m); print("FAIL", m, flush=True)
STUB = """
window.__reloads = 0; window.__calls = []; window.__saved = ['OLD','OLD','NEW'];   /* the saved copy is still old for two checks (the 'second update' case), then new */
window.__server = '99.0.0 (test)';
const _f = window.fetch.bind(window);
window.fetch = (u, o) => {
  u = String(u);
  if (/index\\.html\\?fresh=/.test(u)){ window.__calls.push('fresh'); return Promise.resolve(new Response('const APP_VERSION = "' + window.__server + '";')); }
  if (/index\\.html$/.test(u) && !/\\?/.test(u)){ window.__calls.push('saved'); const k = window.__saved.length > 1 ? window.__saved.shift() : window.__saved[0]; return Promise.resolve(new Response('const APP_VERSION = "' + (k === 'NEW' ? window.__server : '1.0.0 (old)') + '";')); }
  return _f(u, o);
};
"""
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={"width": 390, "height": 780}); pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase", "gstatic", "googleapis"]) else r.continue_())
    pg.goto("http://localhost:8798/index.html"); pg.wait_for_timeout(600)
    pg.evaluate("()=>{P.profiles.push({id:'pt',name:'T',avatar:'x',course:'ru'}); P.current='pt'; NOSAVE=true; S=ensureFieldsEarly(withAz(clone(DEFAULT))); home(); sessionStorage.clear();}")
    pg.evaluate(STUB)
    pg.evaluate("()=>{window.updSleep = ms => new Promise(r => setTimeout(r, 40)); window.updReload = () => { window.__reloads++; };}")
    # 1. first update: bar appears once, never mid-lesson
    pg.evaluate("()=>{L={}; updReady=true; updSet({target:'99.0.0 (test)'}); updateBar();}")
    if pg.query_selector(".updbar"): fail("update bar shown in the middle of a lesson")
    pg.evaluate("()=>{L=null; updateBar(); updateBar();}")
    if len(pg.query_selector_all(".updbar")) != 1: fail("update bar should appear exactly once")
    # 2. one press: dance overlay, stays up, reload only once the saved copy is the new one
    pg.wait_for_function("()=>!!updVidURL", timeout=5000)   # the bar already got the dance ready from the phone's store
    t_click = time.time(); pg.click(".updbar button"); pg.wait_for_selector(".updov", timeout=3000)
    if pg.query_selector(".updbar"): fail("bar still there after the press")
    pg.wait_for_function("()=>{const v=document.querySelector('.updov video'); return v && v.currentTime > 0.05}", timeout=3000)
    vid = pg.evaluate("async()=>{const v=document.querySelector('.updov video'); return [v.getAttribute('src').slice(0,5), v.loop, v.muted, !!(await caches.match(new URL(UPD_VID, location.href).href))]}")
    print("overlay video", vid, "playing %.2f s after the press" % (time.time() - t_click))
    if vid != ["blob:", True, True, True]: fail("dance video not played from the phone's store " + json.dumps(vid))
    pg.wait_for_function("window.__reloads >= 1", timeout=8000)
    saved_calls = pg.evaluate("()=>window.__calls.filter(c=>c==='saved').length")
    print("saved-copy checks before reload:", saved_calls, "reloads:", pg.evaluate("()=>window.__reloads"))
    if saved_calls < 3: fail("reloaded before the saved copy was the new version")
    if pg.evaluate("()=>window.__reloads") != 1: fail("more than one reload")
    if not pg.query_selector(".updov"): fail("overlay must stay up until the reload")
    # 3. after the first press, a second update in the same session installs by itself (no second bar, no second press)
    pg.evaluate("()=>{document.querySelector('.updov').remove(); updBusy=false; window.__server='100.0.0 (test)'; window.__saved=['NEW']; window.__reloads=0; updReady=true; updSet({target:'100.0.0 (test)'}); updateBar();}")
    pg.wait_for_function("window.__reloads >= 1", timeout=8000)
    if pg.query_selector(".updbar"): fail("a second confirmation was asked for")
    if not pg.query_selector(".updov"): fail("second update did not show the dance")
    # 4. never in a lesson, even after confirmation
    pg.evaluate("()=>{document.querySelector('.updov').remove(); updBusy=false; window.__reloads=0; L={}; updateBar();}")
    pg.wait_for_timeout(300)
    if pg.query_selector(".updov") or pg.evaluate("()=>window.__reloads"): fail("update started in the middle of a lesson")
    # 5. reload in the middle of an update: the dance comes straight back and the loop continues
    pg.evaluate("()=>{L=null; sessionStorage.setItem(UPD_KEY, JSON.stringify({ok:1,target:'99.0.0 (test)',reloads:1})); window.__server='99.0.0 (test)'; window.__saved=['NEW']; window.__reloads=0; window.dispatchEvent(new Event('load'));}")
    pg.wait_for_selector(".updov", timeout=3000); pg.wait_for_function("window.__reloads >= 1", timeout=8000)
    # 6. already on the new version after the reload: state cleared, nothing shown
    pg.evaluate("()=>{document.querySelector('.updov').remove(); updBusy=false; sessionStorage.setItem(UPD_KEY, JSON.stringify({ok:1,target:APP_VERSION,reloads:2})); window.dispatchEvent(new Event('load'));}")
    pg.wait_for_timeout(300)
    st = pg.evaluate("()=>updState()")
    if st.get("target"): fail("target not cleared once the new version runs " + json.dumps(st))
    # 7. warm-up log
    pg.evaluate("""()=>{
      NOSAVE=true; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT)));
      const ws=ALLWORDS.slice(0,12); D(1).splice(0,5,1,1,1,1,1); ws.forEach((w,i)=>{S.mem['w:'+w.id]={r:2,w:i%3,t:Date.now()-86400000*(1+i)};});
      L=null; reviewGate(()=>{}, 'k1');}""")
    pg.wait_for_selector("#go", timeout=5000); pg.click("#go"); pg.wait_for_timeout(1200)
    r = pg.evaluate("""()=>{
      const e=S.gateLog&&S.gateLog[S.gateLog.length-1]; if(!e) return {err:'no log'};
      const before=JSON.stringify(e.res); feedback(true);
      return {n:S.gateLog.length, items:e.items.length, first:e.items[0], before, after:e.res, same: !!L && L.gateLogE===e};}""")
    print("warm-up log", json.dumps(r, ensure_ascii=False)[:300])
    if r.get("err") or r["items"] < 3 or r["before"] != "{}" or not r["after"] or not r["same"]: fail("warm-up log " + json.dumps(r, ensure_ascii=False)[:200])
    if errs: fail("page errors " + "; ".join(errs[:2]))
    b.close()
srv.terminate()
print("UPDATE TEST", "PASS" if not bad else "FAIL %d" % len(bad))
