from pydantic import BaseModel

from app.modules.discovery.rag import embeddings
from app.modules.discovery.rag.index import ensure_index


class Snippet(BaseModel):
    text: str
    source: str
    page: int
    score: float
    chunk_id: str


def retrieve(query, k=3, directory=None, folder=None):
    if not (query or "").strip():
        return []
    try:
        index, chunks, meta = ensure_index(directory, folder)
    except Exception:
        return []
    if index.ntotal == 0:
        return []
    vector = embeddings.embed_query(query)
    scores, positions = index.search(vector, min(k, index.ntotal))
    results = []
    for score, position in zip(scores[0], positions[0], strict=True):
        if position < 0:
            continue
        item = chunks[position]
        results.append(
            Snippet(
                text=item.text,
                source=item.source,
                page=item.page,
                score=round(float(score), 4),
                chunk_id=item.chunk_id,
            )
        )
    return results


def status(directory=None, folder=None):
    try:
        index, chunks, meta = ensure_index(directory, folder)
    except Exception as error:
        return {"ready": False, "reason": str(error)}
    return {
        "ready": index.ntotal > 0,
        "documents": meta["documents"],
        "chunks": meta["chunks"],
        "model": meta["model"],
    }
