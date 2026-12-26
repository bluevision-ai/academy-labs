"""Session 04, slide 29: one TUNING ticket's two rankings and their merge, for the figure.
Picks a ticket whose answer the two searches rank differently and the merge puts first.

Run from the product folder: python experiments/s04_fusion_example.py [ticket id]"""
import json
import sys

import yaml

sys.path.insert(0, ".")
from larkmoss import chunk                     # noqa: E402
from larkmoss.search import Search, RRF_K      # noqa: E402

OUT = r"C:/vs/40-bluevision/academy-engine/courses/AppliedLLM/session04/data/s04_fusion_example.json"
S = Search("section")
tune = [t for t in yaml.safe_load(open("golden/tune_v2.yml", encoding="utf-8"))
        if t["answer_spans"] and len(t["answer_spans"]) == 1]


def rank_of(ranking, t):
    for r, i in enumerate(ranking, 1):
        if chunk.hit([S.chunks[i]], t["answer_spans"]):
            return r
    return None


cands = []
for t in tune:
    m, w, g = S.by_meaning(t["text"]), S.by_words(t["text"]), S.merged(t["text"])
    rm, rw, rg = rank_of(m[:20], t), rank_of(w[:20], t), rank_of(g, t)
    if rg == 1 and rm and rw and rm != rw and max(rm, rw) > 1 and len(t["text"]) < 140:
        cands.append((max(rm, rw), t["id"], rm, rw))
cands.sort()
print("candidates (worse rank, id, meaning rank, words rank):", cands[:8])
pick = sys.argv[1] if len(sys.argv) > 1 else cands[-1][1]
t = next(x for x in tune if x["id"] == pick)
m, w = S.by_meaning(t["text"])[:5], S.by_words(t["text"])[:5]
score = {}
for ranking in (S.by_meaning(t["text"])[:20], S.by_words(t["text"])[:20]):
    for r, i in enumerate(ranking, 1):
        score[i] = score.get(i, 0) + 1 / (RRF_K + r)
g = sorted(score, key=lambda i: -score[i])[:5]
name = lambda i: S.chunks[i]["title"] + ("" if S.chunks[i]["heading"] == S.chunks[i]["title"]
                                         else ": " + S.chunks[i]["heading"])
mr = {i: r for r, i in enumerate(S.by_meaning(t["text"])[:20], 1)}
wr = {i: r for r, i in enumerate(S.by_words(t["text"])[:20], 1)}
row = lambda i: {"chunk": S.chunks[i]["id"], "name": name(i), "answer": chunk.hit([S.chunks[i]], t["answer_spans"]),
                 "meaning_rank": mr.get(i), "words_rank": wr.get(i), "score": round(score.get(i, 0), 5)}
out = {"ticket": t["id"], "set": "tuning", "email": t["text"], "meaning": [row(i) for i in m],
       "words": [row(i) for i in w], "merged": [row(i) for i in g], "rrf_k": RRF_K}
json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False)[:2500])
