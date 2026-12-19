"""Print the warm-up log of one learner/course in plain words (reads family-raw/, run `python3 family.py raw` first).
Usage: python3 gatelog.py <profileId> [xm|ru|es] [last N]"""
import json, sys, datetime
pid = sys.argv[1]; course = sys.argv[2] if len(sys.argv) > 2 else "xm"; last = int(sys.argv[3]) if len(sys.argv) > 3 else 12
d = json.load(open(f"family-raw/{pid}__{course}.json")); s = d["data"]; s = json.loads(s) if isinstance(s, str) else s
log = s.get("gateLog") or []; print(len(log), "warm-ups saved; showing the last", min(last, len(log)))
for e in log[-last:]:
    t = datetime.datetime.fromtimestamp(e["t"] / 1000).strftime("%b %d %H:%M")
    print(f'\n#{e.get("seq","?")} {t} v{e.get("v","?")} before lesson {e.get("ck")} pool {e.get("pool")} rule {e.get("rule","?")} {"DONE %ss" % e.get("secs") if e.get("done") else "NOT FINISHED"}')
    for i in e["items"]:
        r = e["res"].get(i["k"]); sy = e["res"].get("say " + i["k"])
        print(f'   {i["k"][0]} {i.get("ru", i["k"][2:])[:38]:38} {i.get("en","")[:26]:26} why={i.get("why")} shown {i.get("ago")} warm-ups ago, score {i.get("sc")}  tap={r} say={sy}')
