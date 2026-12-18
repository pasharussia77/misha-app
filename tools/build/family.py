#!/usr/bin/env python3
"""Live access to the family's Mishaling data (Firebase project mishaling-8f3f8).

The family sync code is a password. It is NEVER stored in the repo:
  - env FAMILY_CODE, or
  - the file ~/.mishaling_family_code (private, outside the repo).
Output masks the code.

Commands:
  python3 family.py raw [--out DIR]      save every state as JSON (read only)
  python3 family.py status               every learner + course summary (read only)
  python3 family.py show KEY FIELD       print one field of one state (KEY = <learnerId>__<course>)
  python3 family.py set KEY FIELD JSON [--yes]
        change one top-level field. Without --yes it only SHOWS the change.
        With --yes it saves the old state to ./family-undo/ first, then writes
        with a NEW t = now so phones take it at their next sync.
  python3 family.py undo FILE [--yes]    put a saved state back (also with a new t)

A write reaches a phone at its next sync, never in the middle of a lesson.
"""
import json, os, sys, time, urllib.request, urllib.error

API_KEY = "AIzaSyBFiu3ZuNP4INXhl9iRMMhUT8TGMn_uj7o"   # public Firebase web key (same as FB_CFG in index.html)
PROJECT = "mishaling-8f3f8"
BASE = f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/(default)/documents"
REFERER = "https://pasharussia77.github.io/"


def code():
    c = os.environ.get("FAMILY_CODE")
    if not c:
        p = os.path.expanduser("~/.mishaling_family_code")
        if os.path.exists(p):
            c = open(p).read()
    if not c:
        sys.exit("No family code: set FAMILY_CODE or create ~/.mishaling_family_code")
    return "".join(c.split()).lower()


def mask(s, c=None):
    c = c or code()
    return s.replace(c, c[:3] + "***" + c[-2:])


