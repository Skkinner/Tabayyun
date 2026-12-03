import logging
import os
import re
from pathlib import Path

LOGGER = logging.getLogger("talia.discovery.rag")
DOCS_DIR = Path(__file__).resolve().parents[4] / "data" / "docs"
TEXT_SUFFIXES = (".txt", ".md")
ARABIC_MARKS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ]")


def docs_dir():
    value = os.getenv("DISCOVERY_DOCS_DIR", "").strip()
    if value:
        return Path(value)
    return DOCS_DIR


def clean_text(text):
    text = ARABIC_MARKS.sub("", text or "")
    text = text.replace(" ", " ")
    lines = []
    for line in text.splitlines():
        lines.append(re.sub(r"[ \t]+", " ", line).strip())
    joined = "\n".join(lines)
    return re.sub(r"\n{3,}", "\n\n", joined).strip()


def pdf_pages(path):
    import pdfplumber

    pages = []
    skipped = []
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            text = clean_text(page.extract_text() or "")
            if len(text) < 30:
                skipped.append(number)
                continue
            pages.append({"text": text, "source": path.name, "page": number})
    if skipped:
        LOGGER.warning("%s: skipped %d pages without a text layer: %s", path.name, len(skipped), skipped[:20])
    return pages


def text_pages(path):
    content = path.read_text(encoding="utf-8")
    pages = []
    for number, part in enumerate(content.split("\f"), start=1):
        text = clean_text(part)
        if text:
            pages.append({"text": text, "source": path.name, "page": number})
    return pages


def document_files(directory=None):
    folder = Path(directory) if directory else docs_dir()
    if not folder.exists():
        return []
    files = []
    for path in sorted(folder.iterdir()):
        if path.name.lower() == "readme.md" or path.name.startswith("."):
            continue
        if path.suffix.lower() == ".pdf" or path.suffix.lower() in TEXT_SUFFIXES:
            files.append(path)
    return files


def load_documents(directory=None):
    pages = []
    for path in document_files(directory):
        try:
            if path.suffix.lower() == ".pdf":
                pages = pages + pdf_pages(path)
            else:
                pages = pages + text_pages(path)
        except Exception as error:
            LOGGER.warning("Could not read %s: %s", path.name, error)
    return pages
