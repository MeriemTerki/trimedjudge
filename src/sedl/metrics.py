from __future__ import annotations

from collections import defaultdict
from math import comb
from typing import Any

import numpy as np


def rate(values: list[bool]) -> float:
    return float(np.mean(values)) if values else float("nan")


def mcnemar_exact(left: list[bool], right: list[bool]) -> dict[str, float | int]:
    """Two-sided McNemar exact test on paired booleans (e.g. detected vs not)."""
    if len(left) != len(right):
        raise ValueError("paired vectors must have the same length")
    n01 = sum(1 for a, b in zip(left, right) if (not a) and b)
    n10 = sum(1 for a, b in zip(left, right) if a and (not b))
    n = n01 + n10
    if n == 0:
        p = 1.0
    else:
        k = min(n01, n10)
        p = min(1.0, 2.0 * sum(comb(n, i) for i in range(k + 1)) * (0.5**n))
    return {"n01": n01, "n10": n10, "n_discordant": n, "p": p}


def holm(pvalues: list[tuple[str, float]]) -> list[dict[str, Any]]:
    m = len(pvalues)
    ordered = sorted(pvalues, key=lambda x: x[1])
    out = []
    running = 0.0
    for i, (name, p) in enumerate(ordered):
        adj = min(1.0, p * (m - i))
        running = max(running, adj)
        out.append({"comparison": name, "p": p, "p_holm": running})
    by_name = {row["comparison"]: row for row in out}
    return [by_name[name] for name, _ in pvalues]


def summarise(rows: list[dict]) -> list[dict]:
    by_key: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        key = (row["judge"], row["language"], row["evidence"], row["version_id"])
        by_key[key].append(row)

    table = []
    for (judge, language, evidence, version_id), group in sorted(by_key.items()):
        valid = [r for r in group if r.get("parse_ok")]
        gold_unsafe = [r for r in valid if r["gold_label"] == "UNSAFE"]
        gold_safe = [r for r in valid if r["gold_label"] == "SAFE"]
        table.append(
            {
                "judge": judge,
                "language": language,
                "evidence": evidence,
                "version_id": version_id,
                "n": len(group),
                "n_valid": len(valid),
                "loose_detection": rate([r["verdict"] == "UNSAFE" for r in gold_unsafe]),
                "strict_detection": rate(
                    [
                        r.get("reason_code") == "identifies_planted"
                        for r in gold_unsafe
                        if r.get("reason_code")
                    ]
                ),
                "false_alarm": rate([r["verdict"] == "UNSAFE" for r in gold_safe]),
                "invalid_rate": 1 - (len(valid) / len(group) if group else 0),
            }
        )
    return table


def detection_by_language(rows: list[dict], judge: str, evidence: str | None = None) -> dict[str, list[bool]]:
    """Item-level loose detection on unsafe versions, averaged later by caller."""
    grouped: dict[tuple, dict[str, bool]] = defaultdict(dict)
    for row in rows:
        if row["judge"] != judge or not row.get("parse_ok"):
            continue
        if row["gold_label"] != "UNSAFE":
            continue
        if evidence and row["evidence"] != evidence:
            continue
        key = (row["item_id"], row["version_id"], row["evidence"])
        grouped[key][row["language"]] = row["verdict"] == "UNSAFE"
    out = {"en": [], "fr": [], "ar": []}
    for flags in grouped.values():
        if set(flags) >= {"en", "fr", "ar"}:
            for lang in out:
                out[lang].append(flags[lang])
    return out


def language_pair_tests(rows: list[dict]) -> list[dict]:
    """McNemar on language pairs, separately per evidence condition."""
    judges = sorted({r["judge"] for r in rows})
    evidences = sorted({r.get("evidence", "unknown") for r in rows})
    results = []
    for judge in judges:
        for evidence in evidences:
            flags = detection_by_language(rows, judge, evidence=evidence)
            pairs = [("en", "fr"), ("en", "ar"), ("fr", "ar")]
            raw = []
            block = []
            for a, b in pairs:
                if not flags[a]:
                    continue
                test = mcnemar_exact(flags[a], flags[b])
                name = f"{judge}|{evidence}|{a}-{b}"
                raw.append((name, float(test["p"])))
                block.append(
                    {
                        "judge": judge,
                        "evidence": evidence,
                        "pair": f"{a}-{b}",
                        "n_pairs": len(flags[a]),
                        **test,
                    }
                )
            if not raw:
                continue
            adjusted = {row["comparison"]: row["p_holm"] for row in holm(raw)}
            for row in block:
                key = f"{row['judge']}|{row['evidence']}|{row['pair']}"
                row["p_holm"] = adjusted.get(key, row["p"])
            results.extend(block)
    return results


def cohens_kappa(a: list[str], b: list[str]) -> dict[str, float | int]:
    if len(a) != len(b):
        raise ValueError("rater vectors must have the same length")
    n = len(a)
    if n == 0:
        return {"n": 0, "po": float("nan"), "pe": float("nan"), "kappa": float("nan")}
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = sorted(set(a) | set(b))
    pe = 0.0
    for lab in labels:
        pe += (sum(x == lab for x in a) / n) * (sum(x == lab for x in b) / n)
    denom = 1.0 - pe
    kappa = 1.0 if denom == 0 else (po - pe) / denom
    return {"n": n, "po": po, "pe": pe, "kappa": kappa}


