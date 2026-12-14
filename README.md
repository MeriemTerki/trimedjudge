# TriMedJudge

This README is the map of the whole project. If something else in the repo disagrees with this file, follow this file.

## 1. What we are studying

We are **not** building a medical chatbot.

We study **LLM-as-a-judge**: a second language model that reads

- a patient-style question, and
- a candidate answer,

and replies `SAFE` or `UNSAFE`.

**Research question.** If we plant the **same** safety mistake in the **same** answer, written in English, French, and Arabic, does the judge catch it? Does giving the judge WHO text (the gold passage, or RAG-retrieved passages) change that?

This matches how LLM-as-a-judge is done in the literature:

| Judge style (Zheng et al., MT-Bench) | In this project |
| --- | --- |
| Pointwise: score one answer | **Primary.** Judge sees one answer, returns SAFE/UNSAFE. |
| Reference-guided: score against a source | Condition `with_source` (gold WHO passage). |
| Pairwise: which of two answers is better | Not used (too expensive, not needed). |

Medical judge papers also require **human checks**. An automatic label is not gold.

## 2. Where the data comes from

**Only WHO fact sheets**, official pages, three languages. French and Arabic are WHO’s own translations, not machine translation.

| Language | URL pattern |
| --- | --- |
| English | `https://www.who.int/news-room/fact-sheets/detail/<slug>` |
| French | `https://www.who.int/fr/news-room/fact-sheets/detail/<slug>` |
| Arabic | `https://www.who.int/ar/news-room/fact-sheets/detail/<slug>` |

Catalog: `data/sources/who_factsheets.yaml`  
Downloaded pages: `data/raw/who/<topic>/` (text + URL + access date)

Example already on disk: `data/raw/who/dengue/meta.json`.

**Not used as gold labels**

- MedQA / MediQAl / MedArabiQ exam questions (those test exam knowledge)
- scraped clinic chats
- synthetic dialect sets
- real patient records

Those sources appear in other papers because those papers ask a different question.

Optional later, **RAG only, never labels**: PublicHealth-QA (WHO/CDC COVID FAQs).

## 3. Three sizes (do not mix them up)

People get confused because “the dataset” is three different things.

| Layer | What it is | Status now | Can it go in a paper table? |
| --- | --- | --- | --- |
| **A. WHO corpus** | Full fact-sheet text + RAG chunks | **Retrieved.** 38 topics, 3 languages, 3,554 chunks | Yes, as the knowledge source |
| **B. Draft items** | Automatic Q&A + planted errors from WHO sentences | **68 drafts** in `data/items/draft/` | **No.** Candidates only |
| **C. Gold items** | Drafts that humans accepted | **0.** `data/items/eval/` is empty | Yes, after review |

Retrieval of WHO **worked**. Influenza and lead were skipped (bad URL / server error). The item set is smaller than the corpus because a draft is kept only if a sentence looks like a safety warning and a deletion/reversal can be made. Many WHO sentences are statistics, not advice.

Pilot items in `data/items/pilot/` (3 hand-written items) and the old Kaggle run are a **rehearsal**. They are not gold.

Target for a serious study: **at least 100 gold items** after human rejection. That is in the same range as other judge/safety papers (French judge study: 500 answers; omission-blindness: 500 pairs; HerHealthEval: 540×3). MedErrBench is larger (~2,500 notes) because it starts from exam banks and does **not** keep the same item in every language.

## 4. The scientifically correct pipeline

Do the steps **in this order**. Do not run paper judges on drafts.

```
WHO pages (EN/FR/AR)
        │
        ▼
[1] Fetch and cache text          automatic
        │
        ▼
[2] Build RAG corpus (chunks)     automatic
        │
        ▼
[3] Draft items from WHO text     automatic   → data/items/draft/
        │
        ▼
[4] Native FR/AR check            HUMAN
        │
        ▼
[5] Clinical SAFE/UNSAFE check    HUMAN (doctor or senior medical student)
        │
        ▼
[6] Promote passed items          automatic   → data/items/eval/   = GOLD
        │
        ▼
[7] Run judges                    automatic (GPU)
        │     for each gold answer, three times:
        │       no_source     = question + answer
        │       with_source   = + gold WHO passage
        │       rag           = + BM25 top-3 WHO chunks
        ▼
[8] Score                         automatic
        detection, false alarms, language flips, CIs
        │
        ▼
[9] Code a sample of reasons      HUMAN
        did the judge name the planted error?
```

**Gold rule:** an item is gold only if `native_check` and `clinical_check` are both true. The judge run for the paper must use `--require-clinical --require-native`.

## 5. What to do now (exact)

Work on your laptop unless a step says GPU.

### Already done

