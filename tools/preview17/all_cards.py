from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); g=b.new_page(viewport={"width":360,"height":740}); er=[]; g.on("pageerror",lambda e:er.append(str(e)[:200]))
    g.route("**/*",lambda r:r.abort() if not r.request.url.startswith("file") else r.continue_())
    g.goto("file:///home/claude/misha-app/preview/index.html"); g.wait_for_timeout(1500)
    print(g.evaluate("""()=>{let n=0,bad=[];P.profiles.push({id:'pt',name:'T',avatar:'🦊',course:'ru'});P.current='pt';NOSAVE=true;
     for(const co of ['ru','es']){COURSE=co;useCourse(co);S=withAz(clone(DEFAULT));S.unlockAll=true;S.listenOn=false;S.storyGuesses={};
      for(const u of UNIT_IDS){S.storyGuesses[u]=1;for(let lv=0;lv<9;lv++)for(let k=0;k<LEVELS[lv].lessons;k++){setUnit(u);let q=buildLesson(lv,k).filter(x=>x.type==='path17');if(!q.length)continue;runQueue(q,{kind:'practice',practice:'review'});
        for(let i=0;i<L.queue.length;i++){L.i=i;try{RENDER.path17(L.queue[i]);n++;if(/undefined|null|NaN/.test(app.innerText))bad.push([co,u,L.queue[i].kind,'text']);if(document.documentElement.scrollWidth>innerWidth)bad.push([co,u,L.queue[i].kind,'wide']);
          if(L.queue[i].kind==='mission')for(let a=0;a<(L.queue[i].stage?2:4);a++){const e=L.queue[i];for(const c of branch17(e,a)){const s=L.queue;L.queue=[c];L.i=0;RENDER.path17(c);n++;if(c.kind==='mission')for(let z=0;z<2;z++){const d=branch17(c,z)[0];L.queue=[d];RENDER.path17(d);n++;}L.queue=s;L.i=i;}}
        }catch(e){bad.push([co,u,L.queue[i]&&L.queue[i].kind,String(e).slice(0,120)]);}}}
       if(quest17(u)){const q=adventureQueue(u,0);runQueue(q,{kind:'practice',practice:'review'});for(let i=0;i<q.length;i++){L.i=i;try{RENDER.path17(q[i]);n++}catch(e){bad.push([co,u,'adv',String(e).slice(0,100)])}}}
      }}return [n,bad.length,bad.slice(0,12)]}""")); print(er[:5]); b.close()
