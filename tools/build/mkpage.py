import json,re,base64,html,os
d=json.load(open('xm_dump.json',encoding='utf-8'))
E_=html.escape
who=d['who']; COL={'misha':'#C9792B','mama':'#B5352E','papa':'#3A6EA5','tima':'#7A5BB5','sasha':'#2E8B75','yeva':'#D6558B','tikhon':'#3C7DD9','babushka':'#8A5A3B','dedushka':'#5C6B3A','teacher':'#666'}
def pic(w):
    m=re.search(r"img/([0-9a-f]+\.webp)",w.get('pic',''))
    if not m: return None
    return "data:image/webp;base64,"+base64.b64encode(open('/home/claude/misha-app/img/'+m.group(1),'rb').read()).decode()
out=[]
total_imgs=0
for u,x in d['units'].items():
    out.append(f"<section><h2>Unit {u}: {E_(x['title'])}</h2><p class='st'>{E_(x.get('storyTitle') or '')}</p>")
    out.append("<h3>Words</h3><div class='words'>")
    for w in x['words']:
        p=pic(w)
        if p: total_imgs+=1
        out.append(f"<figure>{'<img src=%s alt=\"\">'%chr(34)+p+chr(34) if False else ('<img src=\"'+p+'\" alt=\"\">' if p else '<div class=\"nop\">no picture yet</div>')}<figcaption><b>{E_(w['ru'])}</b><br>{E_(w['en'])}</figcaption></figure>")
    out.append("</div><h3>Sentences (each gets its own audio)</h3><ol class='sen'>")
    for s in x['sentences']:
        out.append(f"<li><span class='ru'>{E_(s['ru'])}</span><span class='en'>{E_(s['en'])}</span></li>")
    out.append("</ol>")
    for i,st in enumerate(x['stories'],1):
        out.append(f"<h3>Story {i}</h3><div class='dlg'>")
        for l in st:
            if 'q' in l:
                out.append(f"<div class='q'>Question: {E_(l['q'])} <i>({' / '.join(E_(o) for o in l['options'])}; answer: {E_(l['options'][l['answer']])})</i></div>")
            else:
                n=who.get(l['who'],l['who']); c=COL.get(l['who'],'#555')
                out.append(f"<div class='ln'><span class='nm' style='background:{c}'>{E_(n)}</span><span><span class='ru'>{E_(l['ru'])}</span><span class='en'>{E_(l['en'])}</span></span></div>")
        out.append("</div>")
    out.append("<h3>Guidebook dialogue</h3><div class='dlg'>")
    for side,ru,en in x['chat']:
        out.append(f"<div class='ln'><span class='nm' style='background:#888'>{E_(str(side))}</span><span><span class='ru'>{E_(ru)}</span><span class='en'>{E_(en)}</span></span></div>")
    out.append("</div><h3>Tips</h3><ul>"+"".join(f"<li>{E_(t if isinstance(t,str) else json.dumps(t,ensure_ascii=False))}</li>" for t in x['tips'])+"</ul>")
    out.append("<h3>Questions</h3><ul>"+"".join(f"<li><b>{E_(q['q'])}</b> → {E_(q['a'] if isinstance(q['a'],str) else ' / '.join(q['a']))}</li>" for q in x['qa'])+"</ul></section>")
page=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Russian Christmas special: all dialogues and pictures</title>
<style>body{{font-family:system-ui,sans-serif;background:#FBF5EA;color:#3A2A1F;margin:0;padding:16px;max-width:760px;margin:auto;line-height:1.4}}
h1{{font-size:24px;margin:4px 0}}h2{{background:#B5352E;color:#fff;padding:10px 14px;border-radius:12px;margin-top:28px}}section:nth-of-type(2) h2{{background:#1F7A4D}}h3{{margin:20px 0 8px;color:#6b4a2d}}
.st{{margin:0 0 4px;color:#86705E}}.words{{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px}}
figure{{margin:0;background:#fff;border:1px solid #EADCC6;border-radius:14px;padding:8px;text-align:center}}figure img{{width:100%;border-radius:10px;display:block}}.nop{{height:90px;display:flex;align-items:center;justify-content:center;color:#aaa;font-size:13px;background:#f6efe2;border-radius:10px}}figcaption{{margin-top:6px;font-size:15px}}
.sen{{padding-left:22px}}.sen li{{margin:6px 0}}.ru{{font-weight:700;font-size:18px;display:block}}.en{{color:#86705E;font-size:14px;display:block}}
.dlg{{background:#fff;border:1px solid #EADCC6;border-radius:14px;padding:10px}}.ln{{display:flex;gap:10px;padding:6px 0;border-bottom:1px dashed #EADCC6}}.ln:last-child{{border:0}}.nm{{flex:none;color:#fff;font-size:12px;font-weight:700;border-radius:8px;padding:3px 8px;height:fit-content;min-width:64px;text-align:center}}
.q{{background:#FFF3C9;border-radius:8px;padding:6px 10px;margin:6px 0;font-size:14px}}</style></head><body>
<h1>🎄 Russian Christmas special</h1><p>All stories, dialogues and pictures exactly as they are in the app now ({total_imgs} pictures, Style 2). Stress marks shown. Grandpa has no portrait yet.</p>
{''.join(out)}</body></html>"""
open('xm_review.html','w',encoding='utf-8').write(page)
print(total_imgs, len(page))
