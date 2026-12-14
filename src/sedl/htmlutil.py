from __future__ import annotations

import re
from html.parser import HTMLParser


class _TextExtractor(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "nav", "footer", "header"}

    def __init__(self) -> None:
        super().__init__()
        self._skip = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:  # noqa: ANN001
        if tag in self.SKIP:
            self._skip += 1
        if tag in {"p", "li", "h1", "h2", "h3", "br", "div"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP and self._skip:
            self._skip -= 1
        if tag in {"p", "li", "h1", "h2", "h3"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        text = data.strip()
        if text:
            self.parts.append(text + " ")


def html_to_text(html: str) -> str:
    parser = _TextExtractor()
    parser.feed(html)
    text = "".join(parser.parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    drop = (
        "skip to main content",
        "reading time",
        "© credits",
        "newsroom",
    )
    lines = []
    for line in text.splitlines():
        low = line.strip().casefold()
        if not low or low in drop or low.startswith("who/"):
            continue
        lines.append(line.strip())
    return "\n".join(lines).strip()


SENT_SPLIT = re.compile(r"(?<=[\.!\?؟۔])\s+")


def split_sentences(text: str) -> list[str]:
    chunks = []
    for para in re.split(r"\n+", text):
        para = para.strip()
        if not para:
            continue
        for sent in SENT_SPLIT.split(para):
            sent = sent.strip()
            if 25 <= len(sent) <= 500:
                chunks.append(sent)
    return chunks
