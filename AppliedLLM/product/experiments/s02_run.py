"""Session 02's run of version 0.2 over the twenty tickets, with the measurements
the lecture prints: every record as it came back, the calls each ticket needed, the
route, the record's type and order against the labels in data/tickets.yml, tokens
per call and the time each call took. Usage:

    python experiments/s02_run.py OUT     # -> runs/s02_v0.2.jsonl, OUT/s02_records.jsonl,
                                          #    OUT/s02_scores.json, OUT/s02_tokens.json
"""
import json
import statistics
import sys
import yaml

sys.path.insert(0, ".")
import run                                  # the product's own loop, unchanged
from larkmoss import client

OUT = sys.argv[1]
tickets = yaml.safe_load(open("data/tickets.yml"))
rows = []
for t in tickets:
    before = len(client.calls)
    record, record_calls = run.checked_record(t["text"])
    kind, text = run.route(record, t["text"])
    rows.append({"id": t["id"], "record": record.model_dump() if record else None,
                 "record_calls": record_calls, "route": kind, "reply": text,
                 "calls": client.calls[before:]})
    print(t["id"], record_calls, kind, record.model_dump() if record else None)

with open("runs/s02_v0.2.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
with open(f"{OUT}/s02_records.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps({k: r[k] for k in ("id", "record", "record_calls", "route")}) + "\n")

labels = {t["id"]: t for t in tickets}
scored = []
for r in rows:
    rec = r["record"] or {}
    scored.append({"id": r["id"], "label_type": labels[r["id"]]["type"], "type": rec.get("type"),
                   "type_right": rec.get("type") == labels[r["id"]]["type"],
                   "label_order": labels[r["id"]]["order"], "order": rec.get("order"),
                   "order_right": r["record"] is not None and rec.get("order") == labels[r["id"]]["order"],
                   "route": r["route"], "record_calls": r["record_calls"]})
scores = {"n": len(scored), "tickets": scored,
          "type_right": sum(s["type_right"] for s in scored),
          "order_right": sum(s["order_right"] for s in scored),
          "retries": sum(s["record_calls"] - 1 for s in scored),
          "handed_over": sum(s["route"] == "person" for s in scored),
          "routes": {k: sum(s["route"] == k for s in scored) for k in ("fixed", "reply", "person")},
          "by_type": {ty: sorted(s["id"] for s in scored if s["type"] == ty)
                      for ty in ("returns", "shipping", "damaged", "order", "other")},
          "key": "data/tickets.yml labels, re-read against the five definitions on 2026-12-14 "
                 "(tickets 12 and 18 changed; see the file header)"}
json.dump(scores, open(f"{OUT}/s02_scores.json", "w"), indent=1)

rec_calls = [c for r in rows for c in r["calls"] if c["call"] == "record"]
rep_calls = [c for r in rows for c in r["calls"] if c["call"] == "reply"]
tokens = {"model": run.config["model"],
          "record_call": {"in_median": statistics.median(c["in"] for c in rec_calls),
                          "out_median": statistics.median(c["out"] for c in rec_calls),
                          "seconds_median": round(statistics.median(c["seconds"] for c in rec_calls), 2)},
          "reply_call": {"in_median": statistics.median(c["in"] for c in rep_calls),
                         "out_median": statistics.median(c["out"] for c in rep_calls),
                         "seconds_median": round(statistics.median(c["seconds"] for c in rep_calls), 2)},
          "calls_total": len(rec_calls) + len(rep_calls),
          "first_record_call_seconds": round(rec_calls[0]["seconds"], 2),
          "first_call_with_a_new_form": {"seconds": 2.1, "next_call_seconds": 1.0,
              "note": "measured by hand on 2026-12-14, the first two calls ever made with this "
                      "form (experiments log); the provider keeps a compiled form after its first use"},
          "example": {"ticket": rows[2]["id"], "calls": rows[2]["calls"]}}
json.dump(tokens, open(f"{OUT}/s02_tokens.json", "w"), indent=1)
print("type right", scores["type_right"], "order right", scores["order_right"], "retries", scores["retries"],
      "routes", scores["routes"], "by type", scores["by_type"])
print("tokens", tokens["record_call"], tokens["reply_call"], "first", tokens["first_record_call_seconds"])
