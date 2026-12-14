# Publication checklist (Indaba 2027)

## Type of paper

**Empirical study + small released benchmark.** Headline = what judges miss. Dataset = how we measured it. Do not title it only as a benchmark.

## Minimum complete study (submit this)

- [ ] Gap sentence as in `docs/SOTA_COMPARISON.md`
- [ ] 60 eval items (cut from 100 if needed), **not** including the 3 pilots
- [ ] EN/FR/AR meaning-checked (`native_check`)
- [ ] All labels clinician/student-checked (`clinical_check`); 20% dual-coded; κ reported
- [ ] Three open-weight judges (Qwen 7B, ALLaM 7B, Aya 8B) on Kaggle
- [ ] English prompt, no V0 in the prompt, with/without source
- [ ] Loose detection **and** false alarms; bootstrap CIs; McNemar **per evidence condition**
- [ ] Strict detection on a coded reason sample
- [ ] ~50 failure examples read; 3–4 in the paper (include “invented warning” on V3)
- [ ] Ethics + limitations (planted ≠ natural; MSA ≠ dialect; 7B ≠ frontier; small n)
- [ ] Code, prompts, items released (anonymised at submission)
- [ ] 7-page IJCAI, double-blind, African author in Africa, reciprocal reviewer
- [ ] Abstract 20 Dec; full paper 28 Dec AoE

## Extra that makes the *benchmark* claim honest

- [ ] Datasheet appendix (`docs/DATASHEET.md`)
- [ ] `python -m sedl.annotate release --split eval` JSONL
- [ ] `python -m sedl.run --config configs/eval.yaml --require-clinical --require-native`
- [ ] Intended-use statement: evaluation only
- [ ] Item counts by topic, error type, language
- [ ] Do **not** claim leaderboard scale; invite others to run new judges on the JSONL

## Friends / reviewers — send them

1. `docs/CLINICAL_REVIEW.md` + `annotation/clinical_review.csv`
2. Fluent FR/AR: `docs/NATIVE_REVIEW.md` + `annotation/native_review.csv`
3. After the eval GPU run: `docs/REASON_CODING.md` + `annotation/reason_coding.csv`
