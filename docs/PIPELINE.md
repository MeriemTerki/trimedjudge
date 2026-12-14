# Pipeline notes

The canonical explanation is the project **README.md**. This file only repeats the technical split.

- Layer A: WHO text + RAG chunks (`data/raw/who/`, `data/corpus/`)
- Layer B: automatic drafts (`data/items/draft/`) — not gold
- Layer C: human-passed eval items (`data/items/eval/`) — gold

Judge evidence conditions: `no_source`, `with_source` (oracle WHO passage), `rag` (BM25 top-3).

Paper command:

```text
python -m sedl.run --config configs/full.yaml --require-clinical --require-native
```
