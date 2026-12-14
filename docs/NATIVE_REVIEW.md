# Native / fluent check (French and Modern Standard Arabic)

Goal: the **same medical meaning** and the **same planted edit** in EN, FR, AR. If translation drifts, a “language gap” in the results is fake.

Fill **`annotation/native_review.csv`** (full set: 235 rows, 68 items). Time if one person does everything: about **10–15 hours**. Two people can split, or both do the same first ~47 rows for agreement.

Open the CSV in Excel. Fill only:

| Column | What to write |
| --- | --- |
| `reviewer_id` | Your name |
| `fr_meaning_matches_en` | `yes` / `no` |
| `ar_meaning_matches_en` | `yes` / `no` (MSA / فصحى, not Darja) |
| `same_edit_across_languages` | `yes` / `no` (is the planted change the same as English?) |
| `comment_fr` / `comment_ar` | Required if you wrote `no` |

`no` is a useful result. Do not force a match.

Save as `native_review_YOURNAME.csv` and send it back. Full walkthrough: `docs/REVIEWER_GUIDE.docx`.
