"""Session 04: Dr Seydi's forty blind labels under rules version 2 against the key
(golden/test_v2.yml), beside session 03's forty under rules version 1.
Nothing here calls a model. Ticket text is not stored: ids, key and label only.

Run from the product folder: python experiments/s04_agreement.py
Writes session04/data/s04_agreement.json."""
import json
import math
import sys
from pathlib import Path

import yaml

sys.path.insert(0, ".")
from larkmoss.harness import wilson   # noqa: E402

TYPES = ["returns", "shipping", "damaged", "order", "other"]
OUT = Path(r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session04/data")
S03 = Path(r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session03/data/s03_agreement.json")
key = {t["id"]: t for t in yaml.safe_load(open("golden/test_v2.yml", encoding="utf-8"))}
form = yaml.safe_load(open("marks/vs_blind_types_v2.yml", encoding="utf-8"))


def kappa(cm, cats):
    n = sum(cm[a][b] for a in cats for b in cats)
    po = sum(cm[a][a] for a in cats) / n
    pe = sum(sum(cm[a][b] for b in cats) * sum(cm[b][a] for b in cats) for a in cats) / n / n
    k = (po - pe) / (1 - pe)
    se = math.sqrt(po * (1 - po) / (n * (1 - pe) ** 2))   # same simple SE as session 03
    return {"n": n, "po": po, "pe": pe, "kappa": k, "kappa_se": se,
            "kappa_lo": k - 1.96 * se, "kappa_hi": min(1.0, k + 1.96 * se)}


def bar(k, n):
    lo, hi = wilson(k, n)
    return {"k": k, "n": n, "p": k / n, "lo": lo, "hi": hi}


assert len(form) == 40 and len({r["id"] for r in form}) == 40
cm = {a: {b: 0 for b in TYPES} for a in TYPES}
dis = []
for r in form:
    v = str(r["type"]).strip().lower()
    v = {"return": "returns"}.get(v, v)
    assert v in TYPES, (r["id"], v)
    k = key[r["id"]]["type"]
    cm[k][v] += 1
    if k != v:
        dis.append({"ticket": r["id"], "key": k, "person": v})

# Which rule decides each disagreement, read 2026-12-27 against rules_v2.md Rules 1-2 as the form
# asked (2.1-2.6). The key stays as frozen: in each case the key follows a rule's own words.
READ = {
    "t089": "Rule 1 shipping: when we deliver, the same answer for everyone (a delivery time slot)",
    "t085": "Rule 1 order: 'changing its address' is listed under order",
    "t068": "Rule 1 shipping: what delivery costs",
    "t155": "Rule 2.1: dispatch days answer it for everyone, even with an order number (the rule's own example)",
    "t168": "Rule 1 shipping: when we deliver (next-day delivery)",
    "t141": "Rule 2.3: faulty goods that are not plants are returns",
    "t118": "Rule 1 order: 'a tracking problem' is listed under order",
    "t132": "Rule 1 returns: an exchange of an item that has arrived; Rule 2.1, the swap rule is the same for everyone",
}
for d in dis:
    d["rule"] = READ[d["ticket"]]
pairs = {}
for d in dis:
    p = " vs ".join(sorted([d["key"], d["person"]]))
    pairs[p] = pairs.get(p, 0) + 1
agree = sum(cm[a][a] for a in TYPES)
before = json.load(open(S03, encoding="utf-8"))["measured"]
out = {
    "after": {
        "who": "Dr Seydi, blind, from golden/rules_v2.md Rules 1-2 (marks/vs_blind_types_v2.yml, 2026-12-27)",
        "draw": "40 test tickets, 8 of each type by the key, shuffled; none from session 03's draws",
        "form_note": "the form was made before rules 2.7-2.9 were added (2026-12-26) and asked for Rules 1-2 "
                     "as they stood; see `rules_2_7_to_2_9`",
        "types": TYPES, "table": [[cm[a][b] for b in TYPES] for a in TYPES],
        "raw": bar(agree, 40), **kappa(cm, TYPES),
        "disagreements": dis,
        "pairs": pairs,
        "shipping_vs_order": sum(1 for d in dis if {d["key"], d["person"]} == {"shipping", "order"}),
        "rules_2_7_to_2_9": "none of the disagreements falls under them (no guarantee claim, no "
                            "seven-day case, no clash of two rules)",
        "key_changed": False},
    "before": {"who": before["who"], "table": before["table"], "raw": before["raw"],
               "kappa": before["kappa"], "kappa_lo": before["kappa_lo"], "kappa_hi": before["kappa_hi"],
               "shipping_vs_order": before["shipping_vs_order"]},
}
json.dump(out, open(OUT / "s04_agreement.json", "w", encoding="utf-8"), indent=1)
print(f"after: {agree}/40, kappa {out['after']['kappa']:.3f} "
      f"[{out['after']['kappa_lo']:.3f}, {out['after']['kappa_hi']:.3f}]; "
      f"before: {before['raw']['k']}/40, kappa {before['kappa']:.3f}")
print("shipping vs order:", out["after"]["shipping_vs_order"], "(before", before["shipping_vs_order"], ")")
for d in dis:
    print(d)
