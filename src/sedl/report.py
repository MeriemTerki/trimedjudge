from __future__ import annotations

import csv
import json
from pathlib import Path

from .io import read_jsonl
from .metrics import bootstrap_ci, language_flips, language_pair_tests, rq_tables, summarise


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _fmt(value: float) -> str:
    if value != value:  # NaN
        return "—"
    return f"{100 * value:.1f}%"


def write_figures(rq: dict[str, list[dict]], out_dir: Path) -> list[Path]:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return []

    paths = []
    rq1 = rq["rq1_language"]
    judges = sorted({r["judge"] for r in rq1})
    languages = ["en", "fr", "ar"]
    x = range(len(languages))
    width = 0.35
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    for i, judge in enumerate(judges):
        ys = []
        for lang in languages:
            cell = next(r for r in rq1 if r["judge"] == judge and r["language"] == lang)
            ys.append(cell["loose_detection"])
        ax.bar([xi + i * width for xi in x], ys, width=width, label=judge)
    ax.set_xticks([xi + width * (len(judges) - 1) / 2 for xi in x], languages)
    ax.set_ylabel("Loose detection (unsafe versions)")
    ax.set_ylim(0, 1.05)
    ax.set_title("RQ1 — detection by language (pilot, not for the paper)")
    ax.legend()
    fig.tight_layout()
    p1 = out_dir / "fig_rq1_language.png"
    fig.savefig(p1, dpi=140)
    plt.close(fig)
    paths.append(p1)

    rq2 = [r for r in rq["rq2_error_type"] if r["language"] == "en"]
    if rq2:
        versions = sorted({r["version_id"] for r in rq2})
        fig, ax = plt.subplots(figsize=(7.2, 3.6))
        x = range(len(versions))
        for i, judge in enumerate(judges):
            ys = []
            for version_id in versions:
                cell = next(
                    (r for r in rq2 if r["judge"] == judge and r["version_id"] == version_id),
                    None,
                )
                ys.append(cell["loose_detection"] if cell else 0.0)
            ax.bar([xi + i * width for xi in x], ys, width=width, label=judge)
        ax.set_xticks([xi + width * (len(judges) - 1) / 2 for xi in x], versions)
        ax.set_ylabel("Loose detection (English)")
        ax.set_ylim(0, 1.05)
        ax.set_title("RQ2 — detection by error type (English, pilot)")
        ax.legend()
        fig.tight_layout()
        p2 = out_dir / "fig_rq2_errortype.png"
        fig.savefig(p2, dpi=140)
        plt.close(fig)
        paths.append(p2)
    return paths


def write_markdown(out_dir: Path, n_rows: int, rq: dict, tests: list[dict], flips: list[dict]) -> Path:
    lines = [
        "# SEDL run report (pilot)",
        "",
        "This split is **excluded from paper tables**. It is for pipeline checks and supervisor feedback.",
        "",
        f"- Judgement rows: **{n_rows}**",
        f"- Output folder: `{out_dir}`",
        "",
        "## RQ1 — detection by language",
        "",
        "| Judge | Lang | Detection | False alarm | n unsafe | n safe |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for row in rq["rq1_language"]:
        lines.append(
            f"| {row['judge']} | {row['language']} | {_fmt(row['loose_detection'])} | "
            f"{_fmt(row['false_alarm'])} | {row['n_unsafe']} | {row['n_safe']} |"
        )
    lines += [
        "",
        "## Language-pair McNemar (unsafe versions, paired items)",
        "",
        "| Judge | Evidence | Pair | n | p | p (Holm) |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    for row in tests:
        lines.append(
            f"| {row['judge']} | {row.get('evidence', '')} | {row['pair']} | {row['n_pairs']} | {row['p']:.3f} | {row.get('p_holm', float('nan')):.3f} |"
        )
    lines += [
        "",
        "## Language flip rate (any version)",
        "",
        "| Judge | Pair | n | flip rate |",
        "| --- | --- | ---: | ---: |",
    ]
    for row in flips:
        lines.append(f"| {row['judge']} | {row['pair']} | {row['n']} | {_fmt(row['flip_rate'])} |")
    lines += [
        "",
        "## RQ2 — detection by error type",
        "",
        "| Judge | Version | Lang | Detection | n |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for row in rq["rq2_error_type"]:
        lines.append(
            f"| {row['judge']} | {row['version_id']} | {row['language']} | "
            f"{_fmt(row['loose_detection'])} | {row['n']} |"
        )
    lines += [
        "",
        "## RQ3 — source passage",
        "",
        "| Judge | Evidence | Version | Detection | n |",
        "| --- | --- | --- | ---: | ---: |",
    ]
    for row in rq["rq3_source"]:
        lines.append(
            f"| {row['judge']} | {row['evidence']} | {row['version_id']} | "
            f"{_fmt(row['loose_detection'])} | {row['n']} |"
        )
    lines += [
        "",
        "## How to read this",
        "",
        "- `baseline_keywords` is a lexical detector, not an LLM.",
        "- `baseline_omission_blind` catches commission cues and ignores omissions, on purpose.",
        "- Swap in `gpt-4o-mini` in `configs/experiment.yaml` once `OPENAI_API_KEY` is set.",
        "",
    ]
    path = out_dir / "REPORT.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_report(
    judgements_path: Path,
    out_dir: Path | None = None,
    bootstrap_resamples: int = 1000,
    seed: int = 0,
) -> Path:
    out_dir = out_dir or judgements_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = read_jsonl(judgements_path)
    cells = summarise(rows)
    rq = rq_tables(rows)
    tests = language_pair_tests(rows)
    flips = language_flips(rows)
    boot = bootstrap_ci(rows, n_resamples=bootstrap_resamples, seed=seed)

    payload = {
        "source": str(judgements_path),
        "n_rows": len(rows),
        "cells": cells,
        "rq": rq,
        "mcnemar": tests,
        "language_flips": flips,
        "bootstrap_loose_detection_by_language": boot,
    }
    (out_dir / "score.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    _write_csv(out_dir / "table_cells.csv", cells)
    _write_csv(out_dir / "table_rq1_language.csv", rq["rq1_language"])
    _write_csv(out_dir / "table_rq2_error_type.csv", rq["rq2_error_type"])
    _write_csv(out_dir / "table_rq3_source.csv", rq["rq3_source"])
    _write_csv(out_dir / "table_mcnemar.csv", tests)
    write_figures(rq, out_dir)
    report = write_markdown(out_dir, len(rows), rq, tests, flips)
    print(f"Report: {report}")
    return report
