"""Lightweight TF-IDF retriever, pure standard library.

Why TF-IDF first: no API key, no cost, fully explainable in an interview,
and a strong baseline for keyword heavy control text. The interface is
small so sentence embeddings can replace it later without changing the
rest of the system.
"""
import math
import re
from collections import Counter

STOP = set("the a an and or of to in for on with is are was were be by at from as it this that we our".split())


def tokenize(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP and len(t) > 2]


class TfidfRetriever:
    def __init__(self, docs):
        self.docs = docs
        self.doc_tokens = [tokenize(d["text"]) for d in docs]
        n = len(docs)
        df = Counter()
        for toks in self.doc_tokens:
            df.update(set(toks))
        self.idf = {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}
        self.doc_vecs = [self._vec(toks) for toks in self.doc_tokens]

    def _vec(self, toks):
        tf = Counter(toks)
        vec = {t: (1 + math.log(c)) * self.idf.get(t, 0.0) for t, c in tf.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, query, k=5):
        qv = self._vec(tokenize(query))
        scored = []
        for doc, dv in zip(self.docs, self.doc_vecs):
            score = sum(qv.get(t, 0.0) * w for t, w in dv.items())
            scored.append((score, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [(round(s, 4), d) for s, d in scored[:k] if s > 0]
