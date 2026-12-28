"""The harness, version 0.3: produce, then mark.

Producing runs one version of the assistant over a set of tickets, three times,
and stores every output with the versions it was made with. Marking reads only
what was stored: a new judge or a new measure never re-runs the assistant.

    python -m larkmoss.harness run  dev|test FORM      # produce (resumes)
    python -m larkmoss.harness mark dev|test FORM      # exact marks + judge
    python -m larkmoss.harness run|mark4 dev_v2|tune_v2|test_v2 FORM TAG   # session 04
"""
import glob
import json
import math
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import yaml

import run as product                     # the assistant's own loop
from larkmoss import client, judge as J
from larkmoss.record import form

RULES_VERSION = 1


def load(name):
    """A golden set: 'dev' or 'test'."""
    return yaml.safe_load(open(f"golden/{name}.yml",
                               encoding="utf-8"))


# Which version each tag is (session 04): what the shop knows (run.py KNOWLEDGE).
KNOWS = {"h03": "none", "s04v03": "none", "s04v04e": "everything", "s04v04r": "retrieval"}


def path(kind, name, f, tag="h03"):
    """h03: session 03's runs (gpt-4.1-mini); s04v03: version 0.3 again
    on the model the product now uses (config.yml)."""
    return f"{kind}/{tag}_{name}_form{f}.jsonl"


def produce(ticket, f, repeat, knowledge="none"):
    """One ticket through one version: the stored row."""
    client.local.log = []
    client.local.fetched = None
    record, calls = product.checked_record(ticket["text"],
                                           form(f))
    route, reply = product.route(record, ticket["text"], knowledge)
    return {"ticket": ticket["id"], "repeat": repeat,
            "record": record.model_dump() if record else None,
            "record_calls": calls, "route": route,
            "reply": reply, "model": product.model,
            "schema_version": f,
            "rules_version": ticket["rules_version"],
            "knowledge": knowledge, "fetched": client.local.fetched,
            "calls": client.local.log}


# ---------------------------------------------------------------- the price
# Read from https://developers.openai.com/api/docs/pricing on 2026-12-27, Standard tier,
# short context, dollars per 1M tokens: input, cached input, output.
PRICES = {"gpt-6-luna": (0.10, 0.01, 0.50), "gpt-6.1-terra": (1.00, 0.05, 5.00)}
PRICES_READ = "2026-12-27, developers.openai.com/api/docs/pricing"
# Marker v4 per row, measured 2026-12-27 after the documents moved into the instruction
# (judge 10,091 of ~10,240 tokens cached; intent ~190 in / 35 out; 74% of rows judged).
# Marks logged before that change cached almost nothing, so they are not used to price.
MARK4_EST = (0.0013, 0.0085)


def dollars(calls):
    total = 0.0
    for c in calls:
        key = next(m for m in PRICES if c["model"].startswith(m))
        i, ci, o = PRICES[key]
        total += ((c["in"] - c["cached"]) * i + c["cached"] * ci + c["out"] * o) / 1e6
    return total


def per_row(calls_by_row):
    """Measured dollars per stored row, as cached and as if nothing were cached."""
    rs = [r for r in calls_by_row if r]
    if not rs:
        return None
    nocache = [[{**c, "cached": 0} for c in r] for r in rs]
    return (sum(dollars(r) for r in rs) / len(rs), sum(dollars(r) for r in nocache) / len(rs))


def gate(what, n, estimate, yes):
    """Say the price before a paid run; go on only when confirmed."""
    if estimate is None:
        print(f"{what}: {n} rows; no measured rows yet to price them from.")
    else:
        lo, hi = estimate
        print(f"{what}: {n} rows, about ${n * lo:.2f} with caching as measured, "
              f"${n * hi:.2f} if nothing were cached (prices read {PRICES_READ}).")
    if n and not yes:
        print("Not run. Add --yes to run it.")
        raise SystemExit(0)
    return None if estimate is None else n * estimate[0]


def spend_guard(spent, ceiling, pool):
    """Stop when the run passes 1.5 x its cached estimate: something is not as measured."""
    if ceiling is not None and spent > max(ceiling * 1.5, 0.05):
        pool.shutdown(wait=False, cancel_futures=True)
        print(f"STOPPED: ${spent:.2f} spent, past the estimate of ${ceiling:.2f}. Ask before going on.")
        return True
    return False