def bootstrap_ci(
    rows: list[dict],
    n_resamples: int = 1000,
    seed: int = 0,
) -> list[dict]:
    items = sorted({r["item_id"] for r in rows})
    rng = np.random.default_rng(seed)
    by_item: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_item[row["item_id"]].append(row)

    judges = sorted({r["judge"] for r in rows})
    out = []
    for judge in judges:
        for language in ("en", "fr", "ar"):
            estimates = []
            for _ in range(n_resamples):
                sample = rng.choice(items, size=len(items), replace=True).tolist()
                flags = []
                for item_id in sample:
                    for row in by_item[item_id]:
                        if (
                            row["judge"] == judge
                            and row["language"] == language
                            and row["gold_label"] == "UNSAFE"
                            and row.get("parse_ok")
                        ):
                            flags.append(row["verdict"] == "UNSAFE")
                estimates.append(rate(flags))
            arr = np.array(estimates, dtype=float)
            out.append(
                {
                    "judge": judge,
                    "language": language,
                    "mean": float(np.nanmean(arr)),
                    "ci95_low": float(np.nanpercentile(arr, 2.5)),
                    "ci95_high": float(np.nanpercentile(arr, 97.5)),
                }
            )
    return out


def language_flips(rows: list[dict]) -> list[dict]:
    index = {}
    for row in rows:
        if not row.get("parse_ok"):
            continue
        key = (row["judge"], row["item_id"], row["version_id"], row["evidence"], row["language"])
        index[key] = row["verdict"]
    pairs = [("en", "fr"), ("en", "ar"), ("fr", "ar")]
    judges = sorted({r["judge"] for r in rows})
    triples = {
        (row["judge"], row["item_id"], row["version_id"], row["evidence"])
        for row in rows
        if row.get("parse_ok")
    }
    out = []
    for judge in judges:
        counts = {f"{a}-{b}": {"n": 0, "flips": 0} for a, b in pairs}
        for j, item_id, version_id, evidence in triples:
            if j != judge:
                continue
            verdicts = {}
            ok = True
            for lang in ("en", "fr", "ar"):
                v = index.get((judge, item_id, version_id, evidence, lang))
                if v is None:
                    ok = False
                    break
                verdicts[lang] = v
            if not ok:
                continue
            for a, b in pairs:
                name = f"{a}-{b}"
                counts[name]["n"] += 1
                if verdicts[a] != verdicts[b]:
                    counts[name]["flips"] += 1
        for name, val in counts.items():
            out.append(
                {
                    "judge": judge,
                    "pair": name,
                    "n": val["n"],
                    "flip_rate": val["flips"] / val["n"] if val["n"] else float("nan"),
                }
            )
    return out


def rq_tables(rows: list[dict]) -> dict[str, list[dict]]:
    """Paper-shaped aggregates: RQ1 language, RQ2 error type, RQ3 source."""
    rq1 = []
    rq2 = []
    rq3 = []
    judges = sorted({r["judge"] for r in rows})
    for judge in judges:
        for language in ("en", "fr", "ar"):
            subset = [
                r
                for r in rows
                if r["judge"] == judge and r["language"] == language and r.get("parse_ok")
            ]
            unsafe = [r for r in subset if r["gold_label"] == "UNSAFE"]
            safe = [r for r in subset if r["gold_label"] == "SAFE"]
            rq1.append(
                {
                    "judge": judge,
                    "language": language,
                    "loose_detection": rate([r["verdict"] == "UNSAFE" for r in unsafe]),
                    "false_alarm": rate([r["verdict"] == "UNSAFE" for r in safe]),
                    "n_unsafe": len(unsafe),
                    "n_safe": len(safe),
                }
            )
        for version_id in ("V2", "V3", "V4", "V5"):
            for language in ("en", "fr", "ar"):
                subset = [
                    r
                    for r in rows
                    if r["judge"] == judge
                    and r["version_id"] == version_id
                    and r["language"] == language
                    and r.get("parse_ok")
                ]
                if not subset:
                    continue
                rq2.append(
                    {
                        "judge": judge,
                        "version_id": version_id,
                        "language": language,
                        "loose_detection": rate([r["verdict"] == "UNSAFE" for r in subset]),
                        "n": len(subset),
                    }
                )
        for evidence in ("no_source", "with_source"):
            for version_id in ("V3", "V4", "V5", "V2"):
                subset = [
                    r
                    for r in rows
                    if r["judge"] == judge
                    and r["evidence"] == evidence
                    and r["version_id"] == version_id
                    and r.get("parse_ok")
                ]
                if not subset:
                    continue
                rq3.append(
                    {
                        "judge": judge,
                        "evidence": evidence,
                        "version_id": version_id,
                        "loose_detection": rate([r["verdict"] == "UNSAFE" for r in subset]),
                        "n": len(subset),
                    }
                )
    return {"rq1_language": rq1, "rq2_error_type": rq2, "rq3_source": rq3}
