"""90s scenario model for Rook Dispatch 4.2.

Scoring rules copied from dispatch-routing: start 0.5, taken +0.08,
turned down or missed -0.12, clamp to [0, 1]. Rank score uses 4.2 weights.
"""
import json, sys
from datetime import datetime, timedelta
from collections import defaultdict

D = json.load(open(sys.argv[1]))
RELEASE = datetime(2026, 8, 12)
START = datetime(2026, 6, 29)
FOUR = ["Farlight", "The Undertow", "Vesper", "Meteor Mite"]

pings = []
for p in D["pings"]:
    pings.append(dict(c=int(p["callout_number"]), r=p["responder"], t=datetime.fromisoformat(p["sent_at"]),
                      o={"taken": "t", "turned down": "d", "missed": "m"}[p["outcome"]], area=p["area"]))
pings.sort(key=lambda x: (x["t"], x["c"]))
for i, p in enumerate(pings):
    p["i"] = i
names = sorted({r["name"] for r in D["responders"]})
home = {r["name"]: r["area"] for r in D["responders"]}
est = {(t["responder"], t["area"]): int(t["est"]) for t in D["travel"]}
areas = sorted({t["area"] for t in D["travel"]})

def stats(ps):
    s = defaultdict(lambda: dict(n=0, t=0, d=0, m=0))
    for p in ps:
        s[p["r"]]["n"] += 1; s[p["r"]][p["o"]] += 1
    return s

pre = [p for p in pings if p["t"] < RELEASE]
post = [p for p in pings if p["t"] >= RELEASE]
S0, S1 = stats(pre), stats(post)

def pick_even(items, k):
    """Pick k items spread evenly through the list (deterministic)."""
    if k <= 0: return []
    n = len(items); k = min(k, n)
    return [items[int((j + 0.5) * n / k)] for j in range(k)]

def take_share(r):
    a = S0[r]["t"] + S0[r]["d"]
    return S0[r]["t"] / a if a else 0.8

def scenario_90s(share):
    """Recover `share` of each responder's post-release misses above their own pre-4.2 miss rate."""
    out = {p["i"]: dict(p) for p in pings}
    for r in names:
        mine = [p for p in post if p["r"] == r and p["o"] == "m"]
        base = S0[r]["m"] / S0[r]["n"] if S0[r]["n"] else 0
        excess = max(0, len(mine) - round(base * S1[r]["n"]))
        acc = 0.0
        for p in pick_even(mine, round(share * excess)):
            acc += take_share(r)
            if acc >= 1:
                acc -= 1; out[p["i"]]["o"] = "t"
            else:
                out[p["i"]]["o"] = "d"
    # once someone takes a callout, nobody later in that callout is pinged
    res, closed = [], set()
    for p in sorted(out.values(), key=lambda x: (x["t"], x["c"])):
        if p["c"] in closed: continue
        res.append(p)
        if p["o"] == "t": closed.add(p["c"])
    return res

def scenario_60s_early():
    """Reverse: apply each responder's post-4.2 excess miss rate to pre-4.2 answered pings."""
    out = {p["i"]: dict(p) for p in pings}
    for r in names:
        if not S1[r]["n"] or not S0[r]["n"]: continue
        extra = max(0.0, S1[r]["m"] / S1[r]["n"] - S0[r]["m"] / S0[r]["n"])
        answered = [p for p in pre if p["r"] == r and p["o"] != "m"]
        for p in pick_even(answered, round(extra * S0[r]["n"])):
            out[p["i"]]["o"] = "m"
    return sorted(out.values(), key=lambda x: (x["t"], x["c"]))

def replay(ps, reset_at_release=False):
    sc = {r: 0.5 for r in names}
    series = {r: [] for r in names}
    done = False
    for p in ps:
        if reset_at_release and not done and p["t"] >= RELEASE:
            sc = {r: 0.5 for r in names}; done = True
        v = sc[p["r"]] + (0.08 if p["o"] == "t" else -0.12)
        sc[p["r"]] = max(0.0, min(1.0, v))
        series[p["r"]].append((p["t"].strftime("%Y-%m-%d"), round(sc[p["r"]], 3)))
    return sc, series

