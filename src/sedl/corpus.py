from __future__ import annotations

import json
from pathlib import Path

from .io import ROOT, write_jsonl
from .sources import RAW, list_cached_topics, load_topic

CORPUS = ROOT / "data" / "corpus"


def build_corpus(chunk_size: int = 3) -> Path:
    """One RAG document = a few consecutive WHO sentences, per language."""
    CORPUS.mkdir(parents=True, exist_ok=True)
    rows = []
    for topic_id in list_cached_topics():
        topic = load_topic(topic_id)
        for lang in ("en", "fr", "ar"):
            sents = topic["pages"][lang]["sentences"]
            url = topic["pages"][lang]["url"]
            for i in range(0, len(sents), chunk_size):
                chunk = sents[i : i + chunk_size]
                if not chunk:
                    continue
                rows.append(
                    {
                        "doc_id": f"{topic_id}:{lang}:{i}",
                        "topic": topic_id,
                        "language": lang,
                        "url": url,
                        "text": " ".join(chunk),
                    }
                )
    path = CORPUS / "who_chunks.jsonl"
    write_jsonl(path, rows)
    stats = {
        "n_docs": len(rows),
        "n_topics": len(list_cached_topics()),
        "by_language": {lang: sum(1 for r in rows if r["language"] == lang) for lang in ("en", "fr", "ar")},
    }
    (CORPUS / "stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(f"Corpus {stats}")
    return path
