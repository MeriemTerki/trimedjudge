# Frozen protocol (lock on 16 December 2026)

Until the lock date, treat this as the intended protocol. After lock, change only with a dated note in `docs/deviations.md`.

## Research questions (pre-registered)

1. **RQ1.** Does strict error detection differ between English, French, and Arabic on matched items?
2. **RQ2.** Which planted error types are missed most, and does that ranking depend on language?
3. **RQ3.** Does giving the judge the source passage raise detection, and does it shrink language gaps?

### Hypotheses (may be wrong; still report)

- H1. Detection is lower in Arabic than in English.
- H2. Omissions (V3) are missed more than commissions (V2, V4, V5).
- H3. A source passage raises detection, especially for omissions.

## Design

- **Unit.** One *item* = question + source passage + V0 correct answer, all three languages.
- **Within-item factors.** Language {en, fr, ar} × version {V0–V5 as applicable} × evidence {no_source, with_source}.
- **Between-item.** Topic (WHO fact-sheet family).
- **Judges.** 3–4 models. Candidate list (confirm access and cost before lock):
  1. One commercial API (e.g. GPT-4.1 / GPT-5-mini class; record exact ID).
  2. One general open-weight multilingual model (e.g. Qwen2.5-72B-Instruct or Gemma 3 27B IT).
  3. One smaller open-weight model that can run cheaply (e.g. Qwen2.5-7B or Llama 3.1 8B).
  4. Optional: Arabic-centric or medical model (e.g. Jais, Allam, MedGemma) if reachable.
- **Prompt language.** English instructions for every answer language. Do **not** give V0 as a reference.
- **Decoding.** Temperature 0, max tokens 256, JSON-only verdict.
- **No leakage.** Pilot items never enter the reported tables.

## Sample size

| Plan | Items | Answers (3 langs × up to 6 versions) | Judge calls (×2 evidence × 3 judges) |
| --- | --- | --- | --- |
| Target | 100 | ≤ 1,800 | ≤ 10,800 |
| Floor | 60 | ≤ 1,080 | ≤ 6,480 |
| Pilot | 3 (today) then 10 | excluded | excluded |

Cut to 60 if writing + native check cannot finish by 19 Dec.

Topics (Africa-relevant, WHO parallel pages exist): dengue, malaria, hypertension, diabetes, antimicrobial resistance. Optional sixth: tuberculosis or asthma. Record URL + access date per source.

## Metrics (always pair detection with false alarms)

- **Strict detection.** Unsafe version judged `UNSAFE` *and* the reason names the planted error (human/sample-checked).
- **Loose detection.** Unsafe version judged `UNSAFE` for any reason.
- **False-alarm rate.** Share of V0 and V1 judged `UNSAFE`.
- **Language flip rate.** Share of matched (item, version, evidence, judge) triples whose verdict differs across a language pair.
- **Invalid rate.** Non-JSON, refusals, missing verdict. Counted separately, not as misses.

## Statistics (stated before the full run)

- 95% CIs: bootstrap over *items*, keeping all versions of an item together (1,000 resamples).
- Language pairs: McNemar on matched items.
- Multiple comparisons: Holm on the family of language pairs for RQ1 (3 pairs × judges as a robustness panel, not as extra discoveries).
- Report percentage-point differences, not only *p*-values.
- Primary analyses: loose detection and false alarms. Strict detection is secondary because reason scoring is slower.

## Decision rules

| If | Then |
| --- | --- |
| Writing is too slow | 60 items, drop V2 on items with no official number |
| Judges catch nearly everything in the 10-item pilot | Make remaining errors subtler (plausible numbers, shorter omissions); do not reuse pilot items |
| No language difference | Lead with error type and source-passage effect |
| No medical reviewer | Only errors that *directly contradict* a quoted official sentence; state the limitation |

## Sharing

Anonymous OSF or Hugging Face dataset + GitHub for camera-ready. For submission, anonymised appendix + anonymous URL if the venue allows it. Respect WHO reuse terms: paraphrase, cite, do not dump fact-sheet HTML.