def daily(series, r):
    """Score at the end of each day, carried forward."""
    last, out, d = 0.5, [], START
    by = dict()
    for day, v in series[r]: by[day] = v
    end = datetime(2026, 9, 7)
    while d < end:
        k = d.strftime("%Y-%m-%d")
        if k in by: last = by[k]
        out.append(last); d += timedelta(days=1)
    return out

def weekly(ps):
    wk = defaultdict(lambda: dict(n=0, t=0, m=0, callouts=set(), covered=set()))
    for p in ps:
        w = (p["t"] - START).days // 7
        x = wk[w]; x["n"] += 1; x["callouts"].add(p["c"])
        if p["o"] == "t": x["t"] += 1; x["covered"].add(p["c"])
        if p["o"] == "m": x["m"] += 1
    rows = []
    for w in sorted(wk):
        x = wk[w]
        rows.append(dict(week=(START + timedelta(days=7 * w)).strftime("%d %b"), pings=x["n"],
                         missed=round(100 * x["m"] / x["n"], 1), accepted=round(100 * x["t"] / x["n"], 1),
                         uncovered=len(x["callouts"] - x["covered"]), callouts=len(x["callouts"])))
    return rows

def one_miss_stops(ps):
    by = defaultdict(list)
    for p in ps: by[p["c"]].append(p)
    return sum(1 for c, l in by.items() if l[0]["t"] >= RELEASE and len(l) == 1 and l[0]["o"] == "m")

def uncovered_post(ps):
    by = defaultdict(list)
    for p in ps: by[p["c"]].append(p)
    return sum(1 for c, l in by.items() if l[0]["t"] >= RELEASE and not any(x["o"] == "t" for x in l))

def ranks(scores):
    """Home-area rank (1 = pinged first) under 4.2 weights, capability treated as a full match."""
    out = {}
    for r in FOUR:
        a = home[r]
        def s(n):
            m = est[(n, a)]
            prox = 0.0 if m >= 45 else 1 - m / 45
            return 0.60 * prox + 0.25 * scores[n] + 0.15
        order = sorted(names, key=lambda n: -s(n))
        out[r] = order.index(r) + 1
    return out

def post_stats(ps, r):
    mine = [p for p in ps if p["r"] == r and p["t"] >= RELEASE]
    return dict(pinged=len(mine), taken=sum(p["o"] == "t" for p in mine), missed=sum(p["o"] == "m" for p in mine))

SC = {"actual": [p for p in pings], "90s_30": scenario_90s(0.3), "90s_60": scenario_90s(0.6),
      "90s_100": scenario_90s(1.0), "60s_from_29jun": scenario_60s_early()}
result = dict(scenarios={}, baseline={})
for name, ps in SC.items():
    sc_carry, ser_carry = replay(ps)
    sc_reset, ser_reset = replay(ps, reset_at_release=True)
    pre_min = {r: min([v for d, v in ser_carry[r] if d < "2026-08-12"] or [0.5]) for r in names}
    result["scenarios"][name] = dict(
        weekly=weekly(ps),
        uncovered_post=uncovered_post(ps), one_miss_stops=one_miss_stops(ps),
        post_pings=sum(1 for p in ps if p["t"] >= RELEASE),
        post_missed=sum(1 for p in ps if p["t"] >= RELEASE and p["o"] == "m"),
        post_taken=sum(1 for p in ps if p["t"] >= RELEASE and p["o"] == "t"),
        end_scores_carry={r: round(sc_carry[r], 2) for r in names},
        end_scores_reset={r: round(sc_reset[r], 2) for r in names},
        pre_min={r: round(v, 2) for r, v in pre_min.items()},
        four_daily_carry={r: daily(ser_carry, r) for r in FOUR},
        four_daily_reset={r: daily(ser_reset, r) for r in FOUR},
        four_rank_carry=ranks(sc_carry), four_rank_reset=ranks(sc_reset),
        four_post={r: post_stats(ps, r) for r in FOUR})
result["baseline"] = {r: dict(pre_n=S0[r]["n"], pre_m=S0[r]["m"], post_n=S1[r]["n"], post_m=S1[r]["m"],
                              take_share=round(take_share(r), 2)) for r in names}
json.dump(result, open(sys.argv[2], "w"))
