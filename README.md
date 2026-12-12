# Same Error, Different Language

LLM judges, same planted medical safety error, three languages (EN/FR/AR). Deep Learning Indaba 2027.

## Run the pipeline (no API key)

```powershell
cd C:\Users\meriemterki\Documents\Indaba2027
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m sedl.validate_items
python -m sedl.run --no-resume
python -m pytest -q
```

Or: `powershell -File scripts\run_all.ps1`

This writes **`results/sedl-pilot/REPORT.md`** (tables + figures). Send that plus `docs/SUPERVISOR_BRIEF.md` to your supervisor.

The default judges are **offline baselines** so the loop is real today:

| Judge | Role |
| --- | --- |
| `baseline_keywords` | Flags explicit unsafe-advice cues; with a source, also flags omissions |
| `baseline_omission_blind` | Flags commissions, ignores omissions (literature-style control) |

Pilot items are **not** paper results.

## Run a real LLM judge

1. Put a key in `.env` (`copy .env.example .env`).
2. Uncomment a judge in `configs/experiment.yaml`.
3. `python -m sedl.run --judges gpt-4o-mini --no-resume`

Crashes resume: drop `--no-resume` and re-run. Raw rows append to `results/sedl-pilot/judgements.jsonl`.

## Layout

```
configs/experiment.yaml   frozen run settings
data/items/pilot/         3 WHO-grounded items (90 trials each)
src/sedl/run.py           execute + score
src/sedl/backends.py      keywords / omission_blind / openai
results/sedl-pilot/       REPORT.md, csv, figures, manifest
docs/SUPERVISOR_BRIEF.md  one-pager for feedback
docs/protocol.md          RQs, metrics, decision rules
paper/main.tex            anonymised IJCAI skeleton
```

## Conference

Abstract 20 Dec 2026 · full paper 28 Dec 2026 AoE · 7 pages IJCAI · African author in Africa · reciprocal reviewer.
