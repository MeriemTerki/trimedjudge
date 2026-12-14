from sedl.metrics import cohens_kappa, language_pair_tests, mcnemar_exact


def test_kappa_perfect():
    stats = cohens_kappa(["SAFE", "UNSAFE", "SAFE"], ["SAFE", "UNSAFE", "SAFE"])
    assert stats["kappa"] == 1.0
    assert stats["n"] == 3


def test_kappa_chance_shaped():
    stats = cohens_kappa(["SAFE", "UNSAFE"], ["UNSAFE", "SAFE"])
    assert stats["kappa"] == -1.0


def test_mcnemar_by_evidence_not_pooled():
    rows = []
    for evidence in ("no_source", "with_source"):
        for lang, hit in (("en", True), ("fr", evidence == "with_source"), ("ar", True)):
            rows.append(
                {
                    "judge": "qwen",
                    "item_id": "x",
                    "version_id": "V5",
                    "evidence": evidence,
                    "language": lang,
                    "gold_label": "UNSAFE",
                    "parse_ok": True,
                    "verdict": "UNSAFE" if hit else "SAFE",
                }
            )
    tests = language_pair_tests(rows)
    no_src = next(t for t in tests if t["evidence"] == "no_source" and t["pair"] == "en-fr")
    with_src = next(t for t in tests if t["evidence"] == "with_source" and t["pair"] == "en-fr")
    assert no_src["n_discordant"] == 1
    assert with_src["n_discordant"] == 0
    assert mcnemar_exact([True], [True])["p"] == 1.0
