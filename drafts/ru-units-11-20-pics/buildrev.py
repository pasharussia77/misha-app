import json, base64, re
d = json.load(open("../units.json", encoding="utf-8"))
H = json.load(open("hashes.json"))

def hashof(u, i):
    for w in d[str(u)]["words"]:
        if w["id"] == i:
            return re.search(r"img/([a-z0-9]+)\.webp", w["pic"]).group(1)

reuse_src = {
    "muzyku": ("existing", hashof(21, "muzyka"), "music (unit 21)"),
    "zimoy": ("existing", hashof(30, "zima"), "winter (unit 30)"),
    "lyetam": ("existing", hashof(30, "lyeto"), "summer (unit 30)"),
    "shapku": ("new", "shapka", "hat"),
    "kurtku": ("new", "kurtka", "jacket"),
}

def uri(path):
    return "data:image/webp;base64," + base64.b64encode(open(path, "rb").read()).decode()

U = []
for u in range(11, 21):
    ws = []
    for w in d[str(u)]["words"]:
        i = w["id"]
        if i in H:
            ws.append({"id": i, "ru": w["ru"], "en": w["en"], "src": uri("webp/%s.webp" % i), "note": ""})
        elif i in reuse_src:
            k, h, l = reuse_src[i]
            p = "/home/claude/m/img/%s.webp" % h if k == "existing" else "webp/%s.webp" % h
            ws.append({"id": i, "ru": w["ru"], "en": w["en"], "src": uri(p), "note": "Reuses the " + l + " picture"})
    if ws:
        U.append({"u": u, "t": d[str(u)]["title"], "words": ws})
print(sum(len(x["words"]) for x in U))
tpl = open("rev.tpl.html", encoding="utf-8").read()
js = json.dumps(U, ensure_ascii=False).replace("<", "\\u003c")
open("/mnt/user-data/outputs/pics-11-20-review.html", "w", encoding="utf-8").write(tpl.replace("__DATA__", js))
