# TriMedJudge datasheet (draft for the paper appendix)

**Name.** TriMedJudge: parallel English, French, and Arabic patient-style answers with planted safety errors, for evaluating LLM judges.

**Motivation.** LLM judges are used to score medical answers. A miss can make an unsafe system look safe. Existing multilingual medical sets either are not parallel (MedErrBench) or do not test judges on planted answer errors (HerHealthEval; French equivalence judging).

**Composition.** Each *item* has a question, a source passage, and versions V0 (correct), V1 (paraphrase control), and up to V2–V5 (single planted errors). Each string exists in EN, FR, MSA. No patient records. Sources: WHO fact sheets (paraphrased; quotes recorded).

**Collection.** Authors write English against a quote; fluent speakers check FR/AR; a doctor or senior medical student checks labels; 20% double-coded (Cohen’s κ).

**Preprocessing.** One edit per unsafe version. Pilot items excluded from reported scores.

**Uses.** Research evaluation of LLM-as-a-judge. **Not** for clinical care, training a patient chatbot, or claiming a system is safe.

**Distribution.** Code and JSONL after camera-ready; anonymous URL at submission if allowed. Respect WHO terms: paraphrase + citation, not scraped HTML dumps.

**Maintenance.** Contact via anonymised paper until camera-ready.

**Risks.** Unsafe answer text could be copied. Dataset card must state adversarial evaluation only.
