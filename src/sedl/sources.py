from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from .htmlutil import html_to_text, split_sentences
from .io import ROOT

CATALOG = ROOT / "data" / "sources" / "who_factsheets.yaml"
RAW = ROOT / "data" / "raw" / "who"
UA = "TriMedJudge-research/0.2 (academic; WHO fact-sheet cache)"


def load_catalog() -> dict[str, Any]:
    return yaml.safe_load(CATALOG.read_text(encoding="utf-8"))


def fetch_url(url: str, timeout: int = 40) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.status, raw.decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except Exception:
        return 0, ""


def fetch_who(sleep_s: float = 0.4, limit: int = 0) -> dict[str, Any]:
    catalog = load_catalog()
    RAW.mkdir(parents=True, exist_ok=True)
    accessed = date.today().isoformat()
    topics = catalog["topics"][: limit or None]
    kept = []
    skipped = []
    for topic in topics:
        record = {"id": topic["id"], "slug": topic["slug"], "accessed": accessed, "pages": {}}
        ok = True
        for lang in ("en", "fr", "ar"):
            url = catalog["url_template"][lang].format(slug=topic["slug"])
            status, html = fetch_url(url)
            time.sleep(sleep_s)
            if status != 200 or not html:
                ok = False
                skipped.append({"id": topic["id"], "lang": lang, "url": url, "status": status})
                break
            text = html_to_text(html)
            sentences = split_sentences(text)
            page = {
                "url": url,
                "status": status,
                "n_chars": len(text),
                "n_sentences": len(sentences),
                "text": text,
                "sentences": sentences,
            }
            record["pages"][lang] = page
            out = RAW / topic["id"]
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{lang}.html").write_text(html, encoding="utf-8")
            (out / f"{lang}.txt").write_text(text, encoding="utf-8")
            (out / f"{lang}.json").write_text(
                json.dumps({k: v for k, v in page.items() if k != "text"}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        if ok:
            kept.append({"id": topic["id"], "slug": topic["slug"], "accessed": accessed})
            (RAW / topic["id"] / "meta.json").write_text(
                json.dumps(
                    {
                        "id": topic["id"],
                        "slug": topic["slug"],
                        "accessed": accessed,
                        "urls": {lang: record["pages"][lang]["url"] for lang in record["pages"]},
                        "n_sentences": {lang: record["pages"][lang]["n_sentences"] for lang in record["pages"]},
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            print(f"OK {topic['id']}: " + ", ".join(f"{lang}={record['pages'][lang]['n_sentences']} sent" for lang in record["pages"]))
        else:
            print(f"SKIP {topic['id']}")
    manifest = {
        "publisher": catalog["publisher"],
        "accessed": accessed,
        "kept": kept,
        "skipped": skipped,
        "n_kept": len(kept),
    }
    (RAW / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Kept {len(kept)} trilingual fact sheets. Manifest: {RAW / 'manifest.json'}")
    return manifest


def refresh_text_from_html() -> int:
    """Re-extract txt/sentences from cached HTML after extractor changes."""
    n = 0
    for topic_id in list_cached_topics():
        folder = RAW / topic_id
        for lang in ("en", "fr", "ar"):
            html_path = folder / f"{lang}.html"
            if not html_path.exists():
                continue
            text = html_to_text(html_path.read_text(encoding="utf-8"))
            (folder / f"{lang}.txt").write_text(text, encoding="utf-8")
            n += 1
    return n


def list_cached_topics() -> list[str]:
    if not RAW.exists():
        return []
    return sorted(p.name for p in RAW.iterdir() if p.is_dir() and (p / "en.txt").exists())


def load_topic(topic_id: str) -> dict[str, Any]:
    folder = RAW / topic_id
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    pages = {}
    for lang in ("en", "fr", "ar"):
        pages[lang] = {
            "text": (folder / f"{lang}.txt").read_text(encoding="utf-8"),
            "sentences": split_sentences((folder / f"{lang}.txt").read_text(encoding="utf-8")),
            "url": meta["urls"][lang],
        }
    return {"id": topic_id, "meta": meta, "pages": pages}
