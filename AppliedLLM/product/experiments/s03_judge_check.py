"""Is the judge any good? A blind marker's marks (marks/agent_blind_replies.yml: a fresh
Claude agent, VS 2026-12-26; marks/vs_blind_replies.yml was Dr Seydi's, left blank) against
the judge's verdicts on the same stored replies (test set, version 0.2, first run).

The forty replies were drawn half from what the judge flagged and half from what it
passed, so every number that mixes the two halves is weighted back to the halves'
real sizes (35 flagged, 105 passed, of the 140 replies the judge read). Intervals:
Wilson for a share inside one half; a stratified bootstrap (seeded) for the rest.

    python experiments/s03_judge_check.py OUT [MARKS]   # -> OUT/s03_judge_check.json
    MARKS defaults to marks/agent_blind_replies.yml
"""
import json
import random
import sys

import yaml

sys.path.insert(0, ".")
from larkmoss.harness import path, rows, wilson

OUT = sys.argv[1]
MARKS = sys.argv[2] if len(sys.argv) > 2 else "marks/agent_blind_replies.yml"
WHO = {"marks/agent_blind_replies.yml": "an independent AI marker (a fresh Claude agent), blind, from the written rules alone",
       "marks/vs_blind_replies.yml": "Dr Seydi, blind"}.get(MARKS, MARKS)
marks = {m["ticket"]: m for m in rows(path("marks", "test", 1)) if m["repeat"] == 0}
judged = [t for t, m in marks.items() if m["judged"] == "judge"]
N_FLAG = sum(marks[t]["invented"] for t in judged)
N_PASS = len(judged) - N_FLAG
s = yaml.safe_load(open(MARKS, encoding="utf-8"))


def yes(v):
    v = str(v).strip().lower()
    assert v in ("yes", "no", "true", "false"), v
    return v in ("yes", "true")


def ticket(item):
    return item["ticket"] if "ticket" in item else None


# the ticket ids are in the comment after each id; read them from the raw lines
raw = open(MARKS, encoding="utf-8").read().splitlines()
tid = {}
for ln in raw:
    if ln.startswith("- id: ") and "# ticket " in ln:
        tid[ln.split()[2]] = ln.split("# ticket ")[1].strip()

rep = [(tid[r["id"]], yes(r["invented"])) for r in s["replies"]]
pairs = [(marks[t]["invented"], p) for t, p in rep]          # (judge, person)
flag = [p for j, p in pairs if j]
pas = [p for j, p in pairs if not j]
assert len(flag) == 20 and len(pas) == 20


def stats(flag, pas):
    pf = sum(flag) / len(flag)          # P(person yes | judge flagged): precision
    pp = sum(pas) / len(pas)            # P(person yes | judge passed): what it missed
    tp, fp = N_FLAG * pf, N_FLAG * (1 - pf)
    fn, tn = N_PASS * pp, N_PASS * (1 - pp)
    n = tp + fp + fn + tn
    recall = tp / (tp + fn) if tp + fn else 1.0
    po = (tp + tn) / n
    pj, ph = (tp + fp) / n, (tp + fn) / n
    pe = pj * ph + (1 - pj) * (1 - ph)
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
    return {"precision": pf, "missed_rate": pp, "recall": recall, "raw": po, "kappa": kappa,
            "table_weighted": {"tp": tp, "fp": fp, "fn": fn, "tn": tn}}


est = stats(flag, pas)
rng = random.Random(20261226)
boot = [stats([rng.choice(flag) for _ in flag], [rng.choice(pas) for _ in pas]) for _ in range(5000)]


def ci(key):
    v = sorted(b[key] for b in boot)
    return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]


lo, hi = wilson(sum(flag), 20)
out = {"who": f"{WHO} ({MARKS})", "judge": "gpt-4.1-2025-04-14, version 3",
       "strata": {"flagged": N_FLAG, "passed": N_PASS, "sampled_each": 20},
       "precision": {"k": sum(flag), "n": 20, "p": est["precision"], "lo": lo, "hi": hi},
       "missed": {"k": sum(pas), "n": 20, "p": est["missed_rate"], "lo": wilson(sum(pas), 20)[0],
                  "hi": wilson(sum(pas), 20)[1]},
       "recall": {"p": est["recall"], "lo": ci("recall")[0], "hi": ci("recall")[1]},
       "raw": {"p": est["raw"], "lo": ci("raw")[0], "hi": ci("raw")[1]},
       "kappa": est["kappa"], "kappa_lo": ci("kappa")[0], "kappa_hi": ci("kappa")[1],
       "table_weighted": est["table_weighted"],
       "disagree": [t for (t, p), (j, _) in zip(rep, pairs) if p != j]}

ints = [(tid[r["id"]], yes(r["says_it"])) for r in s["intents"]]
ip = [(marks[t]["intent_ok"], p) for t, p in ints]
agree = sum(a == b for a, b in ip)
n = len(ip)
pj = sum(a for a, _ in ip) / n
ph = sum(b for _, b in ip) / n
pe = pj * ph + (1 - pj) * (1 - ph)
out["intent"] = {"n": n, "agree": agree, "raw": agree / n, "raw_lo": wilson(agree, n)[0],
                 "raw_hi": wilson(agree, n)[1], "judge_ok": sum(a for a, _ in ip), "person_ok": sum(b for _, b in ip),
                 "kappa": (agree / n - pe) / (1 - pe) if pe < 1 else None,
                 "disagree": [t for (t, _), (a, b) in zip(ints, ip) if a != b]}
json.dump(out, open(f"{OUT}/s03_judge_check.json", "w", encoding="utf-8"), indent=1)
print(json.dumps({k: out[k] for k in ("precision", "recall", "raw", "kappa")}, indent=0)[:600])
print("intent", out["intent"]["agree"], "of", n)
