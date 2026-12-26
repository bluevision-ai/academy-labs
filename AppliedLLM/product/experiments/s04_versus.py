"""Session 04: words against meaning against both, on the TEST tickets, at the settings
chosen on the tuning tickets (experiments/s04_search.py): sections, k = 7, depth 20.
Counts only: no ticket text is printed or stored.

Run from the product folder: python experiments/s04_versus.py
Writes session04/data/s04_versus.json."""
import json
import math
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, ".")
from larkmoss import chunk                     # noqa: E402
from larkmoss.search import Search             # noqa: E402

K = 7
OUT = Path(r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session04/data")
test = [t for t in yaml.safe_load(open("golden/test_v2.yml", encoding="utf-8")) if t["answer_spans"]]
STOP = set("a an the and or but if of to in on at for with by from is are was were be been it its this "
           "that these those i me my we our you your he she they them do does did have has had can could "
           "would should will shall not no yes so as just than then there here what which who whom when "
           "where why how any some all about into out up down over again very too also please thanks "
           "thank hi hello dear regards cheers".split())


def cwords(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def overlap(t):
    e = cwords(t["text"])
    sp = cwords(" ".join(a["text"] for g in t["answer_spans"] for a in g))
    return len(e & sp) / len(e) if e else 0.0


def wilson(h, n, z=1.96):
    p, d = h / n, 1 + z * z / n
    c, w = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - w, 3), round(c + w, 3)]


S = Search("section")
hits = {how: {t["id"]: chunk.hit(S.top(t["text"], K, how), t["answer_spans"]) for t in test}
        for how in ("meaning", "words", "merged")}

KIND = {"own_words": "own words", "exact_term": "an exact term"}
groups = {"all": test,
          "own words": [t for t in test if t["kind"] == "own_words"],
          "an exact term": [t for t in test if t["kind"] == "exact_term"],
          "old tickets (v1)": [t for t in test if t["source"] == "v1 test"],
          "low overlap (under 0.10)": [t for t in test if overlap(t) < 0.10],
          "high overlap (0.25 and over)": [t for t in test if overlap(t) >= 0.25]}
res = {}
for g, ts in groups.items():
    n = len(ts)
    res[g] = {"n": n, **{how: {"hits": sum(hits[how][t["id"]] for t in ts),
                               "rate": round(sum(hits[how][t["id"]] for t in ts) / n, 3),
                               "ci95": wilson(sum(hits[how][t["id"]] for t in ts), n)}
                         for how in hits}}
    print(f"{g:30s} n={n:3d}  " + "  ".join(f"{how} {res[g][how]['rate']:.2f}" for how in hits))

# paired: where does merged differ from each single search?
pair = {}
for one in ("meaning", "words"):
    gain = sum(hits["merged"][i] and not hits[one][i] for i in hits["merged"])
    loss = sum(hits[one][i] and not hits["merged"][i] for i in hits["merged"])
    pair[f"merged_vs_{one}"] = {"merged_only": gain, f"{one}_only": loss}
print(pair)
json.dump({"set": f"test tickets with an answer in the documents ({len(test)})", "k": K,
           "cut": "section", "depth": 20, "groups": res, "paired": pair,
           "overlap": "share of the email's content words found in its answering sentences"},
          open(OUT / "s04_versus.json", "w"), indent=1)
