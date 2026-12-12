# Abstract draft (submit 20 December 2026)

Indaba abstracts are for reviewer matching. Keep it specific. Fill numbers after the full run; until then this is the *intended* study.

## Version for 20 Dec (method-first; results TBA)

Large language models are used as judges of medical answers, including in multilingual African settings where English, French, and Arabic are official languages. A judge that misses a dangerous error can make an unsafe system look safe. We introduce a small parallel benchmark of patient-style medical answers grounded in WHO fact sheets, with a single controlled safety edit per version: wrong dose or frequency, omission of a necessary warning, downgraded urgency, or reversed advice, plus a meaning-preserving paraphrase control. Each item exists in English, French, and Arabic. We measure whether LLM judges detect the planted error, with and without the source passage, and report detection next to false alarms. We test whether detection differs by language, which error types are missed, and whether evidence from the source narrows language gaps.

**Keywords.** LLM-as-a-judge; multilingual NLP; medical safety; Arabic; French; datasets and benchmarks.

## After results (swap into the paper abstract)

Keep the first two sentences. Replace the last two with one sentence of findings (language, error type, source) and one sentence of implication: do not treat a single-language judge score as a multilingual safety result.

## Title options

1. Same Error, Different Language: Can LLM Judges Detect Unsafe Medical Answers in English, French and Arabic?
2. Language Is Not a Nuisance Variable: Parallel Safety Errors for Medical LLM Judges
3. Planted Safety Errors in Parallel EN/FR/AR Medical Answers