def run(name, f, repeats=3, workers=8, tag="h03", yes=False):
    """Produce: every ticket, three times; every row stored."""
    out = path("runs", name, f, tag)
    done = set()
    if os.path.exists(out):
        done = {(r["ticket"], r["repeat"]) for r in rows(out)}
    jobs = [(t, k) for t in load(name) for k in range(repeats)
            if (t["id"], k) not in done]
    measured = [r["calls"] for p in glob.glob(f"runs/{tag}_*_form{f}.jsonl") for r in rows(p)]
    ceiling = gate(f"run {tag} {name}", len(jobs), per_row(measured), yes)
    spent = 0.0
    with ThreadPoolExecutor(workers) as pool, \
            open(out, "a", encoding="utf-8") as store:
        for row in pool.map(lambda j: produce(j[0], f, j[1], KNOWS[tag]), jobs):
            store.write(json.dumps(row) + "\n")
            store.flush()
            spent += dollars(row["calls"])
            if spend_guard(spent, ceiling, pool):
                break
    print(f"spent ${spent:.4f} on {tag} {name}")
    return rows(out)


def rows(p):
    return [json.loads(x) for x in open(p, encoding="utf-8")]


# ---------------------------------------------------------------- marking

def order_outcome(label, row):
    """The order number's four outcomes (no record: handed over)."""
    if row["record"] is None:
        return "handed_over"
    got = row["record"]["order"]
    if got == label:
        return "right"
    if label is None:
        return "invented"          # a number where the email had none
    if got is None:
        return "missed"            # none where the email had one
    return "wrong"                 # someone else's order


def mark_exact(row, ticket):
    """Type and order number: there is an answer written down."""
    rec = row["record"]
    return {"type_right": rec is not None
                          and rec["type"] == ticket["type"],
            "filed": rec["type"] if rec else None,
            "order": order_outcome(ticket["order"], row)}


def mark(name, f, workers=8, tag="h03", out_tag=None, v4=False, yes=False):
    """Mark what was stored: exact marks, then the judge."""
    tickets = {t["id"]: t for t in load(name)}
    out = path("marks", name, f, out_tag or tag)
    done = set()
    if os.path.exists(out):
        done = {(m["ticket"], m["repeat"]) for m in rows(out)}
    todo = [r for r in rows(path("runs", name, f, tag))
            if (r["ticket"], r["repeat"]) not in done]

    measured = [m["calls"] for p in glob.glob("marks/*_m4_*.jsonl") for m in rows(p) if "calls" in m]
    ceiling = gate(f"mark {out_tag or tag} {name}", len(todo),
                   MARK4_EST if v4 else per_row(measured), yes)
    spent = 0.0

    def one(row):
        t = tickets[row["ticket"]]
        client.local.log = []
        m = {"ticket": row["ticket"], "repeat": row["repeat"],
             "schema_version": row["schema_version"],
             "rules_version": row["rules_version"],
             **mark_exact(row, t), **(J.mark4(row, t) if v4 else J.mark(row, t))}
        m["calls"] = client.local.log
        return m

    with ThreadPoolExecutor(workers) as pool, \
            open(out, "a", encoding="utf-8") as store:
        for m in pool.map(one, todo):
            store.write(json.dumps(m) + "\n")
            store.flush()
            spent += dollars(m["calls"])
            if spend_guard(spent, ceiling, pool):
                break
    print(f"spent ${spent:.4f} marking {out_tag or tag} {name}")
    return rows(out)


# ---------------------------------------------------------------- the numbers

def wilson(k, n, z=1.96):
    """The Wilson interval for k right out of n (k may be a mean)."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = (z / (1 + z * z / n)) * math.sqrt(p * (1 - p) / n
                                          + z * z / (4 * n * n))
    return (max(0.0, c - h), min(1.0, c + h))


def paired(before, after):
    """Fixed and broken between two versions on the same tickets,
    and the difference with its standard error."""
    ids = sorted(before)
    f = sum(after[i] and not before[i] for i in ids)
    b = sum(before[i] and not after[i] for i in ids)
    n = len(ids)
    d = (f - b) / n
    se = math.sqrt(max(f + b - (f - b) ** 2 / n, 0)) / n
    return {"fixed": f, "broken": b, "n": n, "d": d, "se": se}


def majority(marks, key):
    """Each ticket's mark: the majority of its repeats."""
    by = {}
    for m in marks:
        by.setdefault(m["ticket"], []).append(bool(m[key]))
    return {t: sum(v) * 2 > len(v) for t, v in by.items()}


if __name__ == "__main__":
    yes = "--yes" in sys.argv               # without it: the price, and nothing run
    reps = [int(a.split("=")[1]) for a in sys.argv if a.startswith("--repeats=")]
    args = [a for a in sys.argv[1:] if a != "--yes" and not a.startswith("--repeats=")]
    what, name, f = args[0], args[1], int(args[2])
    tag = args[3] if len(args) > 3 else "h03"
    if what == "run":
        rs = run(name, f, repeats=reps[0] if reps else 3, tag=tag, yes=yes)
    elif what == "mark4":                 # marker v4, rules v2 (session 04)
        rs = mark(name, f, tag=tag, out_tag=tag + "_m4", v4=True, yes=yes)
    else:
        rs = mark(name, f, tag=tag, yes=yes)
    print(what, name, f, len(rs), "rows")