def http(method, url, body=None, token=None):
    hdr = {"Content-Type": "application/json", "Referer": REFERER, "Origin": REFERER.rstrip("/")}
    if token:
        hdr["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=hdr, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise SystemExit(mask(f"HTTP {e.code} {method} {url}: {e.read().decode()[:300]}"))


def sign_in():
    r = http("POST", f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={API_KEY}", {"returnSecureToken": True})
    return r["idToken"]


def val(v):
    """Firestore typed value -> python"""
    if "stringValue" in v: return v["stringValue"]
    if "integerValue" in v: return int(v["integerValue"])
    if "doubleValue" in v: return v["doubleValue"]
    if "booleanValue" in v: return v["booleanValue"]
    if "nullValue" in v: return None
    if "mapValue" in v: return {k: val(x) for k, x in v["mapValue"].get("fields", {}).items()}
    if "arrayValue" in v: return [val(x) for x in v["arrayValue"].get("values", [])]
    return v


def doc_fields(d):
    return {k: val(v) for k, v in d.get("fields", {}).items()}


def get_family(tok):
    c = code()
    fam = doc_fields(http("GET", f"{BASE}/families/{c}", token=tok))
    states, page = {}, ""
    while True:
        r = http("GET", f"{BASE}/families/{c}/states?pageSize=100{page}", token=tok)
        for d in r.get("documents", []):
            states[d["name"].rsplit("/", 1)[1]] = doc_fields(d)
        if not r.get("nextPageToken"):
            break
        page = "&pageToken=" + r["nextPageToken"]
    return fam, states


def profiles(fam):
    try:
        return json.loads(fam.get("profiles", "[]"))
    except Exception:
        return []


def cmd_raw(args):
    out = "family-raw"
    if "--out" in args:
        out = args[args.index("--out") + 1]
    os.makedirs(out, exist_ok=True)
    tok = sign_in()
    fam, states = get_family(tok)
    json.dump(fam, open(f"{out}/_family.json", "w"), ensure_ascii=False, indent=1)
    for k, s in states.items():
        json.dump({"t": s.get("t"), "data": json.loads(s["data"])}, open(f"{out}/{k}.json", "w"), ensure_ascii=False, indent=1)
    print(f"saved {len(states)} states to {out}/ (family doc: profT={fam.get('profT')})")


LEVELS = {"ru": [3, 3, 2, 1, 1, 0], "es": [3, 3, 2, 1, 1, 0], "xm": [1, 3, 1, 1, 1, 1]}   # lessons per circle (LEVELS / LEVELS_XM in index.html)
CIRCLES = ["New words", "Sentences", "Speak", "Story", "Unit review", "Fun impro"]
HLR0 = {"b": -1.83, "r": 2.0, "w": -1.0}
INDEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "index.html")


def glossary():
    """word id -> (ru/es text, English), read from index.html (Christmas words are built from dialogues, so they show as ids)"""
    import re
    g = {}
    try:
        s = open(INDEX, encoding="utf8").read()
    except Exception:
        return g
    for m in re.finditer(r'\{id:"([^"]+)", *ru:"([^"]*)", *en:"([^"]*)"', s):
        g.setdefault(m.group(1), []).append((m.group(2).replace("\u0301", ""), m.group(3)))
    return g


def gloss(g, wid, course):
    c = g.get(wid, [])
    if course == "es":
        c = [x for x in c if not any("\u0400" <= ch <= "\u04ff" for ch in x[0])] or c
    elif course == "ru":
        c = [x for x in c if any("\u0400" <= ch <= "\u04ff" for ch in x[0])] or c
    return c[0] if c else (wid, "")


def recall(it, hlr, now):
    th = hlr or HLR0
    import math
    e = th["b"] + th["r"] * math.sqrt(1 + it["r"]) + th["w"] * math.sqrt(1 + it["w"])
    hl = min(274, max(1 / 96, 2 ** e))
    return 2 ** (-((now - it["t"]) / 864e5) / hl)


def norm(s):
    import unicodedata, re
    s = s.replace("\u0301", "")
    s = unicodedata.normalize("NFD", s)
    s = re.sub("[\u0300\u0301\u0308]", "", s)
    s = unicodedata.normalize("NFC", s).lower().replace("\u0451", "\u0435")
    return re.sub(r"[.,!?\u00bf\u00a1\u00ab\u00bb\u201c\u201d\"\u2019']", "", s).strip()


def word_rows(d, course, g, now):
    """same score as the app's wordStats(): pron 35 / memory 40 / accuracy 25; without pron memory 55 / accuracy 45"""
    rows = []
    wp = d.get("wpron") or {}
    first, mist = set(d.get("wkFirst") or []), set(d.get("mistakes") or [])
    for k, it in (d.get("mem") or {}).items():
        if not k.startswith("w:"):
            continue
        wid = k[2:]
        ru, en = gloss(g, wid, course)
        mem = round(100 * recall(it, d.get("hlr"), now))
        acc = round(100 * it["r"] / (it["r"] + it["w"])) if it["r"] + it["w"] else None
        toks = [norm(t) for t in ru.split()]
        pr = [wp[t] for t in toks if t in wp]
        pron = round(sum(o["sum"] / o["n"] for o in pr) / len(pr)) if pr else None
        if pron is None:
            score = round(0.55 * mem + 0.45 * (acc if acc is not None else mem))
        else:
            score = round(0.35 * pron + 0.40 * mem + 0.25 * (acc if acc is not None else mem))
        rank = (-1000 if wid in first else 0) + (-300 if k in mist else 0) + score
        rows.append(dict(id=wid, ru=ru, en=en, score=score, mem=mem, acc=acc, pron=pron, r=it["r"], w=it["w"], rank=rank, flag=("failed-in-workout " if wid in first else "") + ("recent-mistake" if k in mist else "")))
    return sorted(rows, key=lambda x: x["rank"])


def sent_rows(d, now):
    rows = []
    for k, it in (d.get("mem") or {}).items():
        if k.startswith("s:"):
            rows.append((round(100 * recall(it, d.get("hlr"), now)), it["r"], it["w"], k[2:]))
    return sorted(rows)


def unit_summary(d, course):
    lv = LEVELS[course]
    units = sorted({int(k[4:]) if k != "done" else 1 for k in d if k == "done" or (k.startswith("done") and k[4:].isdigit())})
    full, part, untouched = [], [], 0
    for u in units:
        a = d.get("done" if u == 1 else f"done{u}") or []
        need = lv[:5] if course != "xm" else lv[:5]
        got = [min(a[i] if i < len(a) else 0, need[i]) for i in range(5)]
        if got == need:
            full.append(u)
        elif any(got):
            part.append((u, got))
        else:
            untouched += 1
    return full, part


def cmd_status(args):
    tok = sign_in()
    fam, states = get_family(tok)
    names = {p["id"]: p.get("name", p["id"]) for p in profiles(fam)}
    g = glossary()
    now = int(time.time() * 1000)
    today = time.strftime("%Y-%m-%d")
    print(f"family {mask(code())}: {len(names)} learners, {len(states)} states. Today {today}.")
    print("(App version per phone is not part of the synced data; use the report file for that.)")
    for k, s in sorted(states.items(), key=lambda kv: (names.get(kv[0].split('__')[0], ''), kv[0])):
        lid, _, course = k.partition("__")
        d = json.loads(s["data"])
        full, part = unit_summary(d, course)
        st = d.get("stats") or {}
        tm = d.get("time") or {}
        last7 = sum(v for kk, v in tm.items() if kk >= time.strftime("%Y-%m-%d", time.localtime(time.time() - 7 * 86400)))
        print(f"\n== {names.get(lid, lid)} / {course}   (state {k}, last saved {time.strftime('%Y-%m-%d %H:%M', time.localtime((s.get('t') or 0) / 1000))})")
        print(f"   units complete: {len(full)}" + (f" ({full[0]}-{full[-1]})" if full else "") + (f";  in progress: " + ", ".join(f"unit {u} {got}" for u, got in part) if part else ""))
        print(f"   stars {d.get('stars')} (earned {d.get('earned')}), streak {d.get('streak')} (best {d.get('bestStreak')}), last day {d.get('lastDay')}, days played {len(d.get('days') or [])}, practice last 7 days {round(last7 / 60)} min")
        if st:
            print(f"   lessons {st.get('lessons')}, practice {st.get('practice')}, answers {st.get('answers')}, correct {st.get('correct')} ({round(100 * st.get('correct', 0) / max(1, st.get('answers', 0)))}%)")
        if d.get("resume"):
            print(f"   unfinished lessons saved: {', '.join(d['resume'].keys())}")
        bad = [m for m in (d.get('mistakes') or []) if 'undefined' in m]
        if bad:
            print(f"   WARNING: mistakes list holds {len(bad)} broken key(s): {bad}")
        if course == "xm":
            print(f"   say-it parts done: {d.get('xmRoles')}")
        rows = word_rows(d, course, g, now)
        if rows:
            print(f"   weakest words ({len(rows)} practiced):")
            for r in rows[:20]:
                print(f"     {r['score']:>3}  mem {r['mem']:>3} acc {r['acc'] if r['acc'] is not None else '-':>3} pron {r['pron'] if r['pron'] is not None else '-':>3}  r{r['r']}/w{r['w']}  {r['ru']} = {r['en']} {r['flag']}")
        srows = sent_rows(d, now)
        if srows:
            print(f"   sentences with a practice record: {len(srows)}; weakest 10:")
            for rc, r, w, ru in srows[:10]:
                print(f"     recall {rc:>3}  r{r}/w{w}  {ru}")



def to_fs(v):
    """python -> Firestore typed value (only what a state document needs: strings and integers)"""
    if isinstance(v, bool): return {"booleanValue": v}
    if isinstance(v, int): return {"integerValue": str(v)}
    if isinstance(v, float): return {"doubleValue": v}
    return {"stringValue": v}


def write_state(tok, key, data):
    """new t = now, so every phone takes it at its next sync (the app's 'newest t wins' rule).
    Local phone states also carry _t inside the data; keep it equal to t."""
    now = int(time.time() * 1000)
    data = dict(data)
    data["_t"] = now
    body = {"fields": {"t": to_fs(now), "data": to_fs(json.dumps(data, ensure_ascii=False, separators=(",", ":")))}}
    http("PATCH", f"{BASE}/families/{code()}/states/{key}", body, tok)
    return now


def load_state(tok, key):
    c = code()
    d = http("GET", f"{BASE}/families/{c}/states/{key}", token=tok)
    f = doc_fields(d)
    return f, json.loads(f["data"])


def cmd_show(args):
    key, field = args[0], args[1]
    tok = sign_in()
    f, d = load_state(tok, key)
    print(json.dumps(d.get(field), ensure_ascii=False, indent=1)[:4000])


def cmd_set(args):
    yes = "--yes" in args
    a = [x for x in args if x != "--yes"]
    key, field, newjson = a[0], a[1], a[2]
    new = json.loads(newjson)
    tok = sign_in()
    f, d = load_state(tok, key)
    old = d.get(field)
    print(f"state {key}, field '{field}'")
    print("  OLD:", json.dumps(old, ensure_ascii=False)[:600])
    print("  NEW:", json.dumps(new, ensure_ascii=False)[:600])
    if not yes:
        print("Nothing written. Ask Galina, then run again with --yes.")
        return
    os.makedirs("family-undo", exist_ok=True)
    undo = f"family-undo/{key}-{int(time.time())}.json"
    json.dump({"key": key, "t": f.get("t"), "data": d}, open(undo, "w"), ensure_ascii=False)
    d[field] = new
    t = write_state(tok, key, d)
    print(f"Written (t={t}). Old state saved to {undo}. Phones take it at their next sync.")


def cmd_undo(args):
    yes = "--yes" in args
    path = [x for x in args if x != "--yes"][0]
    saved = json.load(open(path))
    print(f"would restore state {saved['key']} from {path}")
    if not yes:
        print("Nothing written. Run again with --yes.")
        return
    t = write_state(sign_in(), saved["key"], saved["data"])
    print(f"Restored (new t={t}).")


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    {"raw": cmd_raw, "status": cmd_status, "show": cmd_show, "set": cmd_set, "undo": cmd_undo}.get(a[0], lambda _: sys.exit("unknown command: " + a[0]))(a[1:])


if __name__ == "__main__":
    main()
