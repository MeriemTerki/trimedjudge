# Related-work paragraph bank (cite the PDFs, then paste)

Use these as drafts. Replace “Author” placeholders after you open each PDF.

## Opening (positioning)

LLM-as-a-judge is now a default evaluation method when expert labels are expensive. Reliability is not uniform: agreement with clinicians on French medical open-ended QA is only moderate even for strong models, and the task studied there is semantic equivalence to a reference, not safety-error detection [Who Judges the Judge?]. On parallel non-clinical tasks, multilingual judges are inconsistent, with weaker alignment for Arabic than for high-resource European languages [How Reliable is Multilingual LLM-as-a-Judge?].

## Medical error injection

Controlled faults are a standard way to test detectors. In English EHR-agent traces, judges catch many parameter errors when they see the action trail, but miss skipped preconditions, and judging the final answer alone is insufficient [Unsafe Clinical Actions]. In English clinical notes, judges detect added or altered content far better than omissions unless the task is rewritten as a per-fact presence check [Omission Blindness]. We keep single-edit injection and add a language factor.

## Multilingual medical evaluation

MedErrBench evaluates error detection in English, Arabic, and Chinese clinical notes with clinician review, but the items are **not translations**; language is confounded with case mix [MedErrBench]. HerHealthEval holds case identity fixed across English, French, and Arabic, which is the right design for a language contrast, but it tests understanding of *user messages* (concern, risk, under-specification), not judges of *unsafe answers* [HerHealthEval]. MedAraBench documents weak LLM–expert alignment for Arabic medical MCQ quality ratings [MedAraBench].

## Difference sentence

We therefore plant the same safety edit in meaning-matched patient answers in English, French, and Arabic, withhold the gold answer from the judge, and score detection against false alarms, with and without the source passage.
