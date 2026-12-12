import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2000)
    r=pg.evaluate("""()=>{const tok=s=>(norm(s).match(/[а-я]+/g)||[]);
      const known=new Set(), k2=new Set();
      for(const u of [1,2,3,4,5,6,7,8]){const U=COURSES.ru.units[u]; const add=(s)=>tok(s).forEach(t=>{known.add(t); if(u<=2)k2.add(t)}); U.words.forEach(w=>add(w.ru)); U.sentences.forEach(x=>add(x.ru));}
      const mine=new Set(), listw=new Set();
      const listTxt="каша борщ суп черный хлеб очень вкусно я хочу кушать голодный голодная помою посуду подмету уберу со стола наелась наелся блинчики сметана с рождеством новым годом конфеты дедушка ты молодец подарок подарки поздравляю идите рождество новый год".split(" ");
      listTxt.forEach(t=>listw.add(norm(t)));
      ['саша','ева','тихон'].forEach(t=>listw.add(t));
      for(const u of [1,2]){const U=XM_UNITS[u]; const add=s=>tok(s).forEach(t=>mine.add(t));
        U.words.forEach(w=>add(w.ru)); U.sentences.forEach(s=>add(s.ru)); U.stories.flat().forEach(l=>{if(l.ru)add(l.ru); if(l.options)l.options.forEach(o=>{if(/[а-я]/i.test(o))add(o)})}); U.chat.forEach(c=>add(c[1])); U.qa.forEach(q=>{add(q.q);add(q.a)});}
      const unk=[...mine].filter(t=>!known.has(t)&&!listw.has(t));
      const u38=[...mine].filter(t=>known.has(t)&&!k2.has(t)&&!listw.has(t));
      return {unknown:unk, from3to8:u38}}""")
    print(json.dumps(r,ensure_ascii=False))
