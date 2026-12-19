"""Christmas warm-up 16.40.0: unlocking, a gate before EVERY new lesson, 2 words + 2 sentences (16.42.0) by rotation (no repeats in the last 2 warm-ups,
at most 1 missed word and 1 missed sentence per warm-up), speaking part, bounded retry."""
import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(["python3","-m","http.server","8796"],cwd="/home/claude/misha-app",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
bad=[]
def fail(m): bad.append(m); print("FAIL",m,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780}); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("http://localhost:8796/index.html"); pg.wait_for_timeout(500)
    pg.evaluate("""()=>{P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); NOSAVE=true; home();}""")
    pg.wait_for_timeout(200); pg.click(".seasontab"); pg.wait_for_function("COURSE==='xm'",timeout=90000); pg.wait_for_timeout(400)

    # 1. unlocking: a dialogue alone unlocks nothing; a finished word lesson unlocks only its group; sentences need a real answer
    r=pg.evaluate("""()=>{
      const u=UNIT_IDS[0], g=UNITS[u].groups.length; const out={groups:g, sents:UNITS[u].sentences.length};
      S.unlockAll=false; S.mem={}; D(u).splice(0,5,1,0,0,0,0); out.afterDialogue=[learnedW(u).length, learnedS(u).length];
      D(u).splice(0,5,1,1,0,0,0); out.afterLesson1=[learnedW(u).length, learnedS(u).length, UNITS[u].groups[0].length];
      const s0=UNITS[u].sentences[0]; S.mem={['s:'+s0.ru]:{r:1,w:0,t:Date.now()}}; out.afterAnswer=learnedS(u).length;
      D(u).splice(0,5,1,3,0,0,0); out.allGroups=learnedW(u).length; out.total=UNITS[u].groups.flat().length; return out}""")
    print("unlock",r)
    if r["afterDialogue"]!=[0,0]: fail("a dialogue alone unlocked review items %s"%r["afterDialogue"])
    if r["afterLesson1"][0]!=r["afterLesson1"][2]: fail("one word lesson did not unlock exactly its group %s"%r["afterLesson1"])
    if r["afterLesson1"][1]!=0: fail("sentences unlocked without being answered")
    if r["afterAnswer"]!=1: fail("an answered sentence is not counted")
    if r["allGroups"]!=r["total"]: fail("all groups not unlocked after the word lessons")

    # 2. rotation simulation: everything learned, 12 warm-ups, all correct
    sim="""(mode)=>{
      const out={gates:[]}; S.unlockAll=false; S.mistakes=[]; S.xmg=null; S.revCirc=[];
      UNIT_IDS.slice(0,3).forEach(u=>{D(u).splice(0,5,1,3,3,0,0); UNITS[u].sentences.forEach(s=>{S.mem['s:'+s.ru]={r:2,w:0,t:Date.now()}})});
      out.pool=[learnedWords().length, learnedSentences().length];
      const hard=learnedWords()[0]; const hardKey='w:'+hard.id;
      for(let i=0;i<14;i++){
        xmGate(()=>{}, 'k'+i);
        const e=L.gateLogE, keys=e.items.map(x=>x.k);
        out.gates.push(keys);
        const types=L.queue.map(q=>q.type+(q.mode?':'+q.mode:''));
        (out.types=out.types||[]).push(types.join(','));
        keys.forEach(k=>{ e.res[k]= (mode==='miss' && k===hardKey) ? 0 : 1; xmMarkShown(k) });
        (out.whys=out.whys||[]).push(e.items.map(x=>x.k+'|'+x.why)); (out.us=out.us||[]).push(e.items.map(x=>x.k[0]+(x.u||0)));  (out.ovl=out.ovl||[]).push(e.items.filter(x=>x.k[0]=='s').some(x=>e.items.filter(y=>y.k[0]=='w').some(y=>[...xmStems(x.ru)].some(t=>xmStems(y.ru).has(t)))));
        gateDone();
      }
      out.hardKey=hardKey; return out}"""
    for mode in ("ok","miss"):
        o=pg.evaluate(sim,mode); G=o["gates"]
        words=lambda g:[k for k in g if k.startswith("w:")]; sents=lambda g:[k for k in g if k.startswith("s:")]
        print(mode,"pool",o["pool"],"gate sizes",[ (len(words(g)),len(sents(g))) for g in G][:4],"...")
        for i,g in enumerate(G):
            if len(words(g))!=2 or len(sents(g))!=2: fail("%s: gate %d has %d words %d sentences"%(mode,i,len(words(g)),len(sents(g))))
            if len(set(g))!=len(g): fail("%s: duplicate inside gate %d"%(mode,i))
            for back in (1,2):
                if i>=back:
                    same=set(g)&set(G[i-back])
                    if mode=="ok" and same: fail("ok: gate %d repeats %s from %d gates back"%(i,sorted(same)[:2],back))
                    if mode=="miss": same-={o["hardKey"]}
                    if mode=="miss" and same and back==1: fail("miss: gate %d repeats %s from the previous gate"%(i,sorted(same)[:2]))
        cnt={}
        for g in G:
            for k in g: cnt[k]=cnt.get(k,0)+1
        dw=len([k for k in cnt if k.startswith("w:")]); mx=max(v for k,v in cnt.items() if k!=o["hardKey"]) if mode=="miss" else max(cnt.values())
        print(mode,"gates where a sentence shares a word with a chosen word:",sum(o["ovl"]),"of",len(o["ovl"]))
        if sum(o["ovl"])>len(o["ovl"])*0.25: fail("%s: too many sentences repeat a chosen word"%mode)
        U=o["us"]; noW=sum(1 for g in U if not any(x[0]=="w" and int(x[1:])>=2 for x in g)); noS=sum(1 for g in U if not any(x[0]=="s" and int(x[1:])>=2 for x in g))
        print(mode,"gates without a word / sentence from the newest two units:",noW,noS)
        if noW: fail("%s: a warm-up had no word from the newest two units (%d)"%(mode,noW))
        import collections
        cu=collections.Counter(int(x[1:]) for g in U[:4] for x in g if x[0]=="w"); print(mode,"word picks by unit in the first 4 warm-ups",dict(cu))
        if mode=="ok" and not (cu.get(3,0)>cu.get(1,0)): fail("later unit words are not shown more than the first unit in the first 4 warm-ups: %s"%dict(cu))
        print(mode,"distinct words",dw,"of",o["pool"][0],"distinct sentences",len([k for k in cnt if k.startswith('s:')]),"of",o["pool"][1],"max appearances",mx,"hard word",cnt.get(o["hardKey"]))
        if dw<min(o["pool"][0],12): fail("%s: only %d distinct words in 14 warm-ups"%(mode,dw))
        if mx>6: fail("%s: one item appeared %d times in 14 warm-ups"%(mode,mx))
        if mode=="miss":
            back=[i for i,w in enumerate(o["whys"]) if any(x.startswith(o["hardKey"]+"|missed-return") for x in w)]
            print("missed word returned as a miss-return in gates",back)
            if len(back)>2: fail("a missed word returned as urgent more than once per 8 warm-ups: %s"%back)
            hits=[i for i,g in enumerate(G) if o["hardKey"] in g]
            if len(hits)<2: fail("a missed word never came back")
            if any(b-a<2 for a,b in zip(hits,hits[1:])): fail("a missed word came back in two warm-ups in a row")
        if "speak:recall" not in o["types"][0] or o["types"][0].count("speak:recall")!=4: fail("warm-up speaking part is not 4 say-it items: "+o["types"][0])

    # 2b. the warm-up log says what was shown, why, and when (16.41.0)
    lg=pg.evaluate("S.gateLog.slice(-3)")
    print("log sample",lg[-1])
    for e in lg:
        if not (e.get("ck") and e.get("pool") and e.get("seq") and e.get("done") is True and e.get("v")): fail("log entry misses ck/pool/seq/done/v: %s"%list(e))
        for it in e["items"]:
            if not (it.get("ru") and it.get("en") and it.get("why")): fail("log item without text or reason: %s"%it)
        if len(e["items"])!=4: fail("log entry has %d items"%len(e["items"]))

    # 2c. per-item marking, easy items rest, soft no-overlap
    r=pg.evaluate("""()=>{
      S.unlockAll=false; S.mistakes=[]; S.xmg=null; S.revCirc=[]; S.mem={};
      UNIT_IDS.slice(0,3).forEach(u=>{D(u).splice(0,5,1,3,3,0,0); UNITS[u].sentences.forEach(s=>{S.mem['s:'+s.ru]={r:3,w:0,t:Date.now()}})});
      const out={}; const ws=learnedWords();
      /* unfinished: answer only the first item, then leave */
      xmGate(()=>{}, 'u1'); const first=L.gateLogE.items[0].k; xmMarkShown(first); const planned=L.gateLogE.items.map(x=>x.k);
      out.shownAfterQuit=Object.keys(S.xmg.shown); out.first=first; out.planned=planned; L=null;
      /* easy rests: one word known very well and practiced now, one fading */
      S.xmg=null; S.mem={}; ws.forEach(w=>{S.mem['w:'+w.id]={r:30,w:0,t:Date.now()}}); UNIT_IDS.slice(0,3).forEach(u=>{UNITS[u].sentences.forEach(s=>{S.mem['s:'+s.ru]={r:3,w:0,t:Date.now()}})});
      S.mem['w:'+ws[3].id]={r:2,w:1,t:Date.now()-12*864e5}; S.mem['w:'+ws[5].id]={r:1,w:1,t:Date.now()-9*864e5};
      xmGate(()=>{}, 'u2'); out.weakFirst=L.gateLogE.items.filter(x=>x.k[0]=='w').map(x=>x.k); out.expect=['w:'+ws[3].id,'w:'+ws[5].id]; L=null;
      /* a word and a sentence that share a word: the sentence is avoided when there is another choice */
      S.xmg=null; S.mem={}; S.mistakes=[]; UNIT_IDS.slice(0,3).forEach(u=>{UNITS[u].sentences.forEach(s=>{S.mem['s:'+s.ru]={r:3,w:0,t:Date.now()}})}); xmGate(()=>{}, 'u3'); const e=L.gateLogE; out.ovl=e.items.filter(x=>x.k[0]=='s').filter(x=>e.items.filter(y=>y[0]=='w').length>=0 && e.items.filter(y=>y.k[0]=='w').some(y=>[...xmStems(x.ru)].some(t=>xmStems(y.ru).has(t)))).length; L=null;
      return out}""")
    print("2c",r)
    if r["shownAfterQuit"]!=[r["first"]]: fail("an unfinished warm-up marked items it never reached: %s"%r["shownAfterQuit"])
    if sorted(r["weakFirst"])!=sorted(r["expect"]): fail("fading items were not chosen before well-known ones: %s vs %s"%(r["weakFirst"],r["expect"]))
    if r["ovl"]: fail("a sentence shares a word with a chosen word although alternatives exist")

    # 3. a warm-up before EVERY new lesson (and not for replays, optional circle, or a lesson already gated)
    r=pg.evaluate("""()=>{
      const u=UNIT_IDS[0]; S.revCirc=[]; S.revDay=todayKey(); S.lvStarted=[]; S.resume={}; D(u).splice(0,5,1,1,0,0,0);
      const a=gateNeeded(u,1);                        /* second New-words lesson, same day, same circle: needs one */
      S.revCirc=[nextKey(u,1)]; const b=gateNeeded(u,1);   /* already warmed up for this lesson */
      D(u)[1]=2; const c=gateNeeded(u,1);              /* the next lesson: new warm-up */
      D(u)[1]=3; const d=gateNeeded(u,1);              /* circle finished = replay: none */
      D(u)[5]=0; const e=gateNeeded(u,5);              /* Fun impro (optional): none */
      return [a,b,c,d,e]}""")
    print("per-lesson",r)
    if r!=[True,False,True,False,False]: fail("warm-up per lesson wrong: %s"%r)

    # 4. retry of a retry is not asked again (Christmas)
    r=pg.evaluate("""()=>{
      const u=UNIT_IDS[0]; setUnit(u); const w=learnedWords()[0]; const ex={...meaningEx(w,learnedWords()),practice:true};
      L={level:1,n:0,queue:[ex],i:0,total:1,firstTry:0,graded:0,requeued:new Set(),start:Date.now(),storyShown:[],combo:0,pendingCombo:0,reviewShown:true,kind:'practice',practice:'gate',gate:{next(){},ck:'x'}};
      app.innerHTML='<div id=footer></div><div class=body></div>';
      feedback(false,'x'); const afterFirst=L.queue.length;           /* one retry appended */
      L.i=1; feedback(false,'x'); const afterRetry=L.queue.length;     /* failed retry: nothing more */
      return [afterFirst,afterRetry]}""")
    print("retry",r)
    if r!=[2,2]: fail("retry loop not bounded: %s"%r)
    if errs: fail("page errors "+"; ".join(errs[:2]))
    b.close()
srv.terminate()
print("XM GATE TEST","PASS" if not bad else "FAIL %d"%len(bad))
