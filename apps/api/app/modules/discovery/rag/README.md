# Discovery RAG (WBS 2.6.0)

Retrieval over data-governance documents, used by the report writer (2.6.1) to ground the context and risk sections.

## Corpus

The PDFs live in `apps/api/data/docs` (see the README there for sources, dates and licences). Any `.pdf`, `.txt` or `.md` file in that folder is indexed, except `README.md`. `.txt` files can hold a clean text version of a document; form feeds (`\f`) separate pages.

## Pipeline

`ingest.py` → `chunking.py` → `embeddings.py` → `index.py` → `retrieve.py`

| Step | Decision |
|---|---|
| Ingest | pdfplumber text per page; Arabic diacritics and tatweel removed, spaces collapsed. Pages with fewer than 30 characters (scanned pages without a text layer) are skipped and logged. |
| Chunk | Paragraphs are packed up to **900 characters** with **150 characters of overlap**; a paragraph longer than that is split at a space. Chunks never cross a page, so every chunk keeps its exact source file and page. The last heading seen on the page is stored with the chunk. 900 characters is roughly 150–220 English words or a short policy clause, which fits the 512-token limit of the model with room for the prefix. |
| Embed | `intfloat/multilingual-e5-small` with the `passage: ` and `query: ` prefixes, normalized vectors, so Arabic questions can find English text and the reverse. If the model cannot be loaded (offline, package missing) the code falls back to a character n-gram hashing embedder and says so in `meta.json`; set `DISCOVERY_EMBEDDER=hash` to force it. |
| Index | FAISS `IndexFlatIP` (cosine on normalized vectors) saved with `chunks.json`, `vectors.npy` and `meta.json` in `DISCOVERY_RAG_INDEX_DIR` (default: the system temp folder, `talia_discovery_rag`). The index rebuilds automatically when a document, the chunk settings or the model change; vectors of unchanged chunks are reused. |
| Retrieve | `retrieve(query, k=3) -> list[Snippet(text, source, page, score, chunk_id)]`. Returns an empty list when there are no documents, so the report can omit governance context with a note. |

## Commands

From `apps/api`:

```
uv run python -m app.modules.discovery.rag.index --rebuild
uv run python -m app.modules.discovery.rag.evaluate
```

The first run downloads the e5 model (about 470 MB) from Hugging Face.

## Evaluation

`eval_questions.json` holds 10 questions (5 English, 5 Arabic) with the terms a relevant passage must contain. `evaluate.py` prints, for each question, how many of the top 3 results are relevant and where they come from, plus the share of questions with at least one relevant result.

Results: pending until the three documents are added to `apps/api/data/docs`. Paste the table printed by `evaluate.py` here.

The unit tests (`tests/test_rag.py`) use a small synthetic corpus and the hashing embedder, so they run offline.
