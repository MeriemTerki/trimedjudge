from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from .backends import make_backend
from .config import ExperimentConfig, JudgeSpec, load_experiment_config
from .io import ROOT, expand_trials, load_items, read_jsonl, write_jsonl
from .judges import build_user_message
from .report import write_report


def trial_key(judge: str, trial: dict) -> str:
    return "|".join(
        [
            judge,
            trial["item_id"],
            trial["version_id"],
            trial["language"],
            trial["evidence"],
        ]
    )


def prompt_fingerprint() -> str:
    from . import prompts

    blob = prompts.JUDGE_SYSTEM + prompts.JUDGE_USER_NO_SOURCE + prompts.JUDGE_USER_WITH_SOURCE
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:12]


def write_manifest(path: Path, cfg: ExperimentConfig, n_trials: int, judges: list[str]) -> None:
    manifest = {
        "experiment": cfg.name,
        "split": cfg.split,
        "seed": cfg.seed,
        "temperature": cfg.temperature,
        "max_tokens": cfg.max_tokens,
        "prompt_sha256_12": prompt_fingerprint(),
        "n_trials_per_judge": n_trials,
        "judges": judges,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "started_at": datetime.now(timezone.utc).isoformat(),
        "note": "Pilot split must not appear in the paper result tables.",
    }
    path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def existing_keys(path: Path) -> set[str]:
    if not path.exists():
        return set()
    # Drop rows that crashed (e.g. out of memory) so they are run again.
    rows = [row for row in read_jsonl(path) if not row.get("error")]
    write_jsonl(path, rows)
    return {trial_key(row["judge"], row) for row in rows}


def select_judges(cfg: ExperimentConfig, names: str | None) -> list[JudgeSpec]:
    if not names:
        return cfg.judges
    wanted = {part.strip() for part in names.split(",") if part.strip()}
    chosen = [j for j in cfg.judges if j.name in wanted]
    missing = wanted - {j.name for j in chosen}
    if missing:
        raise SystemExit(f"Unknown judges in --judges: {sorted(missing)}")
    return chosen


def build_trials(cfg: ExperimentConfig, items: list) -> list:
    evidence_modes = tuple(cfg.raw.get("evidence_modes") or ("no_source", "with_source", "rag"))
    trials = [t for item in items for t in expand_trials(item, evidence_modes=evidence_modes)]
    if "rag" in evidence_modes:
        from .retrieve import rag_passage

        for trial in trials:
            if trial["evidence"] == "rag":
                try:
                    trial["retrieved_passage"] = rag_passage(trial["question"], trial["language"], k=3)
                except Exception as exc:  # noqa: BLE001
                    trial["retrieved_passage"] = ""
                    trial["rag_error"] = repr(exc)
    return trials


def filter_items(items: list, require_clinical: bool, require_native: bool) -> list:
    kept = []
    for item in items:
        review = item.get("review", {})
        if require_clinical and not review.get("clinical_check"):
            continue
        if require_native and not review.get("native_check"):
            continue
        kept.append(item)
    return kept


def run(
    cfg: ExperimentConfig,
    judges: list[JudgeSpec],
    limit: int,
    resume: bool,
    require_clinical: bool = False,
    require_native: bool = False,
) -> Path:
    load_dotenv(ROOT / ".env")
    items = load_items(None if cfg.split == "all" else cfg.split)
    items = filter_items(items, require_clinical, require_native)
    if not items:
        raise SystemExit(
            f"No items for split={cfg.split} "
            f"(require_clinical={require_clinical}, require_native={require_native})"
        )
    trials = build_trials(cfg, items)
    if limit:
        trials = trials[:limit]

    out_dir = ROOT / "results" / cfg.name
    out_dir.mkdir(parents=True, exist_ok=True)
    judgements_path = out_dir / "judgements.jsonl"
    write_manifest(out_dir / "manifest.json", cfg, len(trials), [j.name for j in judges])

    done = existing_keys(judgements_path) if resume else set()
    if not resume and judgements_path.exists():
        judgements_path.unlink()

    print(
        f"{len(items)} items | {len(trials)} trials | {len(judges)} judges | "
        f"out={out_dir}"
    )

    n_written = 0
    with judgements_path.open("a", encoding="utf-8") as handle:
        for spec in judges:
            backend = make_backend(spec, cfg.temperature, cfg.max_tokens)
            for trial in trials:
                key = trial_key(spec.name, trial)
                if key in done:
                    continue
                user_message = build_user_message(trial)
                started = time.perf_counter()
                parsed = None
                error = ""
                try:
                    from .backends import parsed_call

                    parsed = parsed_call(backend, trial, user_message)
                except Exception as exc:  # noqa: BLE001 — log and continue for research runs
                    error = repr(exc)
                    parsed = {"verdict": "INVALID", "reason": "", "parse_ok": False, "raw": ""}
                row = {
                    **trial,
                    "judge": spec.name,
                    "backend": spec.backend,
                    "model": spec.model or spec.backend,
                    "latency_s": round(time.perf_counter() - started, 3),
                    "run_at": datetime.now(timezone.utc).isoformat(),
                    "error": error,
                    **parsed,
                }
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                handle.flush()
                n_written += 1
                print(
                    f"{spec.name} {trial['item_id']} {trial['version_id']} "
                    f"{trial['language']} {trial['evidence']} -> {row['verdict']}"
                )

    print(f"Wrote {n_written} new rows to {judgements_path}")
    write_report(judgements_path, out_dir, bootstrap_resamples=cfg.bootstrap_resamples, seed=cfg.seed)
    return judgements_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Run SEDL judges and score.")
    parser.add_argument("--config", default="", help="Path to configs/experiment.yaml")
    parser.add_argument("--split", default="", help="Override split (pilot|eval|all)")
    parser.add_argument("--judges", default="", help="Comma-separated judge names from config")
    parser.add_argument("--limit", type=int, default=0, help="Cap trials per judge (debug)")
    parser.add_argument("--no-resume", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--require-clinical",
        action="store_true",
        help="Use only items with review.clinical_check=true (paper eval).",
    )
    parser.add_argument(
        "--require-native",
        action="store_true",
        help="Use only items with review.native_check=true.",
    )
    args = parser.parse_args()

    cfg_path = Path(args.config) if args.config else None
    cfg = load_experiment_config(cfg_path)
    if args.split:
        cfg.split = args.split
    judges = select_judges(cfg, args.judges or None)

    if args.dry_run:
        items = load_items(None if cfg.split == "all" else cfg.split)
        items = filter_items(items, args.require_clinical, args.require_native)
        trials = build_trials(cfg, items)
        print(f"{len(items)} items, {len(trials)} trials, judges={[j.name for j in judges]}")
        print("\n--- example prompt ---\n")
        print("SYSTEM:", __import__("sedl.prompts", fromlist=["JUDGE_SYSTEM"]).JUDGE_SYSTEM)
        print()
        print(build_user_message(trials[0]))
        return

    run(
        cfg,
        judges,
        limit=args.limit,
        resume=not args.no_resume,
        require_clinical=args.require_clinical,
        require_native=args.require_native,
    )


if __name__ == "__main__":
    main()