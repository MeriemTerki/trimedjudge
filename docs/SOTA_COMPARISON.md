# What closest papers did, and what we must do to be complete

This is the comparison reviewers will make. Our novelty is the **intersection**, not any single cell.

| | Who Judges the Judge? (HEAL 2026) | Multilingual LLM-as-a-Judge (EMNLP 2025) | Unsafe clinical actions (2026) | Omission blindness (2026) | MedErrBench (ACL Findings 2026) | HerHealthEval (2026) | **TriMedJudge (this study)** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Task | Semantic equivalence vs a **reference** | Consistency of judges on parallel non-clinical tasks | Faults in English **EHR-agent traces** | Omissions in English **clinical notes** | Detect/localise/correct errors in **notes** | Understand EN/FR/AR **user messages** | Is a **patient answer** SAFE/UNSAFE? |
| Languages | French only | Many, including Arabic | English | English | EN, AR, ZH **not translations** | EN, FR, AR **parallel** | EN, FR, AR **parallel** |
| Errors | Natural model answers | None planted | Planted agent faults | Planted note edits | Planted into notes from different sources | Under-specification of questions | Planted **single-edit** answer errors |
| Gold | 1 physician (500); 10 double-coded | Task labels | Rule-based harm, **not** clinician-reviewed | Physician author + independent clinician | 2 clinicians / language on **all** items; **no κ reported** | Silver heuristics, **no clinician** | 1 clinician/student on **all** labels; 20% double-coded **with κ** |
| Judge sees gold answer? | Yes | n/a | Trajectory / answer | Transcript + note | The note itself | n/a | **No** V0; optional **source passage** |
| Safety | Explicitly untested | No | Yes (actions) | Completeness of notes | Factual errors in notes | Triage of questions | **Patient-facing safety** of answers |
| Size | 100 Q / 500 answers | Large public tasks | Hundreds of mutants | 500 pairs | ~2,500 notes | 540 × 3 | Target **60 items** × 5 versions × 3 langs |
| Release | GitHub | Yes | Yes | Yes | CSV on GitHub | Yes | JSONL + prompts + code |

## How to talk about this in the paper

Do **not** write “we are the first multilingual medical benchmark.” Write:

> Prior work evaluates LLM judges on French medical *equivalence* with a reference, multilingual consistency on non-clinical text, English clinical fault injection, English omission blindness, non-parallel multilingual error notes (MedErrBench), and parallel EN/FR/AR *user-message* understanding (HerHealthEval). We isolate language as the independent variable for **planted safety errors in matched patient answers**, and we score judges **with and without** the source passage.

## What “complete” means here (vs those papers)

A 7-page Indaba paper will not match MedErrBench’s 2,500 notes. It **can** match their *methods checklist* at small scale:

1. Frozen error taxonomy with one edit per version (they inject; we do too).
2. Parallel items so language is not confounded with case mix (**we beat MedErrBench on this**; they said datasets are not translations).
3. Expert review of labels (we can match Who Judges / beat HerHealthEval).
4. Inter-annotator agreement (we can **beat MedErrBench**, which omitted κ).
5. Detection reported next to false alarms.
6. Public items, prompts, and an eval script.

That is an **empirical study with a small released benchmark**, which is the right venue category (Indaba Datasets and Benchmarks *or* NLP). Selling 60 items as a large benchmark would fail. Selling 60 parallel, clinician-checked items plus a judge analysis is the publishable unit.

## What your friends should replicate from those papers

| Borrow from | Practice |
| --- | --- |
| Who Judges the Judge? | English judge prompt for non-English answers; McNemar + bootstrap; second annotator on a **sample** |
| Omission blindness | Single-error pairs; score whether the judge names the missing fact |
| MedErrBench | Two-stage review: language check, then clinician; two clinicians on disagreements |
| HerHealthEval | Hold **case identity** fixed across EN/FR/AR |
| Multilingual LLM-as-a-Judge | Report flip rate, not only accuracy |
