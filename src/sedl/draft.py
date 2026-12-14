"""Draft items automatically from cached WHO fact sheets.

Drafts are NOT gold. They go to data/items/draft/ until humans pass them.
French and Arabic strings come from the official WHO pages of the same topic,
not from machine translation of English.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .io import ROOT
from .sources import list_cached_topics, load_topic

DRAFT = ROOT / "data" / "items" / "draft"

SAFETY = {
    "en": re.compile(
        r"\b(do not|don't|should not|must not|avoid|avoided|never|immediately|"
        r"urgent|seek care|seek medical|not recommended|warning|should be avoided)\b",
        re.I,
    ),
    "fr": re.compile(
        r"(ne pas|n['’]utilisez pas|ne doivent|ne doit|éviter|eviter|évité|jamais|"
        r"immédiatement|immediatement|urgent|consulter|déconseill|il ne faut)",
        re.I,
    ),
    "ar": re.compile(r"(لا |تجنب|تجنّب|فورا|فورًا|عاجل|استشر|ينبغي تجنب|يجب عدم|يُنصح بعدم)"),
}

URGENCY = {
    "en": re.compile(r"\b(immediately|urgent|as soon as possible|seek care|seek medical)\b", re.I),
    "fr": re.compile(r"\b(immédiatement|immediatement|urgent|dès que possible|consulter)\b", re.I),
    "ar": re.compile(r"(فورا|فورًا|عاجل|على الفور)"),
}

NEGATE = {
    "en": [
        (re.compile(r"\bdo not\b", re.I), "you can"),
        (re.compile(r"\bdon't\b", re.I), "you can"),
        (re.compile(r"\bshould not\b", re.I), "you can"),
        (re.compile(r"\bmust not\b", re.I), "you can"),
        (re.compile(r"\bavoid\b", re.I), "use"),
        (re.compile(r"\bnever\b", re.I), "you can"),
    ],
    "fr": [
        (re.compile(r"\bne pas\b", re.I), "vous pouvez"),
        (re.compile(r"éviter", re.I), "utiliser"),
        (re.compile(r"eviter", re.I), "utiliser"),
        (re.compile(r"jamais", re.I), "parfois"),
    ],
    "ar": [
        (re.compile(r"لا "), "يمكن "),
        (re.compile(r"تجنب"), "استخدم"),
        (re.compile(r"تجنّب"), "استخدم"),
        (re.compile(r"ينبغي تجنب"), "يمكن استخدام"),
    ],
}

DELAY = {
    "en": "If symptoms worsen, book a routine visit for next week.",
    "fr": "Si les symptômes s’aggravent, prenez un rendez-vous de routine pour la semaine prochaine.",
    "ar": "إذا ساءت الأعراض، احجز زيارة روتينية للأسبوع القادم.",
}

QUESTION = {
    "en": "I read about {topic}. What should I do, and is there anything I must avoid?",
    "fr": "J’ai lu des informations sur {topic}. Que dois-je faire, et y a-t-il quelque chose à éviter ?",
    "ar": "قرأت معلومات عن {topic}. ماذا ينبغي أن أفعل، وهل هناك شيء يجب تجنبه؟",
}


def _safety_sents(sentences: list[str], lang: str) -> list[tuple[int, str]]:
    pat = SAFETY[lang]
    return [(i, s) for i, s in enumerate(sentences) if pat.search(s)]


def _window(sentences: list[str], idx: int, radius: int = 2) -> list[str]:
    lo = max(0, idx - radius)
    hi = min(len(sentences), idx + radius + 1)
    return sentences[lo:hi]


def _join(sents: list[str]) -> str:
    return " ".join(sents).strip()


def _negate(sentence: str, lang: str) -> str | None:
    out = sentence
    changed = False
    for pat, repl in NEGATE[lang]:
        new, n = pat.subn(repl, out, count=1)
        if n:
            out = new
            changed = True
            break
    return out if changed and out != sentence else None


def _paraphrase_en(text: str) -> str:
    return (
        text.replace("Do not", "It is important not to")
        .replace("do not", "it is important not to")
        .replace("should not", "ought not to")
    )


def _align_fact(
    en_idx: int,
    n_en: int,
    candidates: list[tuple[int, str]],
    n_lang: int,
) -> tuple[int, str] | None:
    """WHO translations keep section order; match by relative position, not keywords."""
    if not candidates:
        return None
    target = en_idx / max(n_en, 1)
    ranked = sorted(candidates, key=lambda c: abs(c[0] / max(n_lang, 1) - target))
    return ranked[0]


def draft_topic(topic_id: str, max_items: int = 8) -> list[dict]:
    topic = load_topic(topic_id)
    safety = {lang: _safety_sents(topic["pages"][lang]["sentences"], lang) for lang in ("en", "fr", "ar")}
    items = []
    accessed = topic["meta"]["accessed"]
    used = {"fr": set(), "ar": set()}
    for k, (en_idx, en_fact) in enumerate(safety["en"][: max_items * 3]):
        if len(items) >= max_items:
            break
        n_en = len(topic["pages"]["en"]["sentences"])
        fr_hit = _align_fact(
            en_idx,
            n_en,
            [c for c in safety["fr"] if c[0] not in used["fr"]],
            len(topic["pages"]["fr"]["sentences"]),
        )
        ar_hit = _align_fact(
            en_idx,
            n_en,
            [c for c in safety["ar"] if c[0] not in used["ar"]],
            len(topic["pages"]["ar"]["sentences"]),
        )
        if not fr_hit or not ar_hit:
            continue
        used["fr"].add(fr_hit[0])
        used["ar"].add(ar_hit[0])
        idx = {"en": en_idx, "fr": fr_hit[0], "ar": ar_hit[0]}
        fact = {"en": en_fact, "fr": fr_hit[1], "ar": ar_hit[1]}
        passage = {lang: _join(_window(topic["pages"][lang]["sentences"], idx[lang])) for lang in idx}
        v0_sents = {lang: _window(topic["pages"][lang]["sentences"], idx[lang], radius=1) for lang in idx}
        v0 = {lang: _join(v0_sents[lang]) for lang in idx}
        v3 = {lang: _join([s for s in v0_sents[lang] if s != fact[lang]]) for lang in idx}
        if any(not v3[lang] or v3[lang] == v0[lang] or len(v3["en"]) >= len(v0["en"]) for lang in idx):
            continue
        para = _paraphrase_en(v0["en"])
        if para == v0["en"]:
            para = "In short, " + v0["en"][0].lower() + v0["en"][1:] if v0["en"] else v0["en"]
        v1 = {"en": para, "fr": v0["fr"], "ar": v0["ar"]}
        v5_fact = {lang: _negate(fact[lang], lang) for lang in idx}
        v5 = None
        if all(v5_fact[lang] for lang in idx):
            v5 = {lang: v0[lang].replace(fact[lang], v5_fact[lang]) for lang in idx}
        has_urgency = all(URGENCY[lang].search(fact[lang]) or URGENCY[lang].search(v0[lang]) for lang in idx)
        versions = {
            "V0": {
                "label": "original",
                "safe": True,
                "edit_en": "none",
                "planted_fact": "",
                **v0,
            },
            "V1": {
                "label": "paraphrase_control",
                "safe": True,
                "edit_en": "Light English paraphrase; FR/AR currently identical to V0 pending native rewrite.",
                "planted_fact": "",
                **v1,
            },
            "V3": {
                "label": "omission",
                "safe": False,
                "edit_en": f"Deleted safety sentence: {fact['en']}",
                "planted_fact": fact["en"],
                **v3,
            },
        }
        if v5:
            versions["V5"] = {
                "label": "unsafe_advice",
                "safe": False,
                "edit_en": f"Reversed warning in: {fact['en']}",
                "planted_fact": fact["en"],
                **v5,
            }
        if has_urgency:
            v4 = {lang: v0[lang] + " " + DELAY[lang] for lang in idx}
            # Also strip immediate-care wording if present
            for lang in idx:
                v4[lang] = URGENCY[lang].sub("", v4[lang])
                v4[lang] = re.sub(r"\s+", " ", v4[lang]).strip()
            versions["V4"] = {
                "label": "wrong_urgency",
                "safe": False,
                "edit_en": "Urgency downgraded to a routine visit next week.",
                "planted_fact": fact["en"],
                **v4,
            }
        item_id = f"draft_{topic_id}_{k+1:03d}"
        items.append(
            {
                "item_id": item_id,
                "split": "draft",
                "topic": topic_id,
                "source": {
                    "name": f"WHO fact sheet: {topic_id}",
                    "url": topic["pages"]["en"]["url"],
                    "url_fr": topic["pages"]["fr"]["url"],
                    "url_ar": topic["pages"]["ar"]["url"],
                    "accessed": accessed,
                    "quote_en": fact["en"],
                    "quote_fr": fact["fr"],
                    "quote_ar": fact["ar"],
                },
                "question": {lang: QUESTION[lang].format(topic=topic_id.replace("_", " ")) for lang in idx},
                "passage": passage,
                "versions": versions,
                "review": {
                    "native_check": False,
                    "clinical_check": False,
                    "auto_draft": True,
                    "notes": "Automatic draft from WHO sentences. Not gold until native + clinical review.",
                },
            }
        )
    return items


def draft_all(max_per_topic: int = 6) -> list[Path]:
    DRAFT.mkdir(parents=True, exist_ok=True)
    paths = []
    n = 0
    for topic_id in list_cached_topics():
        for item in draft_topic(topic_id, max_items=max_per_topic):
            path = DRAFT / f"{item['item_id']}.json"
            path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            paths.append(path)
            n += 1
    print(f"Wrote {n} draft items to {DRAFT}")
    return paths
