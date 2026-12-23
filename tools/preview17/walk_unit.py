import threading,functools,http.server,socketserver,sys,random
from playwright.sync_api import sync_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=socketserver.ThreadingTCPServer(("127.0.0.1",0),functools.partial(Q,directory="/tmp/site")); port=srv.server_address[1]; threading.Thread(target=srv.serve_forever,daemon=True).start()
O="/home/claude/u3b/n_"; files=[]; bad=[]; er=[]
CO="es" if "es" in sys.argv else "ru"; UN=int(sys.argv[1]) if len(sys.argv)>1 else 3
with sync_playwright() as p:
    b=p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required","--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"]); c=b.new_context(viewport={"width":412,"height":780},service_workers="block",permissions=["microphone"])
    stt={"t":"я хочу хлеб"}
    def rt(r):
        u=r.request.url
        if "stt.speech" in u: return r.fulfill(json={"RecognitionStatus":"Success","DisplayText":stt["t"],"NBest":[{"Lexical":stt["t"]}]},headers={"Access-Control-Allow-Origin":"*"})
        if any(x in u for x in["firebase","gstatic","googleapis"]): return r.abort()
        r.continue_()
    c.route("**/*",rt); g=c.new_page(); g.on("pageerror",lambda e:er.append(str(e)[:300])); g.on("dialog",lambda d:d.accept())
    g.on("response",lambda r:bad.append(r.url.split("/")[-1]) if r.status>=400 and ".mp3" in r.url else None)
    g.goto(f"http://127.0.0.1:{port}/misha-app/preview/"); g.wait_for_timeout(1800); g.evaluate("fetch=(f=>(u,o)=>f(u,o))(fetch)")
    g.evaluate("([co,un])=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:co});P.current='pt';saveP();COURSE=co;useCourse(co);S=withAz(clone(DEFAULT));S.unlockAll=true;S.azKey='k';S.azRegion='eastus';NOSAVE=true;setUnit(un);home();document.head.insertAdjacentHTML('beforeend','<style>.confetti{display:none!important}</style>')}",[CO,UN])
    def shot(t):
        f=O+f"{CO}{UN}_{len(files):02d}.png"; g.wait_for_timeout(700); g.screenshot(path=f); files.append(f)
        over=g.evaluate("document.documentElement.scrollWidth>innerWidth"); print(len(files)-1,t,"|",g.evaluate("document.querySelector('#app').innerText").replace("\n"," / ")[:230],"OVERFLOW" if over else "",flush=True)
    def run(lv,n,only=None):
        g.evaluate("([lv,n,un,only])=>{setUnit(un);let q=buildLesson(lv,n);if(only)q=q.filter(x=>x.type==='path17');runQueue(q,{kind:'practice',practice:'review'});}",[lv,n,UN,only])
    kind=lambda:g.evaluate("L&&L.queue[L.i]&&L.queue[L.i].kind")
    g.evaluate("un=>startLesson(0,un)",UN); shot("scene"); g.click("#footer button"); shot("guess"); g.click("#nxw"); shot("words")
    g.click("[data-guess='1']"); shot("saved")
    run(2,0); 
    for i in range(g.evaluate("L.queue.length")):
        if i==0: shot("gap")
        right=g.evaluate("(()=>{const x=L.queue[L.i].g.o[i=0];return [...document.querySelectorAll('.opts .opt')].findIndex(b=>b.innerText.trim()===x)})()"); g.click(f".opts .opt[data-k='{right}']"); g.click("#checkBtn"); 
        if i==0: shot("gap ok")
        g.click("#nextBtn"); g.wait_for_timeout(150)
        if g.query_selector(".splash"): g.click("#go")
    run(3,0,True); shot("surprise")
    k=g.query_selector_all("#bank .tile"); k[0].click(); k[1].click(); shot("2 placed"); g.query_selector_all("#ans .tile")[0].click(); n=len(g.query_selector_all("#ans .tile")); print("tap-to-return leaves",n)
    for t in g.query_selector_all("#ans .tile"): g.query_selector_all("#ans .tile")[0].click()
    for i in g.evaluate("(()=>{const ex=L.queue[L.i],u=[];return ex.line[0].split(/\\s+/).map(bare17).filter(Boolean).map(w=>{const i=ex.bank.findIndex((x,k)=>clean17(x)===clean17(w)&&!u.includes(k));u.push(i);return i})})()"): g.click(f"#bank .tile[data-k='{i}']")
    shot("filled"); g.click("#checkBtn"); shot("surprise ok")
    run(4,0); shot("ears"); g.click(".opts .opt >> nth=0"); g.click("#checkBtn"); shot("ears answered")
    run(6,0); 
    if g.evaluate("L.queue.some(x=>x.kind==='payoff')"):
        while kind()!="payoff": g.evaluate("next()")
        shot("payoff"); g.click("#footer button")
        if kind()=="remember": shot("past"); g.click("#footer button"); shot("change"); g.evaluate("[...document.querySelectorAll('.opts .opt')].find(b=>/school/.test(b.innerText)).click()") if UN==3 and CO=='ru' else g.click('.opts .opt >> nth=0'); g.click('#checkBtn'); shot('change answered')
    run(7,0); shot("mission"); g.click("#rec17"); g.wait_for_timeout(900); shot("recording"); stt["t"]="я играю"; g.click("#rec17"); g.wait_for_timeout(1500); shot("not recognized")
    if CO=="ru" and UN==3: stt["t"]="хочу хлеб"
    else: stt["t"]=g.evaluate("un=>pack17(un).pairs[1][0]",UN)
    g.click("#rec17"); g.wait_for_timeout(700); g.click("#rec17"); g.wait_for_timeout(1800); shot("stage 2"); g.click("#cant17"); shot("tap mode"); g.click("[data-idea='0']"); shot("reply")
    g.click("#footer button"); 
    run(8,0,True); shot("challenge")
    if g.evaluate("L.queue.some(x=>x.kind==='retell')"): g.evaluate("while(L.queue[L.i].kind!=='retell')next()"); shot("retell")
    b.close()
print("errors",er); print("missing clips",sorted(set(bad))[:20])
W,H=300,568
for z in range(0,len(files),10):
    fs=files[z:z+10]; s=Image.new("RGB",(W*5,H*((len(fs)+4)//5)),"white")
    for i,f in enumerate(fs): s.paste(Image.open(f).convert("RGB").resize((W-6,H-6)),((i%5)*W,(i//5)*H))
    s.save(f"/home/claude/u3b/N{CO}{UN}_{z//10}.png")
