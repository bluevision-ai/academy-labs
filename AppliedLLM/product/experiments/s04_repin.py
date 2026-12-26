"""Session 04, order of work step 1: what moved when the model changed.

Version 0.3 as built (gpt-4.1-mini-2025-04-14, stored in session 03: runs/h03_*)
against version 0.3 on the model the product now uses (gpt-6-luna: runs/s04v03_*),
on the same tickets, both marked by the same marker (judge v3 on gpt-6.1-terra:
marks/h03terra_* and marks/s04v03_*), rules version 1. Test set: counts only.
Writes courses/AppliedLLM/session04/data/s04_repin.json in the engine.
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
from larkmoss.harness import rows, majority, paired, wilson

OUT = Path("../../../academy-engine/courses/AppliedLLM/session04/data")


def summary(s, tag, mtag):
    r = rows(f"runs/{tag}_{s}_form1.jsonl")
    m = rows(f"marks/{mtag}_{s}_form1.jsonl")
    typ = majority(m, "type_right")
    inv = majority(m, "invented")
    orr = majority([{**x, "ok": x["order"] == "right"} for x in m], "ok")
    n = len(typ)
    out = {"tickets": n, "rows": len(r),
           "type_right": sum(typ.values()), "order_right": sum(orr.values()),
           "invented": sum(inv.values()),
           "routes": dict(Counter(x["route"] for x in r)),
           "models": dict(Counter(c["model"] for x in r for c in x["calls"]))}
    return out, typ, inv


res = {"what": "v0.3 on the old model against v0.3 on the new, same tickets, same marker "
               "(judge v3 on gpt-6.1-terra), rules v1; each ticket's mark the majority of three",
       "old_model": "gpt-4.1-mini-2025-04-14", "new_model": "gpt-6-luna",
       "marker": "gpt-6.1-terra, judge v3", "retired": "2027-01-14"}
for s in ("dev", "test"):
    old, t0, i0 = summary(s, "h03", "h03terra")
    new, t1, i1 = summary(s, "s04v03", "s04v03")
    res[s] = {"old": old, "new": new,
              "type": paired(t0, t1),
              "invented": paired({k: not v for k, v in i0.items()}, {k: not v for k, v in i1.items()})}
# the two opening emails, every repeat, both models (development tickets: may be shown)
dev = {(x["ticket"], x["repeat"]): x for x in rows("runs/s04v03_dev_form1.jsonl")}
old = {(x["ticket"], x["repeat"]): x for x in rows("runs/h03_dev_form1.jsonl")}
res["opening"] = {t: {"new": [dev[(t, k)]["reply"] for k in range(3)],
                      "old": [old[(t, k)]["reply"] for k in range(3)]} for t in ("d08", "d15")}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "s04_repin.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
for s in ("dev", "test"):
    print(s, {k: res[s][k] for k in ("type", "invented")})
    print("  old", {k: res[s]["old"][k] for k in ("type_right", "order_right", "invented", "routes")})
    print("  new", {k: res[s]["new"][k] for k in ("type_right", "order_right", "invented", "routes")})
for t in ("d08", "d15"):
    print(t, "OLD:", res["opening"][t]["old"][0][:110]); print(t, "NEW:", res["opening"][t]["new"][0][:110])
