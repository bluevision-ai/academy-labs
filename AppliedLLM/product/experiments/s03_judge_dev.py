"""Develop the judge's instructions on the sixty stored replies of sessions 01-02
(v0.0, v0.1, v0.2), which were marked during the builds with an AI assistant's help.
This is where the instructions are developed, NOT where the judge is checked: the
check is Dr Seydi's blind sample of test replies. Usage:
    python experiments/s03_judge_dev.py OUT_JSONL
"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
import yaml
sys.path.insert(0, ".")
from larkmoss import judge as J

dev = {int(t["id"][1:]): t for t in yaml.safe_load(open("golden/dev.yml", encoding="utf-8"))}
m1 = yaml.safe_load(open("marks/s01_marks.yml", encoding="utf-8"))
m2 = yaml.safe_load(open("marks/s02_marks.yml", encoding="utf-8"))["v0.2"]
runs = {"v0.0": "runs/s01_v0.0.jsonl", "v0.1": "runs/s01_v0.1.jsonl", "v0.2": "runs/s02_v0.2.jsonl"}
marks = {"v0.0": m1["v0.0"], "v0.1": m1["v0.1"], "v0.2": m2}
items = []
for v, p in runs.items():
    for r in map(json.loads, open(p, encoding="utf-8")):
        items.append((v, r["id"], r.get("route", "reply"), r["reply"], marks[v][r["id"]]))


def one(it):
    v, i, route, reply, mk = it
    if route == "fixed":
        return {"version": v, "id": i, "route": route, "hand": mk["invented"], "hand_cause": mk.get("cause"),
                "judge": False, "judge_cause": None, "judged": "fixed text"}
    vd = J.judge(reply, dev[i]["text"])
    return {"version": v, "id": i, "route": route, "hand": mk["invented"], "hand_cause": mk.get("cause"),
            "judge": vd.invented, "judge_cause": vd.cause, "judged": "judge",
            "judge_version": J.JUDGE_VERSION, "statements": [s.model_dump() for s in vd.statements]}


with ThreadPoolExecutor(8) as pool:
    out = list(pool.map(one, items))
with open(sys.argv[1], "w", encoding="utf-8") as f:
    for o in out:
        f.write(json.dumps(o) + "\n")
agree = sum(o["hand"] == o["judge"] for o in out)
print("agree", agree, "of", len(out))
for v in runs:
    print(v, "hand", sum(o["hand"] for o in out if o["version"] == v), "judge", sum(o["judge"] for o in out if o["version"] == v))
for o in out:
    if o["hand"] != o["judge"] or (o["hand"] and o["hand_cause"] and o["hand_cause"] != o["judge_cause"]):
        bad = [s["says"] for s in o.get("statements") or [] if not s["on_page"]]
        print(o["version"], o["id"], "hand", o["hand"], o["hand_cause"], "judge", o["judge"], o["judge_cause"], "|", bad)
