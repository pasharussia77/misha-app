#!/usr/bin/env python3
"""Daily Christmas-course plan: did each child practice more or less than planned yesterday,
and how many minutes a day they need from today on to finish the course by the end of Dec 23 2026.

Reads the live family data through family.py (family code from ~/.mishaling_family_code, never printed).
Pace = the child's own minutes per exercise step so far (warm-up time is inside it). Remaining work is
weighted by the number of exercise steps in each circle (measured by fullplay.py, Dec 18).
Plan targets are kept in ~/xmplan-state.json (outside the repo) so tomorrow's report can compare.

  python3 xmplan.py            report + save today's targets
  python3 xmplan.py --dry      report only
"""
import json, os, sys, time, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import family

DEADLINE = datetime.date(2026, 12, 23)
MARGIN = 1.20
LEARNERS = {"Tikhon": "p1793477147137", "Yeva": "p1793489838749", "SASHA": "p1794190809790"}
LEVELS = [1, 3, 1, 1, 1]          # Dialogue, New words, Hear & repeat, Say it, Unit review (Fun impro is optional and left out)
NAMES = ["Dialogue", "New words", "Hear & repeat", "Say it", "Unit review"]
STEPS = {   # exercise steps per lesson, [unit][circle] -> list per lesson
    0: [[11], [31, 26, 40], [32], [31], [16]], 1: [[9], [33, 19, 15], [26], [11], [17]],
    2: [[10], [26, 15, 15], [29], [21], [17]], 3: [[10], [32, 20, 21], [29], [12], [16]],
    4: [[10], [25, 23, 27], [30], [12], [13]], 5: [[10], [28, 26, 27], [29], [18], [16]],
    6: [[17], [30, 30, 17], [50], [19], [15]]}
STATE = os.path.expanduser("~/xmplan-state.json")


def progress(d):
    done, rem = 0, 0
    first_open = None
    for u in range(7):
        a = d["done" if u == 0 else f"done{u + 1}"]
        for L, cnt in enumerate(LEVELS):
            for i in range(cnt):
                st = STEPS[u][L][i]
                if a[L] > i: done += st
                else:
                    rem += st
                    if first_open is None: first_open = (u + 1, NAMES[L])
    circles_done = sum(1 for u in range(7) for L, c in enumerate(LEVELS) for i in range(c) if (d["done" if u == 0 else f"done{u + 1}"])[L] > i)
    return done, rem, circles_done, first_open


def main():
    dry = "--dry" in sys.argv
    today = datetime.date.today()
    yday = today - datetime.timedelta(days=1)
    days_left = (DEADLINE - today).days + 1
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    tok = family.sign_in()
    fam, states = family.get_family(tok)
    out = {}
    print(f"Christmas course plan: {today:%a %b %d}. Deadline: end of Dec 23 ({days_left} day{'s' if days_left != 1 else ''} left including today).\n")
    for name, pid in LEARNERS.items():
        s = states.get(f"{pid}__xm")
        d = json.loads(s["data"])
        tm = d.get("time") or {}
        mins_total = sum(tm.values()) / 60
        done, rem, cd, nxt = progress(d)
        total = done + rem
        rate = mins_total / done if done else 0.25
        need = rem * rate
        y = tm.get(str(yday), 0) / 60
        t_today = tm.get(str(today), 0) / 60
        plan_y = (st.get(str(yday)) or {}).get(name)
        per = need / max(1, days_left)
        out[name] = {"target": round(per, 1), "target_margin": round(per * MARGIN, 1)}
        print(f"{name}")
        if plan_y:
            diff = y - plan_y["target"]
            verdict = "right on plan" if abs(diff) < 2 else (f"{abs(diff):.0f} min MORE than planned" if diff > 0 else f"{abs(diff):.0f} min LESS than planned")
            print(f"  Yesterday ({yday:%b %d}): {y:.0f} min; plan was {plan_y['target']:.0f} min (with margin {plan_y['target_margin']:.0f}) -> {verdict}")
        else:
            print(f"  Yesterday ({yday:%b %d}): {y:.0f} min (no plan saved for that day)")
        if t_today: print(f"  Already today: {t_today:.0f} min")
        print(f"  Progress: {cd}/49 circles, {100 * done / total:.0f}% of the work; next: unit {nxt[0]}, {nxt[1]}" if nxt else "  FINISHED all required circles")
        if nxt:
            print(f"  Left: about {need:.0f} min ({need / 60:.1f} h)")
            print(f"  Needs per day from today ({days_left} days): {per:.0f} min  (with a 20% margin: {per * MARGIN:.0f} min)")
        print()
    if not dry:
        st[str(today)] = out
        json.dump(st, open(STATE, "w"))
        print(f"(targets for {today} saved for tomorrow's comparison)")


if __name__ == "__main__":
    main()
