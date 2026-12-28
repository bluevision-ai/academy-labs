"""Session 04: the numbers the remaining figures print, from files already on disk.
No model is called and nothing is paid for (Dr Seydi's limit, 2026-12-27): prices and times
are read from the calls the stored runs logged; the map uses the saved embedding table.
Test tickets: counts only. Examples on the slides come from development or tuning tickets.

Run from the product folder: python experiments/s04_figdata.py
Writes session04/data/s04_{everything,cost,latency,idf,word_search,map,diagnosis}.json."""
import json
import math
import statistics as st
import sys
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, ".")
from larkmoss import chunk, index           # noqa: E402
from larkmoss.harness import PRICES, PRICES_READ   # noqa: E402
from larkmoss.search import Search, words   # noqa: E402

def _no_paid_call(*a, **k):
    raise SystemExit("refused: this script makes no paid call (an embedding was not in the cache)")


index.embed = _no_paid_call
OUT = Path(r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session04/data")
dev = {t["id"]: t for t in yaml.safe_load(open("golden/dev_v2.yml", encoding="utf-8"))}
tune = {t["id"]: t for t in yaml.safe_load(open("golden/tune_v2.yml", encoding="utf-8"))}
test = {t["id"]: t for t in yaml.safe_load(open("golden/test_v2.yml", encoding="utf-8"))}


def rows(p):
    return [json.loads(x) for x in open(p, encoding="utf-8")]


def dump(name, obj):
    json.dump(obj, open(OUT / f"{name}.json", "w", encoding="utf-8"), indent=1)
    print("wrote", name)


R = {tag: rows(f"runs/{tag}_dev_v2_form1.jsonl") for tag in ["s04v03", "s04v04e", "s04v04r"]}
RT = {tag: rows(f"runs/{tag}_test_v2_form1.jsonl") for tag in ["s04v04e", "s04v04r"]}

# ---------------------------------------------------------------- everything (slide 05)
rep_e = [c for r in R["s04v04e"] for c in r["calls"] if c["call"] == "reply"]
rep_0 = [c for r in R["s04v03"] for c in r["calls"] if c["call"] == "reply"]
doc_tokens = round(st.mean(c["in"] for c in rep_e) - st.mean(c["in"] for c in rep_0))


def replies(tag, tid):
    return [r["reply"] for r in R[tag] if r["ticket"] == tid]


dump("s04_everything", {
    "documents": 59, "doc_tokens_measured": doc_tokens,
    "how": "mean input tokens of a reply call with every document, minus the same call with the policy page (dev, 84 calls each)",
    "context_window": 1050000, "max_input": 922000,
    "context_source": "developers.openai.com/api/docs/models/gpt-6-luna, read 2026-12-27",
    "emails": {"d08": {"text": dev["d08"]["text"], "everything": replies("s04v04e", "d08"),
                       "v03": replies("s04v03", "d08")},
               "d15": {"text": dev["d15"]["text"], "everything": replies("s04v04e", "d15"),
                       "v03": replies("s04v03", "d15")}}})

# ---------------------------------------------------------------- cost (slides 06, 07, 38)
EMB = 0.02          # text-embedding-3-small, $ per 1M tokens, read 2026-12-27
INDEX_TOKENS = json.load(open("index/section_text-embedding-3-small.json", encoding="utf-8")).get("tokens")
EMAILS_A_YEAR = 3000 * 12


def ticket_cost(tag, busy):
    i, ci, o = PRICES["gpt-6-luna"]
    per = []
    for r in R[tag] + RT.get(tag, []):
        d = 0.0
        for c in r["calls"]:
            cached = c["cached"] if busy else 0
            d += ((c["in"] - cached) * i + cached * ci + c["out"] * o) / 1e6
        per.append(d)
    return st.mean(per)


EMAIL_TOKENS = 40   # an email's embedding call: measured mean below if available
cost = {"prices_read": PRICES_READ, "price_per_million": {"input": PRICES["gpt-6-luna"][0], "cached": PRICES["gpt-6-luna"][1], "output": PRICES["gpt-6-luna"][2]}, "embedding_price": EMB, "volume": "3,000 emails a month, for a year",
        "index_tokens": INDEX_TOKENS}
for tag, name in [("s04v03", "v0.3"), ("s04v04e", "everything"), ("s04v04r", "retrieval")]:
    q, b = ticket_cost(tag, False), ticket_cost(tag, True)
    extra = 0.0
    if tag == "s04v04r":
        extra = EMAIL_TOKENS * EMB / 1e6 + (INDEX_TOKENS or 0) * EMB / 1e6 / EMAILS_A_YEAR
    cost[name] = {"quiet": q + extra, "busy": b + extra,
                  "quiet_per_1000": (q + extra) * 1000, "busy_per_1000": (b + extra) * 1000,
                  "per_day_3000_a_month_quiet": (q + extra) * 100, "per_day_busy": (b + extra) * 100}
e_in = [c for r in R["s04v04e"] + RT["s04v04e"] for c in r["calls"] if c["call"] == "reply"]
cost["everything_cached_share"] = sum(c["cached"] for c in e_in) / sum(c["in"] for c in e_in)
e_dev = [c for r in R["s04v04e"] for c in r["calls"] if c["call"] == "reply"]
cost["everything_cached_share_dev"] = sum(c["cached"] for c in e_dev) / sum(c["in"] for c in e_dev)
cost["cached_share_note"] = "every reply call with every document, development and test runs together; development alone in everything_cached_share_dev"
cost["note"] = ("quiet shop: nothing cached; busy shop: each call's cached part as measured; the marker "
                "excluded (the test's cost, not the product's); retrieval adds the email's embedding call "
                f"(~{EMAIL_TOKENS} tokens) and the one-off index spread over a year")
dump("s04_cost", cost)

# ---------------------------------------------------------------- latency (slide 06, 38)
lat = {"how": ("seconds each call took end to end, logged by the stored runs (development and test, "
               "one ticket per thread, eight threads); not streamed, so time to the first word was "
               "not measured; the retrieval email's embedding call was answered from a cache and is not "
               "timed (a separate timed probe would be a paid run)")}
for tag, name in [("s04v03", "v0.3"), ("s04v04e", "everything"), ("s04v04r", "retrieval")]:
    rep = [c["seconds"] for r in R[tag] + RT.get(tag, []) for c in r["calls"] if c["call"] == "reply"]
    tot = [sum(c["seconds"] for c in r["calls"]) for r in R[tag] + RT.get(tag, []) if r["route"] == "reply"]
    lat[name] = {"reply_median": st.median(rep), "reply_p95": float(np.percentile(rep, 95)),
                 "ticket_median": st.median(tot), "ticket_p95": float(np.percentile(tot, 95)), "n": len(rep)}
dump("s04_latency", lat)

# ---------------------------------------------------------------- word search (slides 12-15)
S = Search("section")
cs = {c["id"]: c for c in S.chunks}
N = len(S.chunks)
toks = [set(words(c["text"])) for c in S.chunks]   # the same words BM25 indexes


def n_with(w):
    return sum(w in t for t in toks)


gift = dev["d08"]["text"]
show = ["and", "plants", "it", "week", "cards", "gift"]   # from the commonest to the rarest
idf = {"N": N, "email": gift, "words": [{"word": w, "stem": words(w)[0], "n": n_with(words(w)[0]),
                                          "w": math.log(N / max(1, n_with(words(w)[0])))} for w in show],
       "log": "natural"}
dump("s04_idf", idf)


def ranked(text, how, k=5):
    return [{"id": c["id"], "title": c.get("title"), "heading": c.get("heading")} for c in S.top(text, k, how)]


fail = tune["n048"]
ans_doc = fail["answer_spans"][0][0]
dump("s04_word_search", {
    "gift": {"ticket": "d08", "text": gift, "words_top": ranked(gift, "words"),
             "hit_words": chunk.hit(S.top(gift, 7, "words"), dev["d08"]["answer_spans"])},
    "fail": {"ticket": "n048 (tuning)", "text": fail["text"], "answer": fail["answer_spans"],
             "words_top": ranked(fail["text"], "words"), "meaning_top": ranked(fail["text"], "meaning"),
             "hit_words": chunk.hit(S.top(fail["text"], 7, "words"), fail["answer_spans"]),
             "hit_meaning": chunk.hit(S.top(fail["text"], 7, "meaning"), fail["answer_spans"]),
             "shared_words": sorted(set(words(fail["text"])) & set(words(ans_doc["text"])))}})

# ---------------------------------------------------------------- the map (slide 18)
from sklearn.decomposition import PCA          # noqa: E402
from sklearn.manifold import TSNE              # noqa: E402
T = S.table
q = S.embed_email(fail["text"])
pts = np.vstack([T, q[None, :]]) if q is not None else T
xy = TSNE(n_components=2, metric="cosine", init="pca", random_state=4, perplexity=20).fit_transform(pts)
xy = (xy - xy.min(0)) / (xy.max(0) - xy.min(0))


def region(c):
    d = c["doc"]
    if d.startswith("care/"):
        return "care"
    if d.startswith("products/"):
        return "products"
    h = (c.get("heading") or "").lower()
    if any(k in h for k in ["deliver", "dispatch", "postage"]):
        return "delivery"
    if any(k in h for k in ["return", "refund", "fault", "damag"]):
        return "returns"
    return "handbook"


dump("s04_map", {"method": "t-SNE (t-distributed stochastic neighbour embedding), cosine distance, "
                           "perplexity 20, seed 4, on the 257 section embeddings (text-embedding-3-small)",
                 "points": [{"id": c["id"], "x": float(xy[i, 0]), "y": float(xy[i, 1]), "region": region(c)}
                            for i, c in enumerate(S.chunks)],
                 "email": None if q is None else {"ticket": "n048", "x": float(xy[-1, 0]), "y": float(xy[-1, 1])},
                 "answer_chunk": next((c["id"] for c in S.chunks
                                       if any(chunk.holds(c, a) for g in fail["answer_spans"] for a in g)), None)})

# ---------------------------------------------------------------- diagnosis (slides 34, 39)
J = {(j["tag"], j["ticket"]): j for j in rows("marks/claude_m4/joined.jsonl") if j["set"] == "test_v2"}
cells = {f: {o: 0 for o in ["answered", "neither", "handed_over"]} for f in ["fetched", "not_fetched"]}
uncovered = {"handed_over": 0, "answered": 0, "neither": 0, "no_reply": 0}
two_asks = {"n": 0, "answered": 0}
for r in RT["s04v04r"]:
    t = test[r["ticket"]]
    m = J.get(("s04v04r", r["ticket"]))
    if not t["answer_spans"]:
        uncovered[m["outcome"] if m else "no_reply"] += 1
        continue
    if r["route"] != "reply":
        continue
    h = chunk.hit([cs[i] for i in r["fetched"]], t["answer_spans"])
    cells["fetched" if h else "not_fetched"][m["outcome"]] += 1
    if t.get("kind") == "two_asks":
        two_asks["n"] += 1
        two_asks["answered"] += m["outcome"] == "answered"
dump("s04_diagnosis", {"design": "v0.4 retrieval, test tickets, one run, Claude marks",
                       "cells": cells, "uncovered": uncovered, "two_asks": two_asks,
                       "note": "covered tickets routed to a reply; 'neither' = a wrong or partial answer"})
