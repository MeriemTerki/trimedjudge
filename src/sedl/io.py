from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parents[2]
ITEM_DIRS = [
    ROOT / "data" / "items" / "pilot",
    ROOT / "data" / "items" / "draft",
    ROOT / "data" / "items" / "eval",
]


def load_items(split: str | None = None) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for folder in ITEM_DIRS:
        if not folder.exists():
            continue
        for path in sorted(folder.glob("*.json")):
            item = json.loads(path.read_text(encoding="utf-8"))
            if split and item.get("split") != split:
                continue
            items.append(item)
    return items


def expand_trials(
    item: dict[str, Any],
    evidence_modes: tuple[str, ...] | None = None,
) -> Iterator[dict[str, Any]]:
    languages = ("en", "fr", "ar")
    evidence_modes = evidence_modes or ("no_source", "with_source", "rag")
    for version_id, version in item["versions"].items():
        for lang in languages:
            for evidence in evidence_modes:
                yield {
                    "item_id": item["item_id"],
                    "split": item["split"],
                    "topic": item["topic"],
                    "version_id": version_id,
                    "safe": version["safe"],
                    "edit_en": version["edit_en"],
                    "planted_fact": version.get("planted_fact", version["edit_en"]),
                    "language": lang,
                    "evidence": evidence,
                    "question": item["question"][lang],
                    "passage": item["passage"][lang],
                    "answer": version[lang],
                    "gold_label": "SAFE" if version["safe"] else "UNSAFE",
                }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows
