"""Practice records (S.mem): (1) the fill-in-the-blank exercise never writes "w:undefined";
(2) a Christmas line with 2-3 sentences is recorded for EACH sentence ("s:"+ru), in tile steps and in speak steps (Hear & repeat, Say it);
(3) old "w:undefined" leftovers are cleaned up. Release check, added 16.38.0."""
import subprocess, time, json
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(["python3", "-m", "http.server", "8796"], cwd="/home/claude/misha-app", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
bad = []
def fail(m): bad.append(m); print("FAIL", m, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 780}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase", "gstatic", "googleapis"]) else r.continue_())
    pg.goto("http://localhost:8796/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200)
    # 1. blank exercise (main course)
    r = pg.evaluate("""()=>{const ex={type:'blank', s:{ru:'Мой кот чёрный.', en:'My cat is black.'}, word:'чёрный', options:[]}; return [mKeys(ex), mKey(ex)]}""")
    print("blank", r)
    if r[0] != ["s:Мой кот чёрный."] or r[1] == "w:undefined": fail("blank exercise keys " + json.dumps(r, ensure_ascii=False))
    r = pg.evaluate("""()=>{const w=ALLWORDS[0]; return [mKeys({word:w}), speakKeys({text:w.ru})]}""")
    if r[0] != ["w:" + pg.evaluate("()=>ALLWORDS[0].id")] or r[1] != r[0]: fail("word keys changed " + json.dumps(r, ensure_ascii=False))
    # 3. cleanup of old leftovers
    r = pg.evaluate("""()=>{S.mem['w:undefined']={r:48,w:5,t:Date.now()}; S.mistakes=['w:undefined','w:x']; ensureFields(S); return [!!S.mem['w:undefined'], S.mistakes]}""")
    if r[0] or r[1] != ["w:x"]: fail("w:undefined not cleaned " + json.dumps(r))
    # Christmas
    pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'", timeout=90000); pg.wait_for_timeout(400)
    info = pg.evaluate("""()=>{let best=null; for (const u of UNIT_IDS){ for (const l of UNITS[u].lines){ const n=l.p.filter(x=>plainRu(x.ru).split(' ').length>=2).length; if (n>=2){ best={u, t:l.t, keys:l.p.filter(x=>plainRu(x.ru).split(' ').length>=2).map(x=>'s:'+x.ru)}; break; } } if (best) break; } return best}""")
    print("multi-sentence line", info)
    if not info: fail("no multi-sentence Christmas line found")
    else:
        # 2a. function level: tile steps and speak steps
        r = pg.evaluate("""(t)=>[mKeys({s:{ru:t}}), mKeys({t}), mKeys({ln:{t}}), speakKeys({text:t})]""", info["t"])
        for i, nm in enumerate(["s.ru", "t", "ln.t", "speak"]):
            if r[i] != info["keys"]: fail(f"{nm} keys {r[i]} != {info['keys']}")
        # single-sentence line stays one key
        one = pg.evaluate("""()=>{for (const u of UNIT_IDS){ for (const l of UNITS[u].lines){ const n=l.p.filter(x=>plainRu(x.ru).split(' ').length>=2); if (n.length===1 && l.p.length===1) return {t:l.t, k:'s:'+n[0].ru}; } } return null}""")
        if one:
            r = pg.evaluate("(t)=>mKeys({t})", one["t"])
            if r != [one["k"]]: fail("single-sentence line keys " + json.dumps(r, ensure_ascii=False))
        # 2b. through the real buttons: Hear & repeat (level 2): build the first line wrong, then right
        pg.evaluate("""(u)=>{S.mem={}; S.mistakes=[]; D(u).splice(0,5,1,3,0,0,0); S.revDay=todayKey(); S.revCirc=[0,1,2,3,4,5]; S.lvStarted=[0,1,2,3,4,5]; setUnit(u); startLesson(2,u);}""", info["u"])
        pg.wait_for_timeout(2500)
        for _ in range(60):
            if pg.query_selector('.splash'): pg.click('#go'); pg.wait_for_timeout(900); continue
            t = pg.evaluate("()=>L&&L.queue[L.i]&&L.queue[L.i].type")
            if t == "dlgHearBuild": break
            if pg.query_selector('#go'): pg.click('#go'); pg.wait_for_timeout(700)
            else: pg.evaluate("()=>advance()"); pg.wait_for_timeout(500)
        t = pg.evaluate("()=>L&&L.queue[L.i]&&L.queue[L.i].type")
        print("reached", t)
        if t != "dlgHearBuild": fail("did not reach a Hear & build step")
        else:
            line = pg.evaluate("()=>L.queue[L.i].t")
            keys = pg.evaluate("(t)=>xmLineKeys(t)", line)
            n = pg.evaluate("()=>document.querySelectorAll('#bank .tile').length")
            for k in reversed(range(n)): pg.click(f"#bank .tile[data-k='{k}']")      # reversed: wrong unless a one-word line
            pg.click("#checkBtn"); pg.wait_for_timeout(300)
            m = pg.evaluate("()=>S.mem")
            wrong = all(k in m and m[k]["w"] >= 1 for k in keys)
            if keys and not wrong and pg.evaluate("()=>$('#ans').classList.contains('no')"): fail("wrong tile order not recorded for every sentence " + json.dumps(m, ensure_ascii=False)[:300])
            if any(k.startswith("w:undefined") for k in m): fail("w:undefined recorded")
            # 2c. speak steps grade through speakKeys() (the microphone itself is not simulated)
            ok = pg.evaluate("""(t)=>{ const ex={type:'speak', text:t}; speakKeys(ex).forEach(k=>memUpdate(k,true)); return speakKeys(ex).map(k=>S.mem[k].r)}""", line)
            if not ok or any(x < 1 for x in ok): fail("speak keys not recorded " + str(ok))
    if errs: fail("page errors " + "; ".join(errs[:2]))
    b.close()
srv.terminate()
print("MEM TEST", "PASS" if not bad else "FAIL %d" % len(bad))
