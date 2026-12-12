from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={"width":390,"height":780}); errs=[]
    pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto("file:///home/claude/build/review5.html"); pg.wait_for_timeout(400)
    pg.click("#r1 [data-a=good]"); pg.click("#r2 [data-a=fix]"); pg.fill("#r2 textarea","Хорошо, идите!"); pg.click("#r3 [data-a=rm]")
    pg.click("#cp"); pg.wait_for_timeout(300)
    print(pg.input_value("#ta")); print(errs)
    pg.screenshot(path="s_rev2.png"); b.close()
