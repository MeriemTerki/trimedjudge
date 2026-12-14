"""One entry point for the full research pipeline."""

from __future__ import annotations

import argparse
import json

from .annotate import export_clinical, export_native, status as review_status
from .corpus import build_corpus
from .draft import draft_all
from .io import ROOT, load_items
from .sources import fetch_who, list_cached_topics, refresh_text_from_html
from .validate_items import validate


def cmd_fetch(limit: int) -> None:
    fetch_who(limit=limit)


def cmd_corpus() -> None:
    if not list_cached_topics():
        raise SystemExit("No cached WHO pages. Run: python -m sedl.pipeline fetch")
    refresh_text_from_html()
    build_corpus()


def cmd_draft(max_per_topic: int) -> None:
    if not list_cached_topics():
        raise SystemExit("No cached WHO pages. Run: python -m sedl.pipeline fetch")
    refresh_text_from_html()
    draft_all(max_per_topic=max_per_topic)
    items = load_items("draft")
    errors = [e for item in items for e in validate(item)]
    print(f"Draft items: {len(items)}; validator issues: {len(errors)}")
    for err in errors[:20]:
        print(" ", err)


def cmd_status() -> None:
    topics = list_cached_topics()
    drafts = load_items("draft")
    evals = load_items("eval")
    pilots = load_items("pilot")
    corpus = ROOT / "data" / "corpus" / "stats.json"
    print("=== TriMedJudge pipeline status ===")
    print(f"WHO topics cached (EN+FR+AR): {len(topics)}")
    print(f"Pilot items: {len(pilots)}")
    print(f"Draft items (automatic, not gold): {len(drafts)}")
    print(f"Eval items: {len(evals)}")
    if corpus.exists():
        print("RAG corpus:", corpus.read_text(encoding="utf-8"))
    review_status()
    n_answers = 0
    for item in drafts + evals:
        n_answers += len(item["versions"]) * 3
    print(f"Draft+eval answers (versions × 3 langs): {n_answers}")
    print("Gold for the paper = eval items with native_check and clinical_check.")


def cmd_promote() -> None:
    """Copy human-passed drafts into data/items/eval as gold candidates."""
    dest = ROOT / "data" / "items" / "eval"
    dest.mkdir(parents=True, exist_ok=True)
    n = 0
    for item in load_items("draft"):
        review = item.get("review", {})
        if not (review.get("clinical_check") and review.get("native_check")):
            continue
        item = dict(item)
        item["split"] = "eval"
        item["item_id"] = item["item_id"].replace("draft_", "eval_", 1)
        path = dest / f"{item['item_id']}.json"
        path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        n += 1
    print(f"Promoted {n} items to {dest}")


def cmd_export_review() -> None:
    export_clinical("draft")
    export_native("draft")
    print("Send annotation/*.csv plus docs/CLINICAL_REVIEW.md and docs/NATIVE_REVIEW.md")


def main() -> None:
    parser = argparse.ArgumentParser(description="TriMedJudge research pipeline")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("fetch", help="Download WHO fact sheets in EN/FR/AR")
    p.add_argument("--limit", type=int, default=0, help="Only first N catalog topics")
    sub.add_parser("corpus", help="Build multilingual RAG chunks from cached WHO text")
    p = sub.add_parser("draft", help="Auto-draft items from WHO safety sentences")
    p.add_argument("--max-per-topic", type=int, default=6)
    sub.add_parser("status")
    sub.add_parser("export-review")
    sub.add_parser("promote", help="Move clinically+natively checked drafts into eval/")
    p = sub.add_parser("all", help="fetch + corpus + draft + export-review")
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--max-per-topic", type=int, default=6)
    args = parser.parse_args()
    if args.cmd == "fetch":
        cmd_fetch(args.limit)
    elif args.cmd == "corpus":
        cmd_corpus()
    elif args.cmd == "draft":
        cmd_draft(args.max_per_topic)
    elif args.cmd == "status":
        cmd_status()
    elif args.cmd == "export-review":
        cmd_export_review()
    elif args.cmd == "promote":
        cmd_promote()
    elif args.cmd == "all":
        cmd_fetch(args.limit)
        cmd_corpus()
        cmd_draft(args.max_per_topic)
        cmd_export_review()
        cmd_status()


if __name__ == "__main__":
    main()
