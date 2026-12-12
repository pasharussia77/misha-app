import json,sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append("C:"+m.text) if m.type=="error" else None)
    pg.route("**/*", lambda r: r.abort() if "firebase" in r.request.url or "gstatic" in r.request.url or "googleapis" in r.request.url else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(2500)
    r=pg.evaluate("""()=>{const miss=new Set();const texts=[];
      for(const u of [1,2]){const U=XM_UNITS[u];
        U.words.forEach(w=>texts.push(w.ru)); U.sentences.forEach(s=>texts.push(s.ru));
        U.stories.flat().forEach(l=>{ if(l.ru) texts.push(l.ru); if(l.options) l.options.forEach(o=>texts.push(o)); });
        U.chat.forEach(c=>texts.push(c[1])); U.qa.forEach(q=>{texts.push(q.q);texts.push(q.a)}); }
      for(const t of texts){ for(const tok of t.split(/(\\s+)/)){ if(/^\\s+$/.test(tok)||!tok) continue; const m=tok.match(/^([«"(]*)(.*?)([.,!?»")]*)$/); const core=m[2]; if(!/[а-яё]/i.test(core)) continue; if(!XM_GLOSS[norm(core)]) miss.add(norm(core)); } }
      return [...miss]}""")
    print(json.dumps(r,ensure_ascii=False)); print(errs[:5])
