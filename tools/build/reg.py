from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(viewport={"width":390,"height":780}).new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    r=pg.evaluate("""()=>{const o={};
      P.profiles.push({id:'pt',name:'Tikhon',avatar:'🦊',course:'ru'}); P.profiles.push({id:'pe',name:'Yeva',avatar:'🦄',course:'es'}); P.current='pt'; COURSE='ru'; useCourse('ru'); S=ensureFieldsEarly(withAz(clone(DEFAULT))); S.stars=7; S.earned=7; NOSAVE=false; save();
      o.ruKeyBefore=localStorage.getItem(stKey('pt','ru'));
      enterSeason(SEASONALS[0]); S.stars=99; save();
      o.keys=Object.keys(localStorage).filter(k=>k.includes(':pt'));
      o.xmStars=JSON.parse(localStorage.getItem(stKey('pt','xm'))).stars;
      leaveSeason();
      o.after={course:COURSE,cc:CC,stars:S.stars,levels:LEVELS.map(l=>l.lessons).join(','),units:UNIT_IDS.length,body:document.body.classList.contains('xmode')};
      o.ruKeyAfterSame=localStorage.getItem(stKey('pt','ru'))===o.ruKeyBefore || JSON.parse(localStorage.getItem(stKey('pt','ru'))).stars;
      // ru lessons still run
      S.unlockAll=true; let bad=[]; for(let lv=0;lv<5;lv++){ try{ startLesson(lv,1); for(let i=0;i<L.queue.length;i++){L.i=i;showExercise();} }catch(e){bad.push(lv+':'+e)} }
      o.ruBad=bad;
      // spanish learner: enter and leave
      P.current='pe'; COURSE='es'; useCourse('es'); S=withAz(loadS('pe','es')); home();
      enterSeason(SEASONALS[0]); o.es1={course:COURSE,cc:CC,u:UNIT_IDS.join(',')}; leaveSeason(); o.es2={course:COURSE,cc:CC,u:UNIT_IDS.length,w:ALLWORDS[0].ru}; 
      // season off hides tab
      SEASONALS[0].on=false; home(); o.tabOff=!document.querySelector('.seasontab'); SEASONALS[0].on=true;
      // date window
      SEASONALS[0].from='01-01'; SEASONALS[0].to='01-02'; o.win=seasonActive(SEASONALS[0]); SEASONALS[0].from=null; SEASONALS[0].to=null;
      return o}""")
    import json; print(json.dumps(r,ensure_ascii=False,indent=1)); print(errs)
