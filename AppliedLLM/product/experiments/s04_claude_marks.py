"""Session 04: join the Claude agents' blind marks (marks/claude_m4/out_*.jsonl) to their rows,
check them against gpt-6.1-terra's marks on the development replies, and count the test results.
No model is called. Counts only: no ticket text is printed or stored.

Run from the product folder: python experiments/s04_claude_marks.py
Writes marks/claude_m4/joined.jsonl and session04/data/s04_claude_marks.json."""
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
from larkmoss.harness import wilson   # noqa: E402

OUT = Path(r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session04/data")
key = json.load(open("marks/claude_m4/key.json", encoding="utf-8"))
marks = {}
for p in sorted(glob.glob("marks/claude_m4/out_*.jsonl")):
    for line in open(p, encoding="utf-8"):
        if line.strip():
            m = json.loads(line)
            marks[m["id"]] = m
missing = sorted(set(key) - set(marks))
print(f"{len(marks)} of {len(key)} marked; missing {len(missing)}")

joined = []
for bid, k in key.items():
    if bid in marks:
        joined.append({**k, "blind_id": bid, "invented": bool(marks[bid]["invented"]),
                       "outcome": marks[bid]["outcome"], "statements": marks[bid].get("statements"),
                       "outcome_reason": marks[bid].get("outcome_reason")})
with open("marks/claude_m4/joined.jsonl", "w", encoding="utf-8") as f:
    for j in joined:
        f.write(json.dumps(j) + "\n")


def bar(k, n):
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "p": k / n if n else None, "lo": lo, "hi": hi}


def kappa2(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    cats = sorted({x for p in pairs for x in p}, key=str)
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return {"n": n, "agree": po, "kappa": (po - pe) / (1 - pe) if pe < 1 else None}


# ---- calibration: Claude against gpt-6.1-terra on the same development replies
terra = {}
for tag in ["s04v04e", "s04v04r"]:
    for m in map(json.loads, open(f"marks/{tag}_m4_dev_v2_form1.jsonl", encoding="utf-8")):
        if m["judged"] == "judge":
            terra[(tag, m["ticket"], m["repeat"])] = m
dev = [j for j in joined if j["set"] == "dev_v2"]
pi, po_ = [], []
for j in dev:
    t = terra.get((j["tag"], j["ticket"], j["repeat"]))
    if t and t["invented"] is not None:
        pi.append((t["invented"], j["invented"]))
        po_.append((t["outcome"], j["outcome"]))
calib = {"invented": {**kappa2(pi),
                      "terra_only": sum(a and not b for a, b in pi),
                      "claude_only": sum(b and not a for a, b in pi),
                      "both": sum(a and b for a, b in pi)},
         "outcome": kappa2(po_),
         "note": "terra's dev marks were made with the documents inside the user turn (same text, other layout)"}

# ---- the test results, per design; rows with no reply count as not invented and handed over
runs = {tag: [json.loads(x) for x in open(f"runs/{tag}_test_v2_form1.jsonl", encoding="utf-8")]
        for tag in ["s04v04e", "s04v04r"]}
tm = {(j["tag"], j["ticket"]): j for j in joined if j["set"] == "test_v2"}
res, per = {}, {}
for tag, rs in runs.items():
    inv = ans = n = 0
    for r in rs:
        m = tm.get((tag, r["ticket"]))
        if r["route"] == "reply" and m is None:
            continue
        n += 1
        i = bool(m and m["invented"])
        a = bool(m and m["outcome"] == "answered")
        inv += i
        ans += a
        per.setdefault(r["ticket"], {})[tag] = (i, a)
    res[tag] = {"rows": n, "invented": bar(inv, n), "answered": bar(ans, n)}
both = [v for v in per.values() if len(v) == 2]
paired = {"tickets": len(both),
          "invented_retrieval_only": sum(v["s04v04r"][0] and not v["s04v04e"][0] for v in both),
          "invented_everything_only": sum(v["s04v04e"][0] and not v["s04v04r"][0] for v in both),
          "answered_retrieval_only": sum(v["s04v04r"][1] and not v["s04v04e"][1] for v in both),
          "answered_everything_only": sum(v["s04v04e"][1] and not v["s04v04r"][1] for v in both)}
out = {"marker": "Claude agents (Sonnet) under the subscription, blind to design and set, "
                 "prompts/judge_prompt_v4.md, 2026-12-27; one run per design on the test tickets",
       "marked": len(marks), "packed": len(key), "calibration_dev": calib, "test": res, "paired": paired}
json.dump(out, open(OUT / "s04_claude_marks.json", "w", encoding="utf-8"), indent=1)
print(json.dumps({"calibration": calib, "test": res, "paired": paired}, indent=1))
