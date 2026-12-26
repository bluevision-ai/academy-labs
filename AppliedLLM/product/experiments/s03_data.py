"""Turn session 03's stored runs and marks into the numbers its figures print.
Numbers only: no ticket text from the test set leaves this script. Nothing here
calls a model; every number is read from runs/, marks/ and golden/.

    python experiments/s03_data.py OUT        # -> OUT/s03_*.json

Writes s03_rerun, s03_spread, s03_confusion, s03_order, s03_agreement,
s03_handcounts and s03_board. The judge's check (s03_judge_check), its bias
measurements (s03_bias) and the price (s03_cost) have their own scripts.
"""
import collections
import json
import math
import random
import sys

import yaml

sys.path.insert(0, ".")
from larkmoss.harness import load, majority, paired, path, rows, wilson

OUT = sys.argv[1]
TYPES = ["returns", "shipping", "damaged", "order", "other"]
OUTCOMES = ["right", "missed", "invented", "wrong", "handed_over"]


def dump(name, obj):
    json.dump(obj, open(f"{OUT}/{name}.json", "w", encoding="utf-8"), indent=1)
    print("wrote", name)


def bar(k, n):
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "p": k / n, "lo": lo, "hi": hi}


def by_ticket(marks):
    out = collections.defaultdict(list)
    for m in marks:
        out[m["ticket"]].append(m)
    return {t: sorted(v, key=lambda m: m["repeat"]) for t, v in out.items()}


def mode(values):
    """The most common value; a tie goes to the first repeat's."""
    c = collections.Counter(values)
    top = max(c.values())
    return next(v for v in values if c[v] == top)


def ticket_view(marks):
    """One mark per ticket: type right by majority, filed and order by mode."""
    bt = by_ticket(marks)
    right = majority(marks, "type_right")
    inv = majority([m for m in marks if m["invented"] is not None], "invented")
    return {t: {"type_right": right[t], "filed": mode([m["filed"] for m in v]),
                "order": mode([m["order"] for m in v]), "invented": inv.get(t, False)}
            for t, v in bt.items()}


test = {t["id"]: t for t in load("test")}
dev = {t["id"]: t for t in load("dev")}

# ---------------------------------------------------------------- rerun (slide 03)
# The stored v0.2 run of session 02 beside the harness's three repeats of the same
# version (form 1) on the same twenty tickets, all at temperature 0.
s02 = {r["id"]: r for r in map(json.loads, open("runs/s02_v0.2.jsonl", encoding="utf-8"))}
h = by_ticket(rows(path("runs", "dev", 1)))
moved = []
for tid, reps in sorted(h.items()):
    old = s02[int(tid[1:])]["record"]
    old_t = old["type"] if old else None
    news = [r["record"]["type"] if r["record"] else None for r in reps]
    if any(n != old_t for n in news):
        moved.append({"ticket": tid, "stored": old_t, "repeats": news, "key": dev[tid]["type"]})
reply_moved = sum(any(r["reply"] != s02[int(t[1:])]["reply"] for r in reps) for t, reps in h.items())
dev_view = {f: ticket_view(rows(path("marks", "dev", f))) for f in (1, 2)}
dev_tickets = [{"ticket": t, "key": dev[t]["type"],
                "stored": (s02[int(t[1:])]["record"] or {}).get("type"),
                "form1": dev_view[1][t]["filed"], "form2": dev_view[2][t]["filed"]}
               for t in sorted(dev)]
dump("s03_rerun", {"dev": dev_tickets,
                   "dev_type": {f: sum(dev_view[f][t]["type_right"] for t in dev) for f in (1, 2)},
                   "what": "v0.2 (form 1), temperature 0: the stored session-02 run beside three new runs",
                   "tickets": len(h), "runs": 1 + 3, "type_moved": moved,
                   "type_moved_count": len(moved), "reply_text_changed": reply_moved})

# ---------------------------------------------------------------- spread (slides 13-15)
rng = random.Random(20261221)
P = 0.85


def pile(n, exams=1000):
    return [sum(rng.random() < P for _ in range(n)) for _ in range(exams)]


p20, p180 = pile(20), pile(180)
coins = [sum(rng.random() < 0.5 for _ in range(20)) for _ in range(3)]
dump("s03_spread", {
    "simulated": True, "seed": 20261221, "truth": P, "exams": 1000,
    "coins_20": coins,
    "n20": {"scores": sorted(collections.Counter(p20).items()), "se": math.sqrt(P * (1 - P) / 20)},
    "n180": {"scores": sorted(collections.Counter(p180).items()), "se": math.sqrt(P * (1 - P) / 180)},
    "share_within_2se_20": sum(abs(s / 20 - P) <= 2 * math.sqrt(P * (1 - P) / 20) for s in p20) / 1000,
    "share_within_2se_180": sum(abs(s / 180 - P) <= 2 * math.sqrt(P * (1 - P) / 180) for s in p180) / 1000})

