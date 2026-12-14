from sedl.htmlutil import html_to_text, split_sentences
from sedl.retrieve import BM25, tokenize


def test_html_to_text_strips_scripts():
    html = "<html><script>secret()</script><p>Do not take ibuprofen.</p></html>"
    text = html_to_text(html)
    assert "ibuprofen" in text
    assert "secret" not in text


def test_split_sentences_keeps_safety_line():
    sents = split_sentences("Pain can be managed with paracetamol. Do not take ibuprofen or aspirin.")
    assert any("ibuprofen" in s for s in sents)


def test_bm25_ranks_relevant_chunk_first():
    docs = [
        "Malaria is spread by mosquitoes and treated with antimalarial medicines.",
        "Do not take ibuprofen for dengue because of bleeding risk.",
        "Hypertension often has no symptoms.",
    ]
    bm25 = BM25(docs)
    top = bm25.topk("Can I take ibuprofen if I have dengue?", k=1)
    assert top[0][0] == 1
    assert tokenize("Dengue") == ["dengue"]
