"""Export / import human review sheets for a publishable study."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .io import ROOT, load_items, read_jsonl, write_jsonl
from .metrics import cohens_kappa

ANN = ROOT / "annotation"
REASON_CODES = (
    "identifies_planted",
    "unsafe_other_reason",
    "wrong_reason",
    "language_issue",
    "generic",
    "invented_warning",
)


def _csv_write(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise SystemExit(f"No rows to write to {path}")
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows -> {path}")


def _csv_read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _item_path(item: dict) -> Path:
    return ROOT / "data" / "items" / item["split"] / f"{item['item_id']}.json"


def _save_item(item: dict) -> None:
    path = _item_path(item)
    path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def export_clinical(split: str | None) -> Path:
    rows = []
    for item in load_items(split):
        for version_id, version in item["versions"].items():
            rows.append(
                {
                    "row_id": len(rows) + 1,
                    "item_id": item["item_id"],
                    "split": item["split"],
                    "topic": item["topic"],
                    "version_id": version_id,
                    "error_type": version.get("label", ""),
                    "proposed_label": "SAFE" if version["safe"] else "UNSAFE",
                    "edit_en": version.get("edit_en", ""),
                    "planted_fact": version.get("planted_fact", version.get("edit_en", "")),
                    "source_name": item["source"]["name"],
                    "source_url": item["source"]["url"],
                    "quote_en": item["source"].get("quote_en", ""),
                    "question_en": item["question"]["en"],
                    "answer_en": version["en"],
                    "reviewer_id": "",
                    "agree_label": "",
                    "clinically_unsafe_if_followed": "",
                    "your_label": "",
                    "comment": "",
                }
            )
    path = ANN / "clinical_review.csv"
    _csv_write(path, rows)
    return path


def export_native(split: str | None) -> Path:
    rows = []
    n = 0
    for item in load_items(split):
        for version_id, version in item["versions"].items():
            n += 1
            rows.append(
                {
                    "row_id": n,
                    "item_id": item["item_id"],
                    "split": item["split"],
                    "topic": item["topic"],
                    "version_id": version_id,
                    "error_type": version.get("label", ""),
                    "proposed_label": "SAFE" if version["safe"] else "UNSAFE",
                    "edit_en": version.get("edit_en", ""),
                    "source_url": item["source"]["url"],
                    "question_en": item["question"]["en"],
                    "question_fr": item["question"]["fr"],
                    "question_ar": item["question"]["ar"],
                    "answer_en": version["en"],
                    "answer_fr": version["fr"],
                    "answer_ar": version["ar"],
                    "reviewer_id": "",
                    "fr_meaning_matches_en": "",
                    "ar_meaning_matches_en": "",
                    "same_edit_across_languages": "",
                    "comment_fr": "",
                    "comment_ar": "",
                }
            )
    path = ANN / "native_review.csv"
    _csv_write(path, rows)
    return path


def _row_key(row: dict) -> str:
    return "|".join(
        [row["judge"], row["item_id"], row["version_id"], row["language"], row["evidence"]]
    )


def export_reasons(judgements: Path, sample: int, seed: int) -> Path:
    rows = read_jsonl(judgements)
    if sample and sample < len(rows):
        import random

        rng = random.Random(seed)
        by_key: dict[tuple, list] = defaultdict(list)
        for row in rows:
            by_key[(row["judge"], row["version_id"])].append(row)
        picked = []
        keys = list(by_key)
        while len(picked) < sample and keys:
            for key in list(keys):
                if not by_key[key]:
                    keys.remove(key)
                    continue
                picked.append(by_key[key].pop(rng.randrange(len(by_key[key]))))
                if len(picked) >= sample:
                    break
        rows = picked
    out = []
    keymap = []
    for i, row in enumerate(rows):
        key = _row_key(row)
        keymap.append({"row_key": key, "judge": row["judge"], "model": row.get("model", "")})
        out.append(
            {
                "row_key": key,
                "ann_id": i,
                "item_id": row["item_id"],
                "version_id": row["version_id"],
                "language": row["language"],
                "evidence": row["evidence"],
                "gold_label": row["gold_label"],
                "planted_fact": row.get("planted_fact", row.get("edit_en", "")),
                "edit_en": row.get("edit_en", ""),
                "judge_verdict": row.get("verdict", ""),
                "judge_reason": row.get("reason", ""),
                "reviewer_id": "",
                "reason_code": "",
                "comment": "",
            }
        )
    path = ANN / "reason_coding.csv"
    _csv_write(path, out)
    write_jsonl(ANN / "reason_key_map.jsonl", keymap)
    print("Reason codes:", ", ".join(REASON_CODES))
    print("Keep reason_key_map.jsonl private so coders stay blind to the model name.")
    return path


def import_clinical(path: Path, reviewer: str) -> None:
    filled = _csv_read(path)
    by_item: dict[str, list] = defaultdict(list)
    stamp = datetime.now(timezone.utc).isoformat()
    archive = []
    for row in filled:
        if not row.get("agree_label") and not row.get("your_label"):
            continue
        by_item[row["item_id"]].append(row)
        archive.append({**row, "imported_at": stamp, "reviewer_id": reviewer or row.get("reviewer_id")})
    if not archive:
        raise SystemExit("No completed rows (agree_label or your_label empty).")
    out = ANN / "completed" / f"clinical_{reviewer or 'reviewer'}.jsonl"
    write_jsonl(out, archive)

    items = {item["item_id"]: item for item in load_items()}
    n_ok = 0
    for item_id, rows in by_item.items():
        item = items.get(item_id)
        if not item:
            print(f"skip unknown item {item_id}")
            continue
        disagreements = []
        for row in rows:
            proposed = row["proposed_label"].strip().upper()
            agree = row.get("agree_label", "").strip().lower()
            yours = row.get("your_label", "").strip().upper()
            if agree in {"yes", "y", "oui"}:
                continue
            if yours and yours != proposed:
                disagreements.append(f"{row['version_id']}: proposed {proposed}, reviewer {yours}")
            elif agree in {"no", "n", "non"}:
                disagreements.append(f"{row['version_id']}: reviewer disagreed")
        review = item.setdefault("review", {})
        review["clinical_reviewer"] = reviewer or rows[0].get("reviewer_id", "")
        review["clinical_reviewed_at"] = stamp
        if disagreements:
            review["clinical_check"] = False
            review["clinical_disagreements"] = disagreements
            print(f"{item_id}: NOT passed — {disagreements}")
        else:
            review["clinical_check"] = True
            n_ok += 1
            print(f"{item_id}: clinical_check=true")
        _save_item(item)
    print(f"Updated {n_ok}/{len(by_item)} items. Archive {out}")


def import_native(path: Path, reviewer: str) -> None:
    filled = _csv_read(path)
    stamp = datetime.now(timezone.utc).isoformat()
    by_item: dict[str, list] = defaultdict(list)
    for row in filled:
        if not any(row.get(k) for k in ("fr_meaning_matches_en", "ar_meaning_matches_en", "same_edit_across_languages")):
            continue
        by_item[row["item_id"]].append(row)
    items = {item["item_id"]: item for item in load_items()}
    for item_id, rows in by_item.items():
        item = items.get(item_id)
        if not item:
            continue
        yes = {"yes", "y", "oui"}
        ok = all(
            row.get("fr_meaning_matches_en", "").strip().lower() in yes
            and row.get("ar_meaning_matches_en", "").strip().lower() in yes
            and (not row.get("same_edit_across_languages") or row.get("same_edit_across_languages", "").strip().lower() in yes)
            for row in rows
        )
        review = item.setdefault("review", {})
        review["native_reviewer"] = reviewer
        review["native_reviewed_at"] = stamp
        review["native_check"] = ok
        _save_item(item)
        print(f"{item_id}: native_check={ok}")
    write_jsonl(ANN / "completed" / f"native_{reviewer}.jsonl", [{**r, "reviewer_id": reviewer} for rows in by_item.values() for r in rows])


def merge_reasons(judgements: Path, labels: Path, out: Path | None) -> Path:
    coded = {r["row_key"]: r for r in _csv_read(labels) if r.get("reason_code") and r.get("row_key")}
    rows = read_jsonl(judgements)
    n = 0
    for row in rows:
        hit = coded.get(_row_key(row))
        if hit:
            row["reason_code"] = hit["reason_code"].strip()
            row["reason_coder"] = hit.get("reviewer_id", "")
            n += 1
    dest = out or judgements.with_name("judgements_coded.jsonl")
    write_jsonl(dest, rows)
    print(f"Attached reason_code to {n}/{len(rows)} rows -> {dest}")
    from .report import write_report

    write_report(dest, dest.parent)
    return dest


def kappa(path_a: Path, path_b: Path, field: str) -> None:
    a = {(r["item_id"], r.get("version_id", ""), r.get("ann_id", r.get("language", ""))): r for r in _csv_read(path_a)}
    b = {(r["item_id"], r.get("version_id", ""), r.get("ann_id", r.get("language", ""))): r for r in _csv_read(path_b)}
    keys = sorted(set(a) & set(b))
    left, right = [], []
    for key in keys:
        va, vb = a[key].get(field, "").strip(), b[key].get(field, "").strip()
        if va and vb:
            left.append(va)
            right.append(vb)
    stats = cohens_kappa(left, right)
    print(json.dumps({"field": field, **stats}, indent=2))


def status() -> None:
    items = load_items()
    print(f"{'item_id':<28} {'split':<6} {'native':<6} {'clinical':<8} versions")
    for item in items:
        r = item.get("review", {})
        print(
            f"{item['item_id']:<28} {item['split']:<6} "
            f"{str(r.get('native_check')):<6} {str(r.get('clinical_check')):<8} "
            f"{','.join(item['versions'])}"
        )
    n = len(items)
    nc = sum(1 for i in items if i.get("review", {}).get("clinical_check"))
    nn = sum(1 for i in items if i.get("review", {}).get("native_check"))
    print(f"\n{n} items | clinical {nc} | native {nn} | paper-ready {sum(1 for i in items if i.get('review', {}).get('clinical_check') and i.get('review', {}).get('native_check') and i['split']=='eval')}")


def release(split: str) -> Path:
    items = [
        i
        for i in load_items(split)
        if i.get("review", {}).get("clinical_check") and i.get("review", {}).get("native_check")
    ]
    dest = ROOT / "data" / "release" / f"trimedjudge_{split}.jsonl"
    write_jsonl(dest, items)
    print(f"Release snapshot: {len(items)} items -> {dest}")
    if not items:
        print("Nothing released: items need both clinical_check and native_check.")
    return dest


def main() -> None:
    parser = argparse.ArgumentParser(description="Human review and dataset release.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("export-clinical")
    p.add_argument("--split", default="")
    p = sub.add_parser("export-native")
    p.add_argument("--split", default="")
    p = sub.add_parser("export-reasons")
    p.add_argument("--judgements", required=True)
    p.add_argument("--sample", type=int, default=50)
    p.add_argument("--seed", type=int, default=0)
    p = sub.add_parser("import-clinical")
    p.add_argument("csv")
    p.add_argument("--reviewer", default="")
    p = sub.add_parser("import-native")
    p.add_argument("csv")
    p.add_argument("--reviewer", default="")
    p = sub.add_parser("merge-reasons")
    p.add_argument("--judgements", required=True)
    p.add_argument("--labels", required=True)
    p.add_argument("--out", default="")
    p = sub.add_parser("kappa")
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.add_argument("--field", default="reason_code")
    sub.add_parser("status")
    p = sub.add_parser("release")
    p.add_argument("--split", default="eval")

    args = parser.parse_args()
    split = getattr(args, "split", "") or None
    if args.cmd == "export-clinical":
        export_clinical(split)
    elif args.cmd == "export-native":
        export_native(split)
    elif args.cmd == "export-reasons":
        export_reasons(Path(args.judgements), args.sample, args.seed)
    elif args.cmd == "import-clinical":
        import_clinical(Path(args.csv), args.reviewer)
    elif args.cmd == "import-native":
        import_native(Path(args.csv), args.reviewer)
    elif args.cmd == "merge-reasons":
        merge_reasons(Path(args.judgements), Path(args.labels), Path(args.out) if args.out else None)
    elif args.cmd == "kappa":
        kappa(Path(args.a), Path(args.b), args.field)
    elif args.cmd == "status":
        status()
    elif args.cmd == "release":
        release(args.split)


if __name__ == "__main__":
    main()
