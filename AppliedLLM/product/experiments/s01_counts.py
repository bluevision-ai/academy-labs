"""Turn the hand marks and the measured runs into the numbers session 01's figures print."""
import json
import math
import sys
import yaml

OUT = sys.argv[1]                      # where the numbers go (the course's session folder)
tickets = {t["id"]: t for t in yaml.safe_load(open("data/tickets.yml"))}
marks = yaml.safe_load(open("marks/s01_marks.yml", encoding="utf-8"))


def runs(name):
    return {r["id"]: r for r in map(json.loads, open(f"runs/s01_{name}.jsonl", encoding="utf-8"))}


counts = {"rule": "states as fact something about the shop that its policy page does not say",
          "tickets": [{"id": i, "type": tickets[i]["type"],
                       "v0.0": marks["v0.0"][i]["invented"],
                       "v0.1": marks["v0.1"][i].get("cause") if marks["v0.1"][i]["invented"] else None}
                      for i in sorted(tickets)]}
counts["v0.0_total"] = sum(t["v0.0"] for t in counts["tickets"])
counts["v0.1_total"] = sum(t["v0.1"] is not None for t in counts["tickets"])
counts["v0.1_by_cause"] = {c: sum(t["v0.1"] == c for t in counts["tickets"])
                           for c in ("order", "detail", "instruction")}
json.dump(counts, open(f"{OUT}/s01_counts.json", "w"), indent=1)


def position(run, tid, prefix_end, n=4):
    toks = runs(run)[tid]["tokens"]
    for i, t in enumerate(toks):
        pre = "".join(x["t"] for x in toks[:i])
        if pre.endswith(prefix_end):
            return {"run": run, "ticket": tid, "prefix": pre[-60:], "drew": t["t"].strip(),
                    "top": [(a.strip(), b) for a, b in t["top"][:n]]}
    raise SystemExit(f"{run} ticket {tid}: no position ending {prefix_end!r}")


lp = {"model": yaml.safe_load(open("config.yml"))["model"],
      "number_v00": position("v0.0", 3, "allows returns within ", n=20),
      "number_v01": position("v0.1", 3, "a full refund within ", n=20),
      "wording_v00": position("v0.0", 3, "so you're within the")}
json.dump(lp, open(f"{OUT}/s01_logprobs.json", "w"), indent=1)

v01 = runs("v0.1")[3]
json.dump({"ticket": 3, "in": v01["usage"]["in"], "out": v01["usage"]["out"],
           "v0.0_in": runs("v0.0")[3]["usage"]["in"]},
          open(f"{OUT}/s01_tokens.json", "w"), indent=1)
print(counts["v0.0_total"], counts["v0.1_total"], counts["v0.1_by_cause"])
for k in ("number_v00", "number_v01", "wording_v00"):
    print(k, lp[k]["drew"], [(a, round(math.exp(b), 6)) for a, b in lp[k]["top"]])
