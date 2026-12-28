"""Session 04: packets for marker v4 done by Claude agents under the subscription (no paid call).

Every replied row of v0.4 everything and v0.4 retrieval, on the test tickets (one run each) and on the
development tickets (three repeats, for calibration against gpt-6.1-terra's marks on disk), shuffled
under blind ids so the marker cannot tell the design or the set. Rows with no reply (fixed text, handed
to a person) need no marker and are not packed. Prints counts only.

Run from the product folder: python experiments/s04_claude_packets.py PACKET_DIR
Writes PACKET_DIR/docs.md, PACKET_DIR/packet_NN.jsonl and marks/claude_m4/key.json (blind id -> row)."""
import json
import random
import sys
from pathlib import Path

import yaml

sys.path.insert(0, ".")
from larkmoss.docs import everything   # noqa: E402
from larkmoss.judge import evidence    # noqa: E402

PACKETS = Path(sys.argv[1])
N = 8
PACKETS.mkdir(parents=True, exist_ok=True)
KEY = Path("marks/claude_m4")
KEY.mkdir(parents=True, exist_ok=True)

items, key = [], {}
for s in ["test_v2", "dev_v2"]:
    tickets = {t["id"]: t for t in yaml.safe_load(open(f"golden/{s}.yml", encoding="utf-8"))}
    for tag in ["s04v04e", "s04v04r"]:
        for r in map(json.loads, open(f"runs/{tag}_{s}_form1.jsonl", encoding="utf-8")):
            if r["route"] != "reply":
                continue
            t = tickets[r["ticket"]]
            items.append(({"email": t["text"], "answer_sentences": evidence(t.get("answer_spans")),
                           "reply": r["reply"]}, {"tag": tag, "set": s, "ticket": r["ticket"],
                                                  "repeat": r["repeat"]}))
random.Random(27).shuffle(items)
for i, (it, k) in enumerate(items):
    bid = f"m{i:04d}"
    key[bid] = k
    it["id"] = bid
(PACKETS / "docs.md").write_text(everything(), encoding="utf-8")
for p in range(N):
    with open(PACKETS / f"packet_{p + 1:02d}.jsonl", "w", encoding="utf-8") as f:
        for it, _ in items[p::N]:
            f.write(json.dumps({"id": it["id"], "email": it["email"],
                                "answer_sentences": it["answer_sentences"], "reply": it["reply"]}) + "\n")
json.dump(key, open(KEY / "key.json", "w", encoding="utf-8"), indent=0)
by = {}
for _, k in items:
    by[(k["set"], k["tag"])] = by.get((k["set"], k["tag"]), 0) + 1
print(len(items), "items in", N, "packets;", by)
