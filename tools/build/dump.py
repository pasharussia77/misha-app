import json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(1500)
    d=pg.evaluate("""()=>{useCourse('xm'); const o={units:{},who:WHO};
      for(const u of UNIT_IDS){const x=UNITS[u]; o.units[u]={title:x.title,storyTitle:x.storyTitle,words:x.words,sentences:x.sentences,stories:x.stories||[x.story],chat:x.chat,tips:x.tips,qa:x.qa};}
      return o}""")
    json.dump(d,open('xm_dump.json','w'),ensure_ascii=False,indent=1)
    print(list(d['units']), {k:len(v['stories']) for k,v in d['units'].items()}, d['who'])
    print(json.dumps(d['units']['2']['stories'][2],ensure_ascii=False)[:600])
    print(json.dumps(d['units']['1']['words'][0],ensure_ascii=False))
    b.close()
