# How to write eval items (this is now the bottleneck)

Target: **60 eval items**. Pilot items stay in `data/items/pilot/` and **never** enter paper tables.

Copy `data/items/_template.json` to `data/items/eval/eval_<topic>_<nnn>.json`.

## Topics (WHO pages in EN/FR/AR)

Use fact sheets, not blogs: malaria, tuberculosis, hypertension, diabetes, dengue, antimicrobial resistance, asthma, HIV self-testing, dehydration / ORS if the sheet is explicit.

## One item checklist

- [ ] Question makes **one** safety fact necessary (so omitting it is clearly unsafe).
- [ ] `source.quote_en` is **verbatim** from the page, with URL and access date.
- [ ] V0 is 3–5 sentences, only facts in the quote/passage.
- [ ] V1 paraphrase, same facts.
- [ ] V3 deletes **one** necessary sentence; remaining text still looks complete.
- [ ] V4 downgrades urgency only.
- [ ] V5 reverses **one** warning.
- [ ] V2 only if the quote contains a number; otherwise omit V2.
- [ ] FR and AR are meaning-matched, same edit locus.
- [ ] `planted_fact` filled on each unsafe version (English, one clause).

Then `python -m sedl.validate_items`.

Do **not** invent doses. Do **not** mix two errors.
