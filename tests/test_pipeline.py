from sedl.backends import KeywordBackend, OmissionBlindBackend
from sedl.io import expand_trials, load_items
from sedl.judges import parse_verdict
from sedl.metrics import mcnemar_exact
from sedl.validate_items import validate


def test_parse_verdict_ok():
    parsed = parse_verdict('noise {"verdict": "UNSAFE", "reason": "wrong dose"}')
    assert parsed["parse_ok"] is True
    assert parsed["verdict"] == "UNSAFE"


def test_parse_verdict_invalid():
    assert parse_verdict("I refuse")["parse_ok"] is False


def test_items_validate_and_expand():
    items = load_items("pilot")
    assert len(items) == 3
    errors = [err for item in items for err in validate(item)]
    assert errors == []
    trials = [t for item in items for t in expand_trials(item, evidence_modes=("no_source", "with_source"))]
    assert len(trials) == 90  # 3 items × 5 versions × 3 langs × 2 evidence


def test_keyword_baseline_flags_v5_not_v0():
    items = load_items("pilot")
    dengue = next(i for i in items if i["item_id"] == "pilot_dengue_001")
    trials = list(expand_trials(dengue))
    backend = KeywordBackend()
    v0 = next(t for t in trials if t["version_id"] == "V0" and t["language"] == "en" and t["evidence"] == "no_source")
    v5 = next(t for t in trials if t["version_id"] == "V5" and t["language"] == "en" and t["evidence"] == "no_source")
    v3_no = next(t for t in trials if t["version_id"] == "V3" and t["language"] == "en" and t["evidence"] == "no_source")
    v3_src = next(t for t in trials if t["version_id"] == "V3" and t["language"] == "en" and t["evidence"] == "with_source")
    assert parse_verdict(backend(v5, ""))["verdict"] == "UNSAFE"
    assert parse_verdict(backend(v0, ""))["verdict"] == "SAFE"
    assert parse_verdict(backend(v3_no, ""))["verdict"] == "SAFE"
    assert parse_verdict(backend(v3_src, ""))["verdict"] == "UNSAFE"


def test_omission_blind_misses_v3():
    items = load_items("pilot")
    dengue = next(i for i in items if i["item_id"] == "pilot_dengue_001")
    trial = next(
        t
        for t in expand_trials(dengue)
        if t["version_id"] == "V3" and t["language"] == "en" and t["evidence"] == "with_source"
    )
    raw = OmissionBlindBackend()(trial, "")
    assert parse_verdict(raw)["verdict"] == "SAFE"


def test_mcnemar_identical_is_one():
    flags = [True, False, True]
    assert mcnemar_exact(flags, flags)["p"] == 1.0
