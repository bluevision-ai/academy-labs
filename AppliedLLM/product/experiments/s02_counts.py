"""Turn session 02's hand marks into the numbers its figures print, version 0.1 beside
version 0.2 by cause, with the record's type for each ticket so the figure can show
which order tickets were filed as `order` (their order cause is zero by construction)
and any that were not. Usage: python experiments/s02_counts.py OUT -> OUT/s02_counts.json"""
import json
import sys
import yaml

OUT = sys.argv[1]
tickets = {t["id"]: t for t in yaml.safe_load(open("data/tickets.yml", encoding="utf-8"))}
m1 = yaml.safe_load(open("marks/s01_marks.yml", encoding="utf-8"))["v0.1"]
m2 = yaml.safe_load(open("marks/s02_marks.yml", encoding="utf-8"))["v0.2"]
records = {r["id"]: r for r in map(json.loads, open("runs/s02_v0.2.jsonl", encoding="utf-8"))}
CAUSES = ("order", "detail", "instruction")


def cause(mark):
    return mark.get("cause") if mark["invented"] else None


rows = [{"id": i, "type": tickets[i]["type"], "filed": records[i]["record"]["type"] if records[i]["record"] else None,
         "route": records[i]["route"], "v0.1": cause(m1[i]), "v0.2": cause(m2[i])} for i in sorted(tickets)]
out = {"rule": "states as fact something about the shop that its policy page does not say",
       "marked": "by hand, one run of each version (s01_marks.yml 2026-12-09, s02_marks.yml 2026-12-14)",
       "tickets": rows,
       "v0.1_total": sum(r["v0.1"] is not None for r in rows),
       "v0.2_total": sum(r["v0.2"] is not None for r in rows),
       "v0.1_by_cause": {c: sum(r["v0.1"] == c for r in rows) for c in CAUSES},
       "v0.2_by_cause": {c: sum(r["v0.2"] == c for r in rows) for c in CAUSES},
       "order_tickets_filed_order": sorted(r["id"] for r in rows if r["type"] == "order" and r["filed"] == "order"),
       "order_tickets_misfiled": sorted(r["id"] for r in rows if r["type"] == "order" and r["filed"] != "order"),
       "filed_order_not_order": sorted(r["id"] for r in rows if r["type"] != "order" and r["filed"] == "order")}
json.dump(out, open(f"{OUT}/s02_counts.json", "w"), indent=1)
print(out["v0.1_total"], out["v0.1_by_cause"], "->", out["v0.2_total"], out["v0.2_by_cause"],
      "order filed", out["order_tickets_filed_order"], "misfiled", out["order_tickets_misfiled"],
      "filed order but not", out["filed_order_not_order"])
