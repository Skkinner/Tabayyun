import logging
import os
import re
import unicodedata
from pathlib import Path

LOGGER = logging.getLogger("talia.discovery.rag")
DOCS_DIR = Path(__file__).resolve().parents[4] / "data" / "docs"
TEXT_SUFFIXES = (".txt", ".md")
ARABIC_MARKS = re.compile("[ؐ-ًؚ-ٰٟۖ-ۭـ]")
ARABIC_LETTERS = re.compile("[ء-ي]")
LTR_RUN = re.compile(r"[0-9A-Za-z](?:[0-9A-Za-z./:%_,-]*[0-9A-Za-z])?")
LAM_ALEF = [("لأا", "ألا"), ("لإا", "إلا"), ("لآا", "آلا"), ("لاا", "الا")]
LONE_AL = re.compile(r"(?<!\S)ال(?!\S)")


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


def looks_reversed(text):
    starts = 0
    ends = 0
    for word in text.split():
        if len(word) > 3 and word.startswith("ال"):
            starts = starts + 1
        if len(word) > 3 and word.endswith("لا"):
            ends = ends + 1
    return ends >= 3 and ends > starts


def flip_back(match):
    return match.group(0)[::-1]


def unreverse_line(line):
    if not ARABIC_LETTERS.search(line):
        return line
    for joined, apart in LAM_ALEF:
        line = line.replace(joined, apart)
    line = LTR_RUN.sub(flip_back, line[::-1])
    return LONE_AL.sub("لا", line)


def fix_arabic_order(text):
    if not looks_reversed(text):
        return text
    lines = []
    for line in text.splitlines():
        lines.append(unreverse_line(line))
    return "\n".join(lines)


def pdf_pages(path):
    import pdfplumber

    pages = []
    skipped = []
    with pdfplumber.open(path) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            raw = unicodedata.normalize("NFKC", page.extract_text() or "")
            text = clean_text(fix_arabic_order(raw))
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
