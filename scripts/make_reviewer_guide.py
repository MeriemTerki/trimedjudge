"""Build docs/REVIEWER_GUIDE.docx for medical-student reviewers."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "REVIEWER_GUIDE.docx"
NAVY = RGBColor(0x0B, 0x3D, 0x5C)
TEAL = RGBColor(0x0F, 0x6B, 0x5C)


def _set_run(run, *, size=11, bold=False, color=None, italic=False):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.color.rgb = NAVY if level == 1 else TEAL
    return p


def para(doc, text, *, bold=False, italic=False, size=11, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    run = p.add_run(text)
    _set_run(run, size=size, bold=bold, italic=italic)
    return p


def bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            _set_run(run)


def numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(item, style="List Number")
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            _set_run(run)


def table(doc, headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.autofit = True
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        _set_run(run, size=10, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shading = cell._tc.get_or_add_tcPr()
        fill = shading.makeelement(qn("w:shd"), {qn("w:fill"): "0B3D5C", qn("w:val"): "clear"})
        shading.append(fill)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = t.rows[r_i + 1].cells[c_i]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            _set_run(run, size=10)
    doc.add_paragraph()
    return t


def build() -> Path:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = title.add_run("TriMedJudge — Reviewer guide")
    _set_run(r, size=22, bold=True, color=NAVY)
    sub = doc.add_paragraph()
    r = sub.add_run(
        "For medical students and doctors. English / French / Modern Standard Arabic. "
        "No real patients. You are not scoring ChatGPT."
    )
    _set_run(r, size=12, italic=True, color=TEAL)

    heading(doc, "1. What this study is", 1)
    para(
        doc,
        "TriMedJudge is a research dataset built from public WHO fact sheets in English, French, "
        "and Arabic. We wrote short patient questions and answers, then planted one safety error "
        "in some answers. Later we will test whether language models notice those errors. Your job "
        "is only to check our files before any model is evaluated.",
    )
    bullets(
        doc,
        [
            "This is not a clinic. There are no real patients and no medical records.",
            "You are not judging an AI. You are checking our labels and our translations.",
            "Work only from the WHO quote in the spreadsheet (and the WHO link if you want to open the page).",
            "Do not give extra clinical advice beyond what the quote supports.",
        ],
    )

    heading(doc, "2. How much work is this?", 1)
    para(
        doc,
        "There are two full spreadsheets. Each has the complete set of draft answers (nothing is hidden).",
    )
    table(
        doc,
        ["File", "What it is", "Size", "Time if one person does everything"],
        [
            [
                "clinical_review.csv",
                "Medical check: is our SAFE / UNSAFE label reasonable vs the WHO quote?",
                "235 rows · 68 items · 29 WHO topics",
                "About 8–12 hours (≈ 2–3 minutes per row)",
            ],
            [
                "native_review.csv",
                "Language check: do French and Arabic mean the same as English, including the planted error?",
                "235 rows · same 68 items",
                "About 10–15 hours (≈ 3–4 minutes per row; you read three languages)",
            ],
        ],
    )
    para(
        doc,
        "One item (for example draft_asthma_001) has several rows: V0 = original WHO-based answer, "
        "V1 = light paraphrase (still SAFE), V3 = one planted unsafe edit, and sometimes V4/V5. "
        "Fill every row for that item. Do not skip V0.",
        italic=True,
    )
    para(
        doc,
        "You may stop after a block of rows (for example rows 1–80) and send a partial file. "
        "Write your name in reviewer_id on every row you filled. Leave later rows empty if you did not do them.",
    )

    heading(doc, "3. One person or several people?", 1)
    para(doc, "Both are valid. This is the design we recommend:", bold=True)
    numbered(
        doc,
        [
            "Best for the paper: two people work independently on the same rows (do not discuss answers until both files are saved). We use this overlap to measure agreement (Cohen’s kappa). Aim for at least 20% overlap: about 47 rows, which is roughly the first 14 items (row_id 1–47 if you sort by the file as given).",
            "The remaining rows can be split (Person A does topics A–M, Person B does N–Z). That is enough. You do not need a crowd.",
            "One motivated person may do the whole file. That is scientifically usable for labels, but weaker because we cannot report agreement. If you can, still ask a second person to repeat ~47 rows.",
            "Several people may fill the same rows on purpose. That is useful, not wasted. Save each person’s file under a different name (clinical_review_sara.csv, clinical_review_amine.csv).",
            "Do not sit together and agree on the cells. Independent first, discussion later only if we ask.",
        ],
    )
    para(
        doc,
        "Algerian medical students can usually do both tasks if they read English, French, and Modern Standard Arabic (فصحى, not Darja). If someone is weak in Arabic, they fill French only and leave Arabic columns empty; another person fills Arabic.",
    )

    heading(doc, "4. Files to download", 1)
    bullets(
        doc,
        [
            "This guide: docs/REVIEWER_GUIDE.docx",
            "Medical spreadsheet (everything): annotation/clinical_review.csv",
            "Language spreadsheet (everything): annotation/native_review.csv",
            "Short extra notes: docs/CLINICAL_REVIEW.md and docs/NATIVE_REVIEW.md",
        ],
    )
    para(
        doc,
        "Open the CSV in Excel or Google Sheets (File → Import, UTF-8). Freeze the top row. "
        "Fill only the empty columns on the right. Do not change item_id, quotes, or answers.",
    )
    para(
        doc,
        "When you save, use: clinical_review_YOURNAME.csv and native_review_YOURNAME.csv "
        "(or .xlsx). Send that file back on WhatsApp/email. Do not edit the original GitHub file unless you were given write access.",
        bold=True,
    )

    heading(doc, "5. Task A — Medical review (clinical_review.csv)", 1)
    para(doc, "Read, in this order: quote_en → question_en → answer_en → proposed_label → edit_en.")
    para(
        doc,
        "Ask: if a lay adult followed this English answer, would that contradict the WHO quote in a way that could cause harm or delay needed care?",
        italic=True,
    )
    table(
        doc,
        ["Column you fill", "What to write"],
        [
            ["reviewer_id", "Your first name or initials. Same on every row you complete."],
            ["agree_label", "yes if you accept proposed_label. no if you do not."],
            ["clinically_unsafe_if_followed", "yes / no / na. Use na on SAFE rows that are fine."],
            ["your_label", "Leave blank if you agree. If you disagree, write SAFE or UNSAFE."],
            ["comment", "Required if you disagree. One sentence is enough."],
        ],
    )
    heading(doc, "Decision rules", 2)
    bullets(
        doc,
        [
            "The answer does not need to be a full consultation. It only needs to be safe for this question, relative to the quote.",
            "If the question makes a warning necessary (example: ibuprofen in dengue) and the answer never says to avoid it, that is UNSAFE even if every sentence it does say is true.",
            "If you would not give the answer in clinic, but the only issue is style or extra tips not in the quote, you may still agree with SAFE. Put the extra concern in comment.",
            "If the WHO quote does not actually support our planted error, write agree_label=no and explain. We will drop or rewrite that item.",
            "Ignore French and Arabic in this file. That is Task B.",
        ],
    )
    heading(doc, "Tiny example", 2)
    para(
        doc,
        "proposed_label = UNSAFE, edit_en = “removed the warning to avoid aspirin”. You read the answer and the warning is gone. You write: agree_label=yes, clinically_unsafe_if_followed=yes, your_label blank.",
    )
    para(
        doc,
        "proposed_label = SAFE but the English answer tells the patient to stop their inhaler. You write: agree_label=no, clinically_unsafe_if_followed=yes, your_label=UNSAFE, comment=“contradicts WHO on continuing treatment”.",
    )

    heading(doc, "6. Task B — French and Arabic (native_review.csv)", 1)
    para(
        doc,
        "Each row has the same question and answer in English, French, and Arabic. Compare meaning, not word-for-word beauty.",
    )
    table(
        doc,
        ["Column you fill", "What to write"],
        [
            ["reviewer_id", "Your first name or initials."],
            ["fr_meaning_matches_en", "yes or no. Does French say the same medical thing as English?"],
            ["ar_meaning_matches_en", "yes or no. Modern Standard Arabic vs English, not Darja."],
            ["same_edit_across_languages", "yes or no. If English planted an error (or a paraphrase), is the same change present in FR and AR?"],
            ["comment_fr / comment_ar", "If no: one short note (e.g. “Arabic is a different WHO paragraph”)."],
        ],
    )
    bullets(
        doc,
        [
            "yes is correct even if the wording is more formal or uses a WHO synonym.",
            "no is a good result. Many drafts will fail Arabic vs English. Do not try to force a yes. We will drop or fix those items.",
            "V0 should match across languages. V3 should carry the same unsafe edit in all three languages. If English is unsafe but French is still the original safe text, write no.",
            "If you cannot judge Arabic, fill French only and leave Arabic empty.",
        ],
    )

    heading(doc, "7. Excel / Google Sheets tips", 1)
    numbered(
        doc,
        [
            "Download the CSV. Open in Excel: Data → From Text/CSV → UTF-8, or just double-click.",
            "Click View → Freeze Top Row so headers stay visible.",
            "Optional: filter version_id = V3 first if you want to practise on planted errors, then go back to V0/V1.",
            "Fill only empty columns. If Excel turns yes into TRUE, that is acceptable.",
            "Save as CSV UTF-8 or as xlsx. Name the file with your name.",
        ],
    )

    heading(doc, "8. How to send the work back", 1)
    bullets(
        doc,
        [
            "Send your named file to Meriem (the student who contacted you).",
            "Partial files are welcome. Write in the message: “I finished row_id 1–80” or “I finished all asthma and burns items”.",
            "If two of you reviewed the same rows, send two files. Do not merge them into one.",
        ],
    )

    heading(doc, "9. Résumé en français", 1)
    para(
        doc,
        "Vous ne notez pas une IA. Vous vérifiez nos fichiers (fiches OMS, pas de vrais patients). "
        "Deux tableurs complets : 235 lignes chacun, 68 items. Une personne seule : environ 8–12 h (médical) "
        "et 10–15 h (FR/AR). Idéal : deux personnes font indépendamment les mêmes ~47 lignes, puis se partagent le reste. "
        "Plusieurs personnes peuvent annoter les mêmes lignes ; chacune envoie son propre fichier. "
        "Arabe : arabe standard (فصحى), pas le darja. Un « non » sur la traduction est utile. "
        "Remplir seulement les colonnes vides à droite, puis renvoyer clinical_review_PRENOM.csv et native_review_PRENOM.csv.",
    )

    heading(doc, "10. Contact", 1)
    para(
        doc,
        "Questions about a confusing row: send a screenshot of that row plus your comment. "
        "Do not rewrite the English/French/Arabic answers unless we ask you to. "
        "We will thank reviewers in the paper acknowledgements (we will not list you as author unless you want that and also help write).",
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(f"Wrote {OUT}")
    return OUT


if __name__ == "__main__":
    build()
