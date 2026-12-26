"""Version 0.4: an embedding for every chunk, saved as a table of numbers in a file.

    python -m larkmoss.index [section|document|window]

No database: the table is one array, one row per chunk, saved with the name of the
model that made it and the fingerprint of the documents, so a stale table is refused.
About two hundred and fifty chunks; at millions, an index that finds near neighbours
without comparing with every row (a vector database) would take its place.
"""
import json
import os
import sys

import numpy as np

from larkmoss import chunk, docs
from larkmoss.client import client

MODEL = "text-embedding-3-small"
calls = []                 # one entry per call: tokens in


def embed(texts, model=MODEL):
    """Embeddings for a list of texts, in batches; each row has length one."""
    rows = []
    for k in range(0, len(texts), 100):
        r = client.embeddings.create(model=model, input=texts[k:k + 100])
        calls.append({"call": "embed", "in": r.usage.prompt_tokens, "n": len(texts[k:k + 100])})
        rows += [d.embedding for d in r.data]
    a = np.array(rows, dtype=np.float32)
    assert np.allclose(np.linalg.norm(a, axis=1), 1, atol=1e-3), "not unit length"
    return a


def path(cut, model=MODEL):
    return f"index/{cut}_{model}"


def build(cut="section", model=MODEL):
    cs = chunk.chunks(cut)
    start = len(calls)
    table = embed([c["text"] for c in cs], model)
    os.makedirs("index", exist_ok=True)
    np.save(path(cut, model) + ".npy", table)
    meta = {"model": model, "cut": cut, "docs": docs.fingerprint(),
            "chunks": [{k: c[k] for k in ("id", "doc", "title", "heading")} for c in cs],
            "tokens": sum(c["in"] for c in calls[start:])}
    json.dump(meta, open(path(cut, model) + ".json", "w", encoding="utf-8"), indent=1)
    return cs, table


def load(cut="section", model=MODEL):
    """The saved table, refused if the documents or the cut have changed since."""
    meta = json.load(open(path(cut, model) + ".json", encoding="utf-8"))
    cs = chunk.chunks(cut)
    assert meta["model"] == model and meta["docs"] == docs.fingerprint(), "stale index"
    assert [c["id"] for c in cs] == [c["id"] for c in meta["chunks"]], "stale index"
    return cs, np.load(path(cut, model) + ".npy")


if __name__ == "__main__":
    for cut in sys.argv[1:] or ["section"]:
        cs, t = build(cut)
        print(cut, len(cs), "chunks", t.shape, "tokens", sum(c["in"] for c in calls))
