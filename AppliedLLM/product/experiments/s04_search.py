"""Session 04: the search, measured. No chat model is called; only embeddings.

    tune  the three cuts at equal fetched text (meaning search); the hit curve of the
          merged search on sections; the fusion depth. The settings are chosen here.
    test  meaning against words against merged, at the chosen settings, by kind of
          ticket and by how many words the email shares with its answer. Counts only.

Run from the product folder: python experiments/s04_search.py
Writes the course's data files (session04/data/s04_cuts.json, s04_hit_curve.json,
s04_versus.json, s04_fusion.json).
"""
import json
import math
import re
import statistics as st
import sys
from pathlib import Path

import yaml

sys.path.insert(0, ".")
from larkmoss import chunk                     # noqa: E402
from larkmoss.search import Search             # noqa: E402

OUT = Path("../../../academy-engine/courses/AppliedLLM/session04/data").resolve()
if not OUT.exists():
    OUT = Path(r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session04/data")

load = lambda n: yaml.safe_load(open(f"golden/{n}.yml", encoding="utf-8"))
tune = [t for t in load("tune_v2") if t["answer_spans"]]
test = [t for t in load("test_v2") if t["answer_spans"]]
nwords = lambda c: len(c["body"].split())


def wilson(h, n, z=1.96):
    if n == 0:
        return None
    p = h / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    w = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(c - w, 3), round(c + w, 3)]


def curve(S, tickets, how, kmax):
    """Hit rate and mean words fetched, for k = 1..kmax."""
    ranks = {t["id"]: S.top(t["text"], kmax, how) for t in tickets}
    pts = []
    for k in range(1, kmax + 1):
        h = sum(chunk.hit(ranks[t["id"]][:k], t["answer_spans"]) for t in tickets)
        w = st.mean(sum(nwords(c) for c in ranks[t["id"]][:k]) for t in tickets)
        pts.append({"k": k, "hits": h, "n": len(tickets), "rate": round(h / len(tickets), 3),
                    "words": round(w, 1)})
    return pts


def at_words(pts, budget):
    """The hit rate where the mean fetched text first reaches the budget (interpolated)."""
    prev = {"words": 0, "rate": 0.0}
    for p in pts:
        if p["words"] >= budget:
            f = (budget - prev["words"]) / (p["words"] - prev["words"])
            return round(prev["rate"] + f * (p["rate"] - prev["rate"]), 3)
        prev = p
    return None


S = {cut: Search(cut) for cut in ("section", "document", "window", "window60", "window100")}
S["section"].embed_emails([t["text"] for t in load("tune_v2") + load("test_v2") + load("dev_v2")])
for s in S.values():                            # the shared email cache, reloaded
    s._cache = S["section"]._cache

# ---------------------------------------------------------------- tune: the cuts
cuts = {}
for cut, s in S.items():
    pts = curve(s, tune, "meaning", 12 if cut != "document" else 6)
    cuts[cut] = {"chunks": len(s.chunks), "median_words": st.median(nwords(c) for c in s.chunks),
                 "curve": pts}
BUDGETS = [50, 100, 200]
for cut in cuts:
    cuts[cut]["at_words"] = {b: at_words(cuts[cut]["curve"], b) for b in BUDGETS}
json.dump({"set": f"tuning tickets with an answer in the documents ({len(tune)})",
           "search": "by meaning (text-embedding-3-small, cosine)",
           "window_words": chunk.WINDOW, "budgets_words": BUDGETS, "cuts": cuts},
          open(OUT / "s04_cuts.json", "w"), indent=1)
print("cuts, hit rate at mean fetched words", BUDGETS)
for cut in cuts:
    print(f"  {cut:9s} {cuts[cut]['chunks']:3d} chunks  {cuts[cut]['at_words']}")

# ---------------------------------------------------------------- tune: amount and fusion
sec = S["section"]
hc = {how: curve(sec, tune, how, 20) for how in ("merged", "meaning", "words")}
json.dump({"set": f"tuning tickets with an answer ({len(tune)})", "cut": "section",
           "curves": hc}, open(OUT / "s04_hit_curve.json", "w"), indent=1)
print("hit curve (merged), k: rate / words")
print("  " + "  ".join(f"{p['k']}:{p['rate']}/{p['words']:.0f}" for p in hc["merged"]))

fusion = {}
for depth in (10, 20, 40):
    hits = {k: sum(chunk.hit([sec.chunks[i] for i in sec.merged(t["text"], depth)[:k]],
                             t["answer_spans"]) for t in tune) for k in (3, 5, 8)}
    fusion[depth] = hits
json.dump({"set": f"tuning ({len(tune)})", "hits_at_k": fusion}, open(OUT / "s04_fusion.json", "w"),
          indent=1)
print("fusion depth -> hits at k 3/5/8:", fusion)
