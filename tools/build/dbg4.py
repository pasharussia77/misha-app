from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page()
    pg.route("**/*", lambda r: r.abort() if any(x in r.request.url for x in ["firebase","gstatic","googleapis"]) else r.continue_())
    pg.goto("file:///home/claude/misha-app/index.html"); pg.wait_for_timeout(1500)
    print(pg.evaluate("""()=>{useCourse('xm'); const o=[]; for(const u of UNIT_IDS){UNITS[u].stories.forEach((s,i)=>s.forEach(l=>{ if(!l.q && !AV[l.who]) o.push(u+':'+i+':'+JSON.stringify(l).slice(0,80)) })); }
      return o.concat(Object.keys(AV).join())}"""))
    b.close()
