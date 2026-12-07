import hashlib
import re

CHUNK_SIZE = 900
OVERLAP = 150
HEADING = re.compile(r"^(\d+(\.\d+)*[.)]?\s+\S.{0,80}|[A-Z][A-Za-z ,&/-]{3,80})$")


class Chunk:
    def __init__(self, chunk_id, text, source, page, heading=""):
        self.chunk_id = chunk_id
        self.text = text
        self.source = source
        self.page = page
        self.heading = heading

    def to_dict(self):
        return {
            "id": self.chunk_id,
            "text": self.text,
            "source": self.source,
            "page": self.page,
            "heading": self.heading,
        }

    @staticmethod
    def from_dict(data):
        return Chunk(data["id"], data["text"], data["source"], data["page"], data.get("heading", ""))

    def fingerprint(self):
        return hashlib.sha1(self.text.encode("utf-8")).hexdigest()


def paragraphs_of(text):
    blocks = []
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if block:
            blocks.append(block)
    return blocks


def is_heading(block):
    return "\n" not in block and len(block) <= 90 and bool(HEADING.match(block))


def split_long(text, size, overlap):
    pieces = []
    start = 0
    while start < len(text):
        end = min(len(text), start + size)
        if end < len(text):
            space = text.rfind(" ", start + size // 2, end)
            if space > start:
                end = space
        pieces.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return [piece for piece in pieces if piece]


def chunk(documents, size=CHUNK_SIZE, overlap=OVERLAP):
    chunks = []
    for document in documents:
        heading = ""
        current = ""
        count = 0
        pieces = []
        for block in paragraphs_of(document["text"]):
            if is_heading(block):
                heading = block
            if len(block) > size:
                if current:
                    pieces.append((current, heading))
                    current = ""
                for part in split_long(block, size, overlap):
                    pieces.append((part, heading))
                continue
            if current and len(current) + len(block) + 2 > size:
                pieces.append((current, heading))
                tail = current[-overlap:]
                space = tail.find(" ")
                current = (tail[space + 1 :] if space >= 0 else tail) + "\n\n" + block
            else:
                current = (current + "\n\n" + block) if current else block
        if current:
            pieces.append((current, heading))
        for text, title in pieces:
            count = count + 1
            chunk_id = document["source"] + "#p" + str(document["page"]) + "-" + str(count)
            chunks.append(Chunk(chunk_id, text, document["source"], document["page"], title))
    return chunks
