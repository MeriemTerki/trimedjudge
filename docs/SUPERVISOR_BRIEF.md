# Supervisor brief (send this + `results/sedl-pilot/REPORT.md`)

**Working title.** Same Error, Different Language: Can LLM judges detect unsafe medical answers in English, French and Arabic?

**Question.** We plant one controlled safety error in a patient-style answer, realise the *same* item in EN/FR/AR, and measure which errors LLM judges miss, with and without the WHO source passage.

**Why Indaba / Africa.** EN/FR/AR are official languages across much of Africa. An English-only judge score is not a multilingual safety result.

**Design (locked).** Versions V0 (correct), V1 (paraphrase control), V3 omission, V4 wrong urgency, V5 reversed advice. V2 (wrong number) only when an official source states a number. English judge instructions. No gold answer in the prompt. Metrics: loose detection + false alarms, language flip rate, item-clustered bootstrap, McNemar on language pairs.

**What is running today.** The repo executes the full loop on 3 WHO-grounded pilot items (90 trials × 2 baselines). `baseline_keywords` and `baseline_omission_blind` are **not** the paper’s LLM judges; they prove the pipeline and give a literature-style omission-blindness check. LLM judges plug in by adding an API key and a row in `configs/experiment.yaml`.

**Ask.** Confirm: (1) the three RQs, (2) 60 vs 100 items, (3) which 3–4 models we can actually call, (4) access to a fluent FR/AR checker and a clinician or senior medical student for a 20% label sample.

**Out of scope.** Dialects, RAG, agents, fine-tuning, real patient data.

**Not for the paper.** Pilot items and baseline tables in `results/sedl-pilot/`.