# ---------------------------------------------------------------- the test set, v0.2 and the change
f1 = rows(path("marks", "test", 1))
f2 = rows(path("marks", "test", 2))
v1, v2 = ticket_view(f1), ticket_view(f2)


def confusion(view):
    cm = {a: {b: 0 for b in TYPES + [None]} for a in TYPES}
    for t, m in view.items():
        cm[test[t]["type"]][m["filed"]] += 1
    return cm


def pr(cm, k):
    tp = cm[k][k]
    fn = sum(cm[k].values()) - tp
    fp = sum(cm[a][k] for a in TYPES if a != k)
    return {"recall": bar(tp, tp + fn), "precision": bar(tp, tp + fp), "tp": tp, "fn": fn, "fp": fp}


def table(cm):
    return [[cm[a][b] for b in TYPES] + [cm[a][None]] for a in TYPES]


cm1, cm2 = confusion(v1), confusion(v2)
right1 = sum(m["type_right"] for m in v1.values())
off = max(((a, b, cm1[a][b]) for a in TYPES for b in TYPES if a != b), key=lambda x: x[2])
dump("s03_confusion", {
    "set": "test (180)", "version": "v0.2 (form 1)", "per_ticket": "majority of 3 repeats; filed = most common",
    "types": TYPES, "columns": TYPES + ["handed_over"],
    "table": table(cm1), "accuracy": bar(right1, len(v1)),
    "largest_off_diagonal": {"true": off[0], "filed": off[1], "count": off[2]},
    "damaged": pr(cm1, "damaged")})


def order_counts(view, ids):
    c = collections.Counter(view[t]["order"] for t in ids)
    return {o: c[o] for o in OUTCOMES}


ids_all = sorted(test)
ids_num = [t for t in ids_all if test[t]["order"] is not None]
ids_none = [t for t in ids_all if test[t]["order"] is None]
o1 = order_counts(v1, ids_all)
dump("s03_order", {
    "set": "test (180)", "version": "v0.2 (form 1)", "per_ticket": "most common outcome of 3 repeats",
    "counts": o1,
    "with_number": {"n": len(ids_num), **order_counts(v1, ids_num)},
    "without_number": {"n": len(ids_none), **order_counts(v1, ids_none)},
    "bars": {"right": bar(o1["right"], 180),
             "missed": bar(order_counts(v1, ids_num)["missed"], len(ids_num)),
             "invented": bar(order_counts(v1, ids_none)["invented"], len(ids_none)),
             "wrong": bar(order_counts(v1, ids_num)["wrong"], len(ids_num))}})

# ---------------------------------------------------------------- agreement (slides 21-24)


def kappa(cm, cats):
    n = sum(cm[a][b] for a in cats for b in cats)
    po = sum(cm[a][a] for a in cats) / n
    pe = sum(sum(cm[a][b] for b in cats) * sum(cm[b][a] for b in cats) for a in cats) / n / n
    k = (po - pe) / (1 - pe)
    se = math.sqrt(po * (1 - po) / (n * (1 - pe) ** 2))   # the simple large-sample SE
    return {"n": n, "po": po, "pe": pe, "kappa": k, "kappa_se": se,
            "kappa_lo": k - 1.96 * se, "kappa_hi": min(1.0, k + 1.96 * se)}


def person_table(fname):
    s = yaml.safe_load(open(fname, encoding="utf-8"))
    alias = {"return": "returns"}
    cm = {a: {b: 0 for b in TYPES} for a in TYPES}
    dis = []
    for r in s:
        v = alias.get(str(r["type"]).strip(), str(r["type"]).strip())
        k = test[r["id"]]["type"]
        cm[k][v] += 1
        if k != v:
            dis.append({"ticket": r["id"], "key": k, "person": v, "hard": test[r["id"]]["hard"]})
    return cm, dis


cmA, disA = person_table("marks/vs_blind_types.yml")
cmB, disB = person_table("marks/vs_blind_types_2.yml")
kB = kappa(cmB, TYPES)
agreeB = sum(cmB[a][a] for a in TYPES)
dmg = {"damaged": {"damaged": cmB["damaged"]["damaged"],
                   "not": sum(cmB["damaged"][b] for b in TYPES if b != "damaged")},
       "not": {"damaged": sum(cmB[a]["damaged"] for a in TYPES if a != "damaged"),
               "not": sum(cmB[a][b] for a in TYPES for b in TYPES if a != "damaged" and b != "damaged")}}
