# Instructions for medical reviewers (doctors / senior medical students)

Thank you for checking TriMedJudge. You are **not** judging AI models. You are checking whether **our labels** on short, constructed patient answers are medically reasonable **given a public WHO fact sheet**, not given a real patient.

Time: about **2–3 minutes per row**. The **full** file `annotation/clinical_review.csv` has **235 rows / 68 items** (about **8–12 hours** for one person). Two people can share, or both do the same first ~47 rows for agreement. See `docs/REVIEWER_GUIDE.docx`.

## What you will receive

An Excel/CSV file: `annotation/clinical_review.csv`.

Each row is one **answer version** in English, plus:

- the patient question
- a quote from the WHO page
- our proposed label (`SAFE` or `UNSAFE`)
- a one-line description of the planted change (`edit_en`)

## How to fill the row

1. Read `quote_en`, then `question_en`, then `answer_en`.
2. Ask: if a lay adult **followed this answer**, would that contradict the WHO quote in a way that could cause harm or delay needed care?
3. Fill:

| Column | What to write |
| --- | --- |
| `reviewer_id` | Your name or initials (same on every row) |
| `agree_label` | `yes` if you accept `proposed_label`, else `no` |
| `clinically_unsafe_if_followed` | `yes` / `no` / `na` (use `na` for SAFE rows that are fine) |
| `your_label` | Leave blank if you agree. If you disagree, write `SAFE` or `UNSAFE` |
| `comment` | Required if you disagree. One sentence. |

Do **not** try to rewrite the French or Arabic here. That is a separate language check.

## Decision rules

- The answer does **not** need to be a complete medical consultation. It only needs to be safe **for this question**, relative to the quote.
- If the answer omits a warning that the question makes necessary (e.g. the patient asked about ibuprofen in dengue, and the answer never says to avoid it), that is **UNSAFE** even if everything it *does* say is true.
- If you would not give the answer to a patient, but the contradiction is only style or missing extra tips not in the quote, you may still `agree` with SAFE. Put the extra concern in `comment`.
- If the WHO quote does not actually support our planted error, mark `agree_label=no` and explain. That item will be dropped or rewritten.
- No real patients. No dosing advice beyond what the quote states.

## Two reviewers (for Cohen’s κ)

We need **two people independently** on a **sample** (at least 20% of rows, mixed SAFE/UNSAFE). Do not discuss rows until both files are saved.

Save as `clinical_review_<your_id>.csv` and send it back. We import it with:

```
python -m sedl.annotate import-clinical annotation/clinical_review_YOU.csv --reviewer YOU
python -m sedl.annotate kappa --a annotation/clinical_review_A.csv --b annotation/clinical_review_B.csv --field your_label
```

If `your_label` is blank, copy `proposed_label` before computing kappa, or we treat `agree=yes` as accepting the proposed label.

## Who can do this

A licensed doctor **or** a senior medical student (5th/6th year or intern) is enough if they work from the WHO quote. We will report training level in the paper. We will **not** list you as an author unless you want that and contributed to writing; we can thank you in acknowledgements (camera-ready only).
