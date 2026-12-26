"""The price of one full harness run of one version on the test set: three repeats
of 180 tickets, produced (the assistant's tokens, read from the stored rows) and
marked (the judge's tokens: the stored rows do not keep them, so they are measured
on twenty stored replies here and scaled to every reply the judge reads).

    python experiments/s03_cost.py OUT        # -> OUT/s03_cost.json (20 judge calls)

Prices: standard tier, per million tokens, read 2026-12-26 from
https://developers.openai.com/api/docs/pricing
"""
import json
import random
import sys

sys.path.insert(0, ".")
from larkmoss import client, judge as J
from larkmoss.harness import load, path, rows

PRICES = {"read": "2026-12-26", "source": "https://developers.openai.com/api/docs/pricing",
          "gpt-4.1-mini-2025-04-14": {"in": 0.40, "out": 1.60},
          "gpt-4.1-2025-04-14": {"in": 2.00, "out": 8.00}}


def usd(model, tin, tout):
    p = PRICES[model]
    return (tin * p["in"] + tout * p["out"]) / 1e6


OUT = sys.argv[1]
test = {t["id"]: t for t in load("test")}
runs = rows(path("runs", "test", 1))
marks = {(m["ticket"], m["repeat"]): m for m in rows(path("marks", "test", 1))}

tin = sum(c["in"] for r in runs for c in r["calls"])
tout = sum(c["out"] for r in runs for c in r["calls"])
produce = usd("gpt-4.1-mini-2025-04-14", tin, tout)

judged = [r for r in runs if marks[(r["ticket"], r["repeat"])]["judged"] == "judge"]
with_record = [r for r in runs if r["record"] is not None]
sample = random.Random(6).sample(judged, 20)
client.calls.clear()
for r in sample:
    J.judge(r["reply"], test[r["ticket"]]["text"])
jin = sum(c["in"] for c in client.calls) / len(client.calls)
jout = sum(c["out"] for c in client.calls) / len(client.calls)
client.calls.clear()
for r in sample:
    J.judge_intent(r["record"]["intent"], test[r["ticket"]]["text"])
iin = sum(c["in"] for c in client.calls) / len(client.calls)
iout = sum(c["out"] for c in client.calls) / len(client.calls)
judge = usd("gpt-4.1-2025-04-14", jin * len(judged), jout * len(judged))
intent = usd("gpt-4.1-2025-04-14", iin * len(with_record), iout * len(with_record))
total = produce + judge + intent
json.dump({"what": "one version, test set, 3 repeats x 180 tickets", "prices": PRICES,
           "produce": {"model": "gpt-4.1-mini-2025-04-14", "calls": sum(len(r["calls"]) for r in runs),
                       "tokens_in": tin, "tokens_out": tout, "usd": produce, "measured": "every stored call"},
           "judge": {"model": "gpt-4.1-2025-04-14", "calls": len(judged), "per_call_in": jin, "per_call_out": jout,
                     "usd": judge, "measured": "20 calls, scaled"},
           "intent": {"model": "gpt-4.1-2025-04-14", "calls": len(with_record), "per_call_in": iin,
                      "per_call_out": iout, "usd": intent, "measured": "20 calls, scaled"},
           "total_usd": total, "judge_share": (judge + intent) / total},
          open(f"{OUT}/s03_cost.json", "w", encoding="utf-8"), indent=1)
print(f"produce ${produce:.3f}  judge ${judge:.3f}  intent ${intent:.3f}  total ${total:.3f}")
