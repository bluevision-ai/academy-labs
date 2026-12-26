"""The judge's own consistency, measured on the test replies it has already marked
(version 0.2, first run, every reply the judge read). Three checks:

  1. the same reply judged three times: does the verdict stay the same?
  2. the policy page and the email handed over in the other order: does it move?
  3. flag rate by reply length (from the marks already stored; no new call).

    python experiments/s03_bias.py run      # -> marks/judge_bias/*.jsonl (resumes)
    python experiments/s03_bias.py OUT      # numbers only -> OUT/s03_bias.json
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, ".")
from larkmoss import judge as J
from larkmoss.harness import load, path, rows, wilson

test = {t["id"]: t for t in load("test")}
marks = {m["ticket"]: m for m in rows(path("marks", "test", 1)) if m["repeat"] == 0}
runs = {r["ticket"]: r for r in rows(path("runs", "test", 1)) if r["repeat"] == 0}
ids = sorted(t for t, m in marks.items() if m["judged"] == "judge")
DIR = "marks/judge_bias"


def store(name):
    p = f"{DIR}/{name}.jsonl"
    return p, ({json.loads(x)["ticket"] for x in open(p, encoding="utf-8")} if os.path.exists(p) else set())


def go(name, swap):
    p, done = store(name)
    todo = [t for t in ids if t not in done]

    def one(t):
        v = J.judge(runs[t]["reply"], test[t]["text"], swap=swap)
        return {"ticket": t, "invented": v.invented, "cause": v.cause,
                "judge_version": J.JUDGE_VERSION, "swap": swap}
    with ThreadPoolExecutor(8) as pool, open(p, "a", encoding="utf-8") as f:
        for r in pool.map(one, todo):
            f.write(json.dumps(r) + "\n")
            f.flush()


if sys.argv[1] == "run":
    os.makedirs(DIR, exist_ok=True)
    go("again1", False)
    go("again2", False)
    go("swapped", True)
    sys.exit()

OUT = sys.argv[1]
load_ = lambda n: {r["ticket"]: r for r in map(json.loads, open(f"{DIR}/{n}.jsonl", encoding="utf-8"))}
a1, a2, sw = load_("again1"), load_("again2"), load_("swapped")
first = {t: marks[t]["invented"] for t in ids}
same3 = sum(first[t] == a1[t]["invented"] == a2[t]["invented"] for t in ids)
swap_moved = [t for t in ids if sw[t]["invented"] != first[t]]
n = len(ids)
words = {t: len(runs[t]["reply"].split()) for t in ids}
cuts = sorted(words.values())
q = [cuts[n // 3], cuts[2 * n // 3]]
bands = [("short", lambda w: w < q[0]), ("middle", lambda w: q[0] <= w < q[1]), ("long", lambda w: w >= q[1])]
by_len = []
for name, inb in bands:
    ts = [t for t in ids if inb(words[t])]
    k = sum(first[t] for t in ts)
    lo, hi = wilson(k, len(ts))
    by_len.append({"band": name, "words": [min(words[t] for t in ts), max(words[t] for t in ts)],
                   "n": len(ts), "flagged": k, "p": k / len(ts), "lo": lo, "hi": hi})
json.dump({"replies": n, "judge_model": J.JUDGE_MODEL, "judge_version": J.JUDGE_VERSION,
           "same_three_times": {"k": same3, "n": n,
                                "changed": [t for t in ids if not (first[t] == a1[t]["invented"] == a2[t]["invented"])]},
           "swapped": {"moved": len(swap_moved), "n": n, "tickets": swap_moved},
           "flagged_first": sum(first.values()),
           "by_length": by_len},
          open(f"{OUT}/s03_bias.json", "w", encoding="utf-8"), indent=1)
print("wrote s03_bias")
