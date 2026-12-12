# Gap table (checked 13 December 2026)

For each paper: question, data, languages, method, metrics, main result, limitation, and how this study differs. Verify every citation in the PDF before submitting.

## Priority 1

| Paper | What they did | Gap relative to us |
| --- | --- | --- |
| [Who Judges the Judge?](https://arxiv.org/abs/2603.04033) (ACL HEAL 2026) | LLM-as-judge for *semantic equivalence* of French medical open-ended QA against a reference. Expert labels on 500 generated answers. Best F1 ~60. | French only. Judges see a gold reference. Task is equivalence, not safety-error detection. Authors list incompleteness and clinical safety as untested. |
| [How Reliable is Multilingual LLM-as-a-Judge?](https://arxiv.org/abs/2505.12201) (EMNLP Findings 2025) | Parallel multilingual judging (WikiLingua, XQuAD, MGSM). Consistency (Fleiss/Cohen κ) is modest; Arabic and other lower-resource languages are weaker than European languages. | Not medical. Not planted safety errors. Consistency ≠ detection of a known unsafe edit. |
| [Can LLM Judges Catch Unsafe Clinical Actions?](https://arxiv.org/abs/2611.33012) | Fault injection into English EHR-agent trajectories. Judges catch many parameter errors when they see the trail; miss skipped preconditions; final-answer-only judging fails. | English, agent traces, not patient-facing answers. No language contrast. |
| [Omission Blindness](https://arxiv.org/abs/2608.31016) | LLM judges on English clinical notes vs transcript-derived facts. Commissions are detected (paired 0.79–0.94); omissions near chance (0.50–0.63) unless the task is rewritten as per-fact presence checks. | English notes, not EN/FR/AR answers. Supports our V3 hypothesis but not the language claim. |

## Priority 2

| Paper | What they did | Gap relative to us |
| --- | --- | --- |
| MedErrBench ([arXiv:2602.05692](https://arxiv.org/abs/2602.05692), ACL Findings 2026) | Error detection/localisation/correction in clinical notes in English, Arabic, and Chinese, with clinician review. **Languages are not translations**; items come from different native sources. | Cannot attribute language gaps to language alone. Notes, not LLM-as-judge of patient answers. No French. |
| [HerHealthEval](https://arxiv.org/abs/2609.20684) | Parallel EN/FR/AR *user messages* about women’s health; models classify concern/risk and detect under-specification. Silver labels, not clinician gold. | Tests generators/classifiers on the *question* side, not judges on *unsafe answers*. |
| When Rubrics Fail | Error taxonomy and clinician checks for medical LLM evaluation. | Use for taxonomy language; it is not a parallel EN/FR/AR judge study. |

## Priority 3 (background)

| Paper | Use |
| --- | --- |
| [MedAraBench](https://arxiv.org/abs/2602.01714) | Arabic medical MCQ resource; LLM-as-judge vs experts is only weakly aligned. Background, not a competitor experiment. |
| Self-evolving multilingual judges | Cross-language inconsistency methods. Cite if we discuss mitigation; we do not train judges. |

## Claim we can defend

No study we found plants a **single controlled safety edit** into **meaning-matched** patient-style answers in **English, French, and Arabic**, then measures LLM-judge **detection vs false alarms**, with and without a **source passage**.

State this narrowly. Do not claim “no one has studied multilingual medical judges.”

## Positioning sentence for the paper

> We isolate language as the independent variable: the same question, the same source facts, and the same single safety edit, realised in English, French, and Arabic. Existing multilingual medical corpora either change the item with the language (MedErrBench) or evaluate something other than judge detection of planted answer errors (HerHealthEval; French equivalence judging).
