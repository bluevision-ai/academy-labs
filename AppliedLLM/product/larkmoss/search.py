"""Version 0.4: the search. The email itself is the search text, as written.

    by meaning  the cosine between the email's embedding and every chunk's
    by words    BM25 word scores (rank_bm25), words in lower case and trimmed to
                their stems, a product code kept as one word
    merged      reciprocal rank fusion of the two lists (Cormack, Clarke and
                Buettcher, 2009): a chunk earns 1 / (60 + rank) from each list
"""
import hashlib
import json
import os
import re

import numpy as np
from nltk.stem.snowball import SnowballStemmer
from rank_bm25 import BM25Okapi

from larkmoss import index

_stem = SnowballStemmer("english").stem
CODE = re.compile(r"lm-[a-z0-9]+(?:-[a-z0-9]+)*")
WORD = re.compile(r"lm-[a-z0-9]+(?:-[a-z0-9]+)*|[a-z0-9]+")
RRF_K = 60          # the 60 in 1 / (60 + rank)
DEPTH = 20          # each list hands in its top twenty


def words(text):
    """Lower case, stems, and a product code ('LM-TC12') kept whole."""
    return [w if CODE.fullmatch(w) else _stem(w) for w in WORD.findall(text.lower())]


def cosine(a, B):
    """a against every row of B: the dot product divided by the two lengths."""
    return (B @ a) / (np.linalg.norm(B, axis=1) * np.linalg.norm(a))


class Search:
    def __init__(self, cut="section", model=index.MODEL):
        self.cut, self.model = cut, model
        self.chunks, self.table = index.load(cut, model)
        self.bm25 = BM25Okapi([words(c["text"]) for c in self.chunks])
        self._cache_path = f"index/emails_{model}.json"
        self._cache = (json.load(open(self._cache_path, encoding="utf-8"))
                       if os.path.exists(self._cache_path) else {})

    def embed_email(self, text):
        key = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        if key not in self._cache:
            self._cache[key] = index.embed([text], self.model)[0].tolist()
            json.dump(self._cache, open(self._cache_path, "w", encoding="utf-8"))
        return np.array(self._cache[key], dtype=np.float32)

    def embed_emails(self, texts):
        """Fill the cache in batches (one call per hundred emails)."""
        keys = [hashlib.sha256(t.encode("utf-8")).hexdigest()[:16] for t in texts]
        todo = [(k, t) for k, t in zip(keys, texts) if k not in self._cache]
        if todo:
            rows = index.embed([t for _, t in todo], self.model)
            for (k, _), r in zip(todo, rows):
                self._cache[k] = r.tolist()
            json.dump(self._cache, open(self._cache_path, "w", encoding="utf-8"))

    def by_meaning(self, text):
        """Every chunk index, nearest first."""
        s = cosine(self.embed_email(text), self.table)
        return [int(i) for i in np.argsort(-s, kind="stable")]

    def by_words(self, text):
        """Only the chunks that share a word with the email, best first."""
        s = self.bm25.get_scores(words(text))
        order = np.argsort(-s, kind="stable")
        return [int(i) for i in order if s[i] > 0]

    def merged(self, text, depth=DEPTH):
        score = {}
        for ranking in (self.by_meaning(text)[:depth], self.by_words(text)[:depth]):
            for rank, i in enumerate(ranking, start=1):
                score[i] = score.get(i, 0) + 1 / (RRF_K + rank)
        return sorted(score, key=lambda i: -score[i])

    def top(self, text, k, how="merged"):
        ranking = {"meaning": self.by_meaning, "words": self.by_words,
                   "merged": self.merged}[how](text)
        return [self.chunks[i] for i in ranking[:k]]
