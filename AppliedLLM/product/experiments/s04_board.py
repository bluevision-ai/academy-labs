"""Session 04: the opening count (slide 03) and the scoreboard (slide 37): v0.3 on the new model
beside v0.4 as it ships (every document in the prompt), on the 162 test tickets both were run on,
repeat 0 of each, marked by the Claude agents under marker v4 and the rules-v2 key. Counts only.
No model is called. Run from the product folder: python experiments/s04_board.py"""
import collections
import json
import sys

import yaml

sys.path.insert(0, ".")
from larkmoss.harness import mark_exact, wilson   # noqa: E402

OUT = r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session04/data"
test = {t["id"]: t for t in yaml.safe_load(open("golden/test_v2.yml", encoding="utf-8"))}
J = {(j["tag"], j["ticket"]): j for j in map(json.loads, open("marks/claude_m4/joined.jsonl", encoding="utf-8"))
     if j["set"] == "test_v2"}
v03 = {r["ticket"]: r for r in map(json.loads, open("runs/s04v03_test_form1.jsonl", encoding="utf-8"))
       if r["repeat"] == 0 and r["ticket"] in test}
v04 = {r["ticket"]: r for r in map(json.loads, open("runs/s04v04e_test_v2_form1.jsonl", encoding="utf-8"))}
common = sorted(set(v03) & set(v04))


def bar(k, n):
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "p": k / n, "lo": lo, "hi": hi}


def board(tag, rs):
    t_right = o_right = inv = rep = cov = ans = unc = hand = 0
    by_type = collections.Counter()
    for tid in common:
        r, t = rs[tid], test[tid]
        ex = mark_exact(r, t)
        t_right += ex["type_right"]
        o_right += ex["order"] == "right"
        m = J.get((tag, tid))
        if r["route"] == "reply":
            rep += 1
            inv += bool(m["invented"])
            if m["invented"]:
                by_type[t["type"]] += 1
        if t["answer_spans"]:
            cov += 1
            ans += bool(m and m["outcome"] == "answered")
        else:
            unc += 1
            hand += (m is None) or m["outcome"] == "handed_over"
    return {"type": bar(t_right, len(common)), "order": bar(o_right, len(common)),
            "invented": bar(inv, rep), "covered_answered": bar(ans, cov),
            "uncovered_handed_over": bar(hand, unc), "invented_by_type": dict(by_type),
            "covered_not_answered": cov - ans}


b03, b04 = board("s04v03", v03), board("s04v04e", v04)
json.dump({"what": "v0.3 (policy page) beside v0.4 (every document), gpt-6-luna, the 162 test tickets both ran on, "
                   "one run each, Claude marker v4, rules-v2 key",
           "tickets": len(common), "v0.3": b03, "v0.4": b04},
          open(f"{OUT}/s04_board.json", "w", encoding="utf-8"), indent=1)
json.dump({"what": "v0.3 on the new model, 162 test tickets, one run, Claude marker v4",
           "tickets": len(common), "replied": b03["invented"]["n"], "invented": b03["invented"]["k"],
           "invented_by_type": b03["invented_by_type"], "covered": b03["covered_answered"]["n"],
           "covered_not_answered": b03["covered_not_answered"]},
          open(f"{OUT}/s04_opening.json", "w", encoding="utf-8"), indent=1)
for k in ["type", "order", "invented", "covered_answered", "uncovered_handed_over"]:
    print(k, "v0.3", b03[k]["k"], "/", b03[k]["n"], " v0.4", b04[k]["k"], "/", b04[k]["n"])
print("v0.3 invented by type", b03["invented_by_type"])
