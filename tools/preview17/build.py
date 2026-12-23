"""Build misha-app/preview/ from the ChatGPT 17.0.0-preview.1 files.
- assets (img/, voices/, icons) load from the main app folder (../)
- its own saved data: every localStorage/sessionStorage key gets the prefix "pv17b:"
- first run copies the main app's settings (learners list, Microsoft key, theme)
  but NOT the family sync code and NOT any progress; progress comes from the
  test family once its code is entered in Grown-up settings > Family sync
- its own service worker cache names, so it never deletes the main app's caches
"""
import json, re, sys, os
_HERE = os.path.dirname(os.path.abspath(__file__))
def _built():
    """new.js with the @N@ clip placeholders filled from u3-ru-clips.json and @PIC@ = the picnic picture"""
    s = open(os.path.join(_HERE, "new.js"), encoding="utf-8").read()
    for i, v in json.load(open(os.path.join(_HERE, "u3-ru-clips.json"), encoding="utf-8")).items(): s = s.replace(f'"@{i}@"', f'"{v["clip_id"]}"')
    s = s.replace("@PIC@", "829d2dec1871"); assert not re.search(r'"@\d+@"|@PIC@', s); return s

SRC = os.environ.get("PV_SRC",os.path.join(os.path.dirname(os.path.abspath(__file__)),"src"))
OUT = os.environ.get("PV_OUT",os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","preview"))
os.makedirs(OUT, exist_ok=True)
h = open(f"{SRC}/index.html", encoding="utf-8").read()
n0 = len(h)

SHIM = r"""<script>
/* PREVIEW ONLY: keep this copy's saved data apart from the real Mishaling app on the same phone */
(function(){
  var PFX = "pv17b:", rl = window.localStorage, rs = window.sessionStorage;
  function wrap(real){
    function keys(){ var a = []; for (var i = 0; i < real.length; i++){ var k = real.key(i); if (k && k.indexOf(PFX) === 0) a.push(k.slice(PFX.length)); } return a; }
    return {
      getItem: function(k){ return real.getItem(PFX + k); },
      setItem: function(k, v){ real.setItem(PFX + k, String(v)); },
      removeItem: function(k){ real.removeItem(PFX + k); },
      key: function(i){ var a = keys(); return i < a.length ? a[i] : null; },
      get length(){ return keys().length; },
      clear: function(){ keys().forEach(function(k){ real.removeItem(PFX + k); }); }
    };
  }
  try {
    if (!rl.getItem(PFX + "__init")){
      var p = rl.getItem("misha-app-profiles");
      if (p){
        var o = JSON.parse(p);
        delete o.sync;              /* never the real family code */
        delete o.lastBackup;
        rl.setItem(PFX + "misha-app-profiles", JSON.stringify(o));
      }
      rl.setItem(PFX + "__init", String(Date.now()));
    }
  } catch(e){}
  Object.defineProperty(window, "localStorage", {value: wrap(rl), configurable: true});
  Object.defineProperty(window, "sessionStorage", {value: wrap(rs), configurable: true});
})();
</script>
"""

assert h.count("<head>") == 1
h = h.replace("<head>", "<head>\n" + SHIM, 1)
h = h.replace("<title>Mishaling</title>", "<title>Mishaling Preview</title>", 1)
h = h.replace('href="mishaling-apple-touch.png"', 'href="../mishaling-apple-touch.png"', 1)
# asset paths -> main folder
for q in ['"', "'", "`", "("]:
    h = h.replace(q + "img/", q + "../img/")
    h = h.replace(q + "voices/", q + "../voices/")
# the background picture saver scans script text for img/<id>.webp
old = r"match(/img\/[0-9a-f]{12}\.webp(?=' alt)/g)"
assert h.count(old) == 1
h = h.replace(old, r"match(/\.\.\/img\/[0-9a-f]{12}\.webp(?=' alt)/g)")
left = re.findall(r"""[\"'`(]img/|[\"'`(]voices/""", h)
assert not left, left
_w="d[i] = (Math.random() * 2 - 1) * 0.0006;"; assert h.count(_w)==1
h=h.replace(_w,"d[i] = (i & 1 ? 1 : -1) * 0.0000306;   /* inaudible: the smallest possible signal, at a pitch too high to hear (16.46.1) */")
_t='  tima: () => "🦔",'; assert h.count(_t)==1
h=h.replace(_t,'  tima: () => `<img class="chip tima" src="../img/27bde3829f6e.webp" alt="Tima the hedgehog">`,')
# Claude's polish of the new routines
_m='useCourse(COURSE);\nif ("serviceWorker" in navigator'; assert h.count(_m)==1
h=h.replace(_m, _built()+"\n"+_m,1)
_k=h.rindex("</style>",0,h.index("<body")) if "<body" in h else h.index("</style>")
h=h[:_k]+open(os.path.join(_HERE,"new.css"),encoding="utf-8").read()+h[_k:]
assert h.count('const APP_VERSION = "17.0.0-preview.3";')==1
h=h.replace('const APP_VERSION = "17.0.0-preview.3";','const APP_VERSION = "17.0.0-preview.3 + Claude fixes 3";')
# return button on the "Who's learning" screen, same place as the switch in the main app
_i = h.index('id="parentBtn"'); _j = h.index("</button></div>\n", _i) + len("</button></div>\n")
h = h[:_j] + '      <div style="margin-top:12px"><button class="btn ghost" id="goMain">🐿️ Back to the regular Mishaling</button><p class="sub" style="text-align:center;margin:8px 0 0">You’re in the ChatGPT test version.</p></div>\n' + h[_j:]
_b = '  $("#parentBtn").onclick = parentGate;\n'; assert h.count(_b) == 1
h = h.replace(_b, _b + '  $("#goMain").onclick = () => { save(); location.href = "../"; };\n', 1)
open(f"{OUT}/index.html", "w", encoding="utf-8").write(h)

sw = open(f"{SRC}/sw.js", encoding="utf-8").read()
import re as _re
sw = _re.sub(r'const CACHE="misha-app-v\d+"', 'const CACHE="misha-preview-v4"', sw)
sw = sw.replace(r"/^misha-app-v\d+$/", r"/^misha-preview-v\d+$/")
assert 'misha-preview-v4' in sw and r"/^misha-preview-v\d+$/" in sw and "misha-app-v" not in sw
open(f"{OUT}/sw.js", "w", encoding="utf-8").write(sw)

m = json.load(open("/home/claude/misha-app/manifest.json"))
m["name"] = "Mishaling Preview"; m["short_name"] = "Preview"
m["description"] = "Test copy of Mishaling 17 (ChatGPT preview 2). Not the real app."
for ic in m["icons"]: ic["src"] = "../" + ic["src"]
json.dump(m, open(f"{OUT}/manifest.json", "w"), indent=2)
print("ok", n0, "->", len(h))
