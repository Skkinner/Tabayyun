import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

import faiss
import numpy as np

from app.modules.discovery.rag import chunking, embeddings, ingest

_cache = {}


def index_dir():
    value = os.getenv("DISCOVERY_RAG_INDEX_DIR", "").strip()
    if value:
        return Path(value)
    return Path(tempfile.gettempdir()) / "talia_discovery_rag"


def docs_fingerprint(directory=None):
    parts = []
    for path in ingest.document_files(directory):
        stat = path.stat()
        parts.append(path.name + ":" + str(stat.st_size) + ":" + str(int(stat.st_mtime)))
    parts.append("size=" + str(chunking.CHUNK_SIZE) + ",overlap=" + str(chunking.OVERLAP))
    return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:20]


def previous_vectors(folder, model):
    meta_path = folder / "meta.json"
    if not meta_path.exists():
        return {}
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if meta.get("model") != model:
            return {}
        chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        vectors = np.load(folder / "vectors.npy")
    except (OSError, ValueError):
        return {}
    result = {}
    for item, vector in zip(chunks, vectors, strict=False):
        result[chunking.Chunk.from_dict(item).fingerprint()] = vector
    return result


def build_index(chunks, directory=None, folder=None):
    folder = Path(folder) if folder else index_dir()
    folder.mkdir(parents=True, exist_ok=True)
    embedder = embeddings.get_embedder()
    known = previous_vectors(folder, embedder.name)
    missing = []
    for item in chunks:
        if item.fingerprint() not in known:
            missing.append(item)
    if missing:
        fresh = embedder.embed_passages([item.text for item in missing])
        for item, vector in zip(missing, fresh, strict=True):
            known[item.fingerprint()] = vector
    dimensions = embedder.dimensions
    vectors = np.zeros((len(chunks), dimensions), dtype="float32")
    for position, item in enumerate(chunks):
        vectors[position] = known[item.fingerprint()]
    index = faiss.IndexFlatIP(dimensions)
    if len(chunks):
        index.add(vectors)
    faiss.write_index(index, str(folder / "index.faiss"))
    np.save(folder / "vectors.npy", vectors)
    (folder / "chunks.json").write_text(
        json.dumps([item.to_dict() for item in chunks], ensure_ascii=False), encoding="utf-8"
    )
    meta = {
        "model": embedder.name,
        "dimensions": dimensions,
        "chunks": len(chunks),
        "documents": sorted({item.source for item in chunks}),
        "fingerprint": docs_fingerprint(directory),
        "chunkSize": chunking.CHUNK_SIZE,
        "overlap": chunking.OVERLAP,
        "reusedVectors": len(chunks) - len(missing),
    }
    (folder / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    _cache.clear()
    return index, chunks, meta


def load_index(folder=None):
    folder = Path(folder) if folder else index_dir()
    try:
        meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
        items = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        index = faiss.read_index(str(folder / "index.faiss"))
    except (OSError, ValueError, RuntimeError):
        return None
    if index.ntotal != len(items) or index.ntotal != meta.get("chunks"):
        return None
    return index, [chunking.Chunk.from_dict(item) for item in items], meta


def ensure_index(directory=None, folder=None, rebuild=False):
    fingerprint = docs_fingerprint(directory)
    model = embeddings.get_embedder().name
    key = (str(folder or index_dir()), fingerprint, model)
    if not rebuild and key in _cache:
        return _cache[key]
    loaded = None if rebuild else load_index(folder)
    if loaded is not None and loaded[2].get("fingerprint") == fingerprint and loaded[2].get("model") == model:
        _cache[key] = loaded
        return loaded
    documents = ingest.load_documents(directory)
    built = build_index(chunking.chunk(documents), directory, folder)
    _cache[key] = built
    return built


if __name__ == "__main__":
    index, chunks, meta = ensure_index(rebuild="--rebuild" in sys.argv)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