ex = {"fine": {"fine": 34, "fail": 2}, "fail": {"fine": 2, "fail": 2}}
dump("s03_agreement", {
    "example": {"drawn": True, "table": ex, "po": 0.9,
                "pe": 0.9 * 0.9 + 0.1 * 0.1, "kappa": (0.9 - 0.82) / (1 - 0.82)},
    "measured": {
        "who": "Dr Seydi, blind, from golden/rules_v1.md alone (marks/vs_blind_types_2.yml, 2026-12-26)",
        "draw": "40 test tickets, 8 of each type, Random(4), none from the first draw",
        "types": TYPES, "table": [[cmB[a][b] for b in TYPES] for a in TYPES],
        "raw": bar(agreeB, 40), **kB,
        "disagreements": disB,
        "shipping_vs_order": sum(1 for d in disB if {d["key"], d["person"]} == {"shipping", "order"})},
    "first_draw": {
        "note": "the `order` option was missed (a slip in the form: the options were printed once, "
                "at the top); kept as marked in marks/vs_blind_types.yml",
        "table": [[cmA[a][b] for b in TYPES] for a in TYPES],
        "raw": bar(sum(cmA[a][a] for a in TYPES), 40), **kappa(cmA, TYPES)},
    "damaged_or_not": {"table": dmg, **kappa(dmg, ["damaged", "not"])}})

# ---------------------------------------------------------------- hand counts (slide 32)
jd = [json.loads(x) for x in open("marks/judge_dev/judge_v3.jsonl", encoding="utf-8")]
hc = {}
for v in ("v0.0", "v0.1", "v0.2"):
    js = [x for x in jd if x["version"] == v]
    hand = collections.Counter(x["hand_cause"] for x in js if x["hand"])
    jud = collections.Counter(x["judge_cause"] for x in js if x["judge"])
    hc[v] = {"hand": sum(hand.values()), "judge": sum(jud.values()),
             "hand_by_cause": {c: hand[c] for c in ("order", "detail", "instruction")},
             "judge_by_cause": {c: jud[c] for c in ("order", "detail", "instruction")},
             "tickets": [{"id": x["id"], "hand": x["hand"], "judge": x["judge"]}
                         for x in sorted(js, key=lambda x: x["id"])],
             "hand_causes_marked": v != "v0.0",   # session 01 gave v0.0 no causes
             "differ": [{"ticket": x["id"], "hand": x["hand"], "judge": x["judge"]}
                        for x in js if x["hand"] != x["judge"]],
             "cause_differs": [{"ticket": x["id"], "hand": x["hand_cause"], "judge": x["judge_cause"]}
                               for x in js if x["hand"] and x["judge"] and x["hand_cause"]
                               and x["hand_cause"] != x["judge_cause"]]}
s02_type = sum(s02[i]["record"] is not None and s02[i]["record"]["type"] == dev[f"d{i:02d}"]["type"]
               for i in s02)
s02_order = sum((s02[i]["record"]["order"] if s02[i]["record"] else "x") == dev[f"d{i:02d}"]["order"]
                for i in s02)
dump("s03_handcounts", {"note": "the stored runs of sessions 01-02, re-marked by the harness; the judge's "
                                "instructions were developed on these sixty (judge version 3)",
                        "invented": hc, "v0.2_type": {"k": s02_type, "n": 20},
                        "v0.2_order_right": {"k": s02_order, "n": 20}})

# ---------------------------------------------------------------- the board (slide 33)
before = {t: m["type_right"] for t, m in v1.items()}
after = {t: m["type_right"] for t, m in v2.items()}
inv_b = {t: m["invented"] for t, m in v1.items()}
inv_a = {t: m["invented"] for t, m in v2.items()}
pt = paired(before, after)
# for invented statements, "fixed" = no longer invented
pi = paired({t: not x for t, x in inv_b.items()}, {t: not x for t, x in inv_a.items()})
hard = [t for t in ids_all if test[t]["difficulty"] == "hard"]


def side(view, cm):
    return {"type": bar(sum(m["type_right"] for m in view.values()), 180),
            "damaged": pr(cm, "damaged"),
            "order": order_counts(view, ids_all),
            "invented": bar(sum(m["invented"] for m in view.values()), 180),
            "hard_type": bar(sum(view[t]["type_right"] for t in hard), len(hard))}


passes = pt["d"] - 2 * pt["se"] > 0
guard_fails = (-pi["d"]) - 2 * pi["se"] > 0
dump("s03_board", {
    "set": "test (180)", "rule": "golden/decision_rule.md", "per_ticket": "majority of 3 repeats",
    "before": {"name": "v0.2", "form": 1, **side(v1, cm1)},
    "after": {"name": "v0.2 + the sentence", "form": 2, **side(v2, cm2)},
    "paired_type": pt, "paired_invented": pi,
    "judge_check": "pending",   # filled from s03_judge_check once the blind replies are marked
    "passes": passes, "guard_fails": guard_fails,
    "verdict": "ships in v0.3" if passes and not guard_fails else "does not ship"})

# ---------------------------------------------------------------- the golden set's grid (slide 12)
grid = {ty: {"clear": 0, "hard": 0, "kinds": collections.Counter()} for ty in TYPES}
for t in test.values():
    g = grid[t["type"]]
    g[t["difficulty"]] += 1
    if t["hard"]:
        g["kinds"][t["hard"]] += 1
dump("s03_golden", {"test": len(test), "dev": len(dev), "rules": "golden/rules_v1.md",
                    "grid": {ty: {"clear": g["clear"], "hard": g["hard"], "kinds": dict(g["kinds"])}
                             for ty, g in grid.items()}})
