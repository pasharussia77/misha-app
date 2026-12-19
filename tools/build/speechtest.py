"""16.40.1: speaking cards never wait forever and a late answer never lands on another card."""
import json,subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8801"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]
def fail(m): bad.append(m); print("FAIL",m,flush=True)
OKJSON={"RecognitionStatus":"Success","NBest":[{"Display":"x","PronunciationAssessment":{"PronScore":95,"AccuracyScore":95,"FluencyScore":95,"CompletenessScore":100},"Words":[{"Word":"вкусный","PronunciationAssessment":{"AccuracyScore":95,"ErrorType":"None"},"Phonemes":[]}]}]}
SETUP="""(delayMs)=>{
  window.__f=window.__f||window.fetch; window.__sr=window.__sr||window.startRec;
  window.fetch=(u,o)=>{ if(!String(u).includes('stt.speech')) return window.__f(u,o);
    return new Promise((res,rej)=>{ if(delayMs<0){ o.signal&&o.signal.addEventListener('abort',()=>rej(new DOMException('aborted','AbortError'))); return; }
      const t=setTimeout(()=>res(new Response(JSON.stringify(%s),{status:200})),delayMs); o.signal&&o.signal.addEventListener('abort',()=>{clearTimeout(t);rej(new DOMException('aborted','AbortError'))}); }) };
  window.startRec=async()=>({level:()=>0, stop:async()=>new Blob([new Uint8Array(44+3200)],{type:'audio/wav'})});
  const a=speakEx('вку́сный','yummy (masc.)','recall'), b=speakEx('Суп о́чень вку́сный!','The soup is very yummy!','recall');
  L={level:0,n:0,queue:[a,b],i:0,total:2,firstTry:0,graded:0,requeued:new Set(),start:Date.now(),storyShown:[],combo:0,pendingCombo:0,reviewShown:true,kind:'practice',practice:'gate',gate:{next(){},ck:'x'}};
  showExercise(); }""" % json.dumps(OKJSON)
SNAP="""()=>({cue:document.querySelector('.card div')?.textContent, big:document.querySelector('.card .ru.big')?.textContent||null, score:document.querySelector('#result .score b')?.textContent||null,
  msg:document.querySelector('#result .note')?.textContent||'', judgeAz:!document.querySelector('#judgeAz')?.classList.contains('hidden'), next:!document.querySelector('#nextAz')?.classList.contains('hidden'), again:!document.querySelector('#againAz')?.classList.contains('hidden'),
  skip:!document.querySelector('#skip')?.classList.contains('hidden'), note:document.querySelector('#recNote')?.textContent||'', i:L.i})"""
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780}); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8801/index.html"); pg.wait_for_timeout(800)
    def fresh():
        pg.evaluate("""()=>{P.profiles.splice(0); P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; S.azKey='k'; S.azRegion='eastus'; home();}""")
        pg.wait_for_timeout(200)
    def rec_and_stop():
        pg.evaluate("document.querySelector('#rec').click()"); pg.wait_for_timeout(250); pg.evaluate("document.querySelector('#rec').click()")
    # A: skip while it is being scored; the late answer must not land on the next card
    print("start",flush=True); fresh(); print("fresh",flush=True); pg.evaluate("ASSESS_MS=15000"); pg.evaluate(SETUP,1500); print("setup",flush=True); rec_and_stop(); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('#skip').click()"); pg.wait_for_timeout(2500)
    a=pg.evaluate(SNAP); print("A",a)
    if a["i"]!=1 or a["cue"]!="The soup is very yummy!": fail("A: did not move to the next card")
    if a["score"] or a["big"] or a["judgeAz"]: fail("A: the late answer landed on the next card %s"%a)
    # B: scoring never answers: after the limit there is a clear message, Try again, and a way out
    fresh(); pg.evaluate("ASSESS_MS=1200"); pg.evaluate(SETUP,-1); rec_and_stop(); pg.wait_for_timeout(2200)
    bb=pg.evaluate(SNAP); print("B",bb)
    if "took too long" not in bb["msg"]: fail("B: no timeout message")
    if not (bb["again"] and not bb["next"] and bb["skip"]): fail("B: wrong buttons after timeout %s"%bb)
    pg.evaluate("document.querySelector('#againAz').click()"); pg.wait_for_timeout(150)
    b2=pg.evaluate(SNAP)
    if b2["judgeAz"] or not b2["skip"]: fail("B: Try again did not reset the card")
    pg.evaluate("document.querySelector('#skip').click()"); pg.wait_for_timeout(200)
    if pg.evaluate("L.i")!=1: fail("B: could not leave the card")
    # C: the microphone never starts
    fresh(); pg.evaluate("MIC_START_MS=800; ASSESS_MS=15000"); pg.evaluate(SETUP,100)
    pg.evaluate("window.startRec=window.__sr; navigator.mediaDevices.getUserMedia=()=>new Promise(()=>{}); 0")
    pg.evaluate("document.querySelector('#rec').click()"); pg.wait_for_timeout(1500)
    c=pg.evaluate(SNAP); print("C",c)
    if "slow to start" not in c["note"]: fail("C: no message when the microphone does not start: %s"%c["note"])
    if not c["skip"]: fail("C: no way out")
    # D: normal path
    fresh(); pg.evaluate("ASSESS_MS=15000"); pg.evaluate(SETUP,300); rec_and_stop(); pg.wait_for_timeout(1200)
    d=pg.evaluate(SNAP); print("D",d)
    if d["score"]!="95" or not d["next"]: fail("D: normal scoring broke %s"%d)
    if errs: fail("page errors "+"; ".join(errs[:2]))
    b.close()
srv.terminate()
print("SPEECH TEST","PASS" if not bad else "FAIL %d"%len(bad))
