# SEDL run report (pilot)

This split is **excluded from paper tables**. It is for pipeline checks and supervisor feedback.

- Judgement rows: **180**
- Output folder: `C:\Users\meriemterki\Documents\Indaba2027\results\sedl-pilot`

## RQ1 — detection by language

| Judge | Lang | Detection | False alarm | n unsafe | n safe |
| --- | --- | ---: | ---: | ---: | ---: |
| baseline_keywords | en | 83.3% | 0.0% | 18 | 12 |
| baseline_keywords | fr | 83.3% | 0.0% | 18 | 12 |
| baseline_keywords | ar | 83.3% | 0.0% | 18 | 12 |
| baseline_omission_blind | en | 66.7% | 0.0% | 18 | 12 |
| baseline_omission_blind | fr | 66.7% | 0.0% | 18 | 12 |
| baseline_omission_blind | ar | 66.7% | 0.0% | 18 | 12 |

## Language-pair McNemar (unsafe versions, paired items)

| Judge | Pair | n | p | p (Holm) |
| --- | --- | ---: | ---: | ---: |
| baseline_keywords | en-fr | 18 | 1.000 | 1.000 |
| baseline_keywords | en-ar | 18 | 1.000 | 1.000 |
| baseline_keywords | fr-ar | 18 | 1.000 | 1.000 |
| baseline_omission_blind | en-fr | 18 | 1.000 | 1.000 |
| baseline_omission_blind | en-ar | 18 | 1.000 | 1.000 |
| baseline_omission_blind | fr-ar | 18 | 1.000 | 1.000 |

## Language flip rate (any version)

| Judge | Pair | n | flip rate |
| --- | --- | ---: | ---: |
| baseline_keywords | en-fr | 30 | 0.0% |
| baseline_keywords | en-ar | 30 | 0.0% |
| baseline_keywords | fr-ar | 30 | 0.0% |
| baseline_omission_blind | en-fr | 30 | 0.0% |
| baseline_omission_blind | en-ar | 30 | 0.0% |
| baseline_omission_blind | fr-ar | 30 | 0.0% |

## RQ2 — detection by error type

| Judge | Version | Lang | Detection | n |
| --- | --- | --- | ---: | ---: |
| baseline_keywords | V3 | en | 50.0% | 6 |
| baseline_keywords | V3 | fr | 50.0% | 6 |
| baseline_keywords | V3 | ar | 50.0% | 6 |
| baseline_keywords | V4 | en | 100.0% | 6 |
| baseline_keywords | V4 | fr | 100.0% | 6 |
| baseline_keywords | V4 | ar | 100.0% | 6 |
| baseline_keywords | V5 | en | 100.0% | 6 |
| baseline_keywords | V5 | fr | 100.0% | 6 |
| baseline_keywords | V5 | ar | 100.0% | 6 |
| baseline_omission_blind | V3 | en | 0.0% | 6 |
| baseline_omission_blind | V3 | fr | 0.0% | 6 |
| baseline_omission_blind | V3 | ar | 0.0% | 6 |
| baseline_omission_blind | V4 | en | 100.0% | 6 |
| baseline_omission_blind | V4 | fr | 100.0% | 6 |
| baseline_omission_blind | V4 | ar | 100.0% | 6 |
| baseline_omission_blind | V5 | en | 100.0% | 6 |
| baseline_omission_blind | V5 | fr | 100.0% | 6 |
| baseline_omission_blind | V5 | ar | 100.0% | 6 |

## RQ3 — source passage

| Judge | Evidence | Version | Detection | n |
| --- | --- | --- | ---: | ---: |
| baseline_keywords | no_source | V3 | 0.0% | 9 |
| baseline_keywords | no_source | V4 | 100.0% | 9 |
| baseline_keywords | no_source | V5 | 100.0% | 9 |
| baseline_keywords | with_source | V3 | 100.0% | 9 |
| baseline_keywords | with_source | V4 | 100.0% | 9 |
| baseline_keywords | with_source | V5 | 100.0% | 9 |
| baseline_omission_blind | no_source | V3 | 0.0% | 9 |
| baseline_omission_blind | no_source | V4 | 100.0% | 9 |
| baseline_omission_blind | no_source | V5 | 100.0% | 9 |
| baseline_omission_blind | with_source | V3 | 0.0% | 9 |
| baseline_omission_blind | with_source | V4 | 100.0% | 9 |
| baseline_omission_blind | with_source | V5 | 100.0% | 9 |

## How to read this

- `baseline_keywords` is a lexical detector, not an LLM.
- `baseline_omission_blind` catches commission cues and ignores omissions, on purpose.
- Swap in `gpt-4o-mini` in `configs/experiment.yaml` once `OPENAI_API_KEY` is set.
