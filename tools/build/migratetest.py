"""A Fun impro saved by 16.35 (store "last") must show up in the list of shows."""
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8802"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
ok=True
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780})
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8802/index.html"); pg.wait_for_timeout(500)
    # make a version-1 database exactly like 16.35 did
    pg.evaluate("""()=>new Promise(res=>{const r=indexedDB.open('mishaling-impro',1); r.onupgradeneeded=()=>r.result.createObjectStore('last'); r.onsuccess=()=>{const db=r.result; const t=db.transaction('last','readwrite'); const bl=new Blob([new Uint8Array(5000)],{type:'audio/wav'}); t.objectStore('last').put({key:'1',roles:['tikhon'],clips:{0:bl},t:1765580000000},'pt'); t.oncomplete=()=>{db.close();res()}}})""")
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(500)
    r=pg.evaluate("async()=>{const a=await improList(); const b=await improList(); return [a.length,b.length,a[0]&&a[0].title,a[0]&&a[0].lines.length,a[0]&&Object.keys(a[0].clips).length]}")
    print(r)
    if r[0]!=1 or r[1]!=1 or not r[3] or r[4]!=1: ok=False
    b.close()
srv.terminate(); print("MIGRATE TEST","PASS" if ok else "FAIL")