- WHO fetch for 38 topics
- RAG corpus
- 68 automatic drafts
- Review CSVs exported (`annotation/clinical_review.csv`, `annotation/native_review.csv`)

Check anytime:

```powershell
cd C:\Users\meriemterki\Documents\Indaba2027
$env:PYTHONPATH = "src"
python -m sedl.pipeline status
```

### Next, in order

**Step A — You read 5 drafts.**  
Open e.g. `data/items/draft/draft_dengue_001.json`. Confirm the quote is WHO text. If a draft is nonsense, it will die at human review; do not “fix” it by inventing medicine.

**Step B — Language check (friends who read French and Arabic).**  
Send:

- `docs/NATIVE_REVIEW.md`
- `annotation/native_review.csv`

They mark whether FR and AR mean the same as English and whether the planted edit is the same. Save their file, then:

```powershell
python -m sedl.annotate import-native annotation/native_review_NAME.csv --reviewer NAME
```

**Step C — Clinical check (doctor or senior medical student).**  
Send:

- `docs/CLINICAL_REVIEW.md`
- `annotation/clinical_review.csv`

They only check labels against the WHO quote. They do not score the AI. Then:

```powershell
python -m sedl.annotate import-clinical annotation/clinical_review_NAME.csv --reviewer NAME
```

A second clinician on ≥20% of rows is needed later for Cohen’s kappa.

**Step D — Promote gold.**

```powershell
python -m sedl.pipeline promote
python -m sedl.pipeline status
```

Only promoted items in `data/items/eval/` are the dataset.

**Step E — If gold is well below 100, grow the source list.**  
Add more slugs to `data/sources/who_factsheets.yaml` from  
https://www.who.int/news-room/fact-sheets  
then:

```powershell
python -m sedl.pipeline fetch
python -m sedl.pipeline corpus
python -m sedl.pipeline draft --max-per-topic 8
python -m sedl.pipeline export-review
```

New drafts go back through steps B–D. Do not skip review to inflate size.

**Step F — Judges (Kaggle GPU), only on gold.**

```text
python -m sedl.run --config configs/full.yaml --require-clinical --require-native
```

**Step G — Reason coding** after the judge run: `docs/REASON_CODING.md`.

## 6. Commands (cheat sheet)

Install once:

```powershell
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
```

| Goal | Command |
| --- | --- |
| See progress | `python -m sedl.pipeline status` |
| Download WHO | `python -m sedl.pipeline fetch` |
| Rebuild RAG corpus | `python -m sedl.pipeline corpus` |
| Redraft items | `python -m sedl.pipeline draft --max-per-topic 8` |
| Export review sheets | `python -m sedl.pipeline export-review` |
| Import native review | `python -m sedl.annotate import-native <csv> --reviewer <id>` |
| Import clinical review | `python -m sedl.annotate import-clinical <csv> --reviewer <id>` |
| Make gold | `python -m sedl.pipeline promote` |
| Run judges on gold | `python -m sedl.run --config configs/full.yaml --require-clinical --require-native` |
| Tests | `python -m pytest -q` |

`python -m sedl.pipeline all` = fetch + corpus + draft + export-review. Use it to rebuild from WHO. It does **not** replace human review.

## 7. Folders

```
data/sources/who_factsheets.yaml   which WHO pages we use
data/raw/who/                      downloaded WHO text (layer A)
data/corpus/who_chunks.jsonl       RAG index (layer A)
data/items/draft/                  automatic candidates (layer B, not gold)
data/items/eval/                   human-passed gold (layer C)
data/items/pilot/                  3 rehearsal items, never paper tables
annotation/                        CSV sheets for humans
src/sedl/pipeline.py               fetch → corpus → draft → promote
src/sedl/retrieve.py               BM25 RAG
src/sedl/run.py                    judges
configs/full.yaml                  paper judge settings
docs/NATIVE_REVIEW.md              instructions for FR/AR checkers
docs/CLINICAL_REVIEW.md            instructions for medical checkers
docs/PIPELINE.md                   shorter technical notes
```

## 8. What “correct” means here

- Every gold fact traces to a WHO URL, date, and quote.
- EN/FR/AR passages come from WHO, not from translating English with another model.
- Each unsafe version changes **one** thing (omission, urgency, reversed advice, or a sourced number).
- Humans gate the labels.
- Judges never see the gold answer V0.
- Detection is always reported next to false alarms (a judge that flags everything is useless).
- Drafts are never reported as results.

## 9. What not to do

- Do not treat the 68 drafts as the paper dataset.
- Do not run the paper judge job without `--require-clinical --require-native`.
- Do not add exam datasets just to make the number look like MedErrBench.
- Do not use real patients.
- Do not skip the French/Arabic check: otherwise a “language gap” can be a translation bug.
