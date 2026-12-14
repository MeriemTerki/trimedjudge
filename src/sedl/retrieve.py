"""BM25 retrieval over the WHO chunk corpus (stdlib + numpy)."""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from functools import lru_cache

from .io import ROOT, read_jsonl

TOKEN = re.compile(r"[\w\u0600-\u06FF]+", re.UNICODE)


def tokenize(text: str) -> list[str]:
    return [t.casefold() for t in TOKEN.findall(text or "")]


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.toks = [tokenize(d) for d in docs]
        self.avgdl = sum(len(t) for t in self.toks) / max(len(self.toks), 1)
        df: dict[str, int] = defaultdict(int)
        for toks in self.toks:
            for term in set(toks):
                df[term] += 1
        n = len(docs)
        self.idf = {t: math.log(1 + (n - df[t] + 0.5) / (df[t] + 0.5)) for t in df}

    def score(self, query: str, idx: int) -> float:
        q = tokenize(query)
        tf = Counter(self.toks[idx])
        dl = len(self.toks[idx]) or 1
        s = 0.0
        for term in q:
            if term not in tf:
                continue
            freq = tf[term]
            s += self.idf.get(term, 0.0) * (freq * (self.k1 + 1)) / (
                freq + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
            )
        return s

    def topk(self, query: str, k: int = 3) -> list[tuple[int, float]]:
        scored = [(i, self.score(query, i)) for i in range(len(self.docs))]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:k]


@lru_cache(maxsize=4)
def _index(language: str) -> tuple[BM25, tuple]:
    path = ROOT / "data" / "corpus" / "who_chunks.jsonl"
    rows = [r for r in read_jsonl(path) if r["language"] == language]
    return BM25([r["text"] for r in rows]), tuple(rows)


def retrieve(question: str, language: str, k: int = 3) -> list[dict]:
    bm25, rows = _index(language)
    hits = []
    for idx, score in bm25.topk(question, k=k):
        row = dict(rows[idx])
        row["score"] = round(float(score), 4)
        hits.append(row)
    return hits


def rag_passage(question: str, language: str, k: int = 3) -> str:
    hits = retrieve(question, language, k=k)
    return "\n".join(h["text"] for h in hits)
