# Discovery RAG (WBS 2.6.0)

Retrieval over data-governance documents, used by the report writer (2.6.1) to ground the context and risk sections.

## Corpus

The PDFs live in `apps/api/data/docs` (see the README there for sources, dates and licences). Any `.pdf`, `.txt` or `.md` file in that folder is indexed, except `README.md`. `.txt` files can hold a clean text version of a document; form feeds (`\f`) separate pages.

## Pipeline

`ingest.py` → `chunking.py` → `embeddings.py` → `index.py` → `retrieve.py`

| Step | Decision |
|---|---|
| Ingest | pdfplumber text per page; Arabic diacritics and tatweel removed, spaces collapsed. Pages with fewer than 30 characters (scanned pages without a text layer) are skipped and logged. Some PDFs store Arabic in visual order, so the text comes out reversed ("ةمكوح" for "حوكمة"). When a page looks reversed (more words ending in "لا" than starting with "ال"), each Arabic line is flipped back, with numbers and Latin text kept in order and the most common joined lam-alef letters (as in "الأ" and "الا") repaired; a few mid-word ones stay wrong. 22 image-only pages of `ndmo_policies_ar.pdf` have no text layer and are skipped; OCR is out of scope. |
| Chunk | Paragraphs are packed up to **900 characters** with **150 characters of overlap**; a paragraph longer than that is split at a space. Chunks never cross a page, so every chunk keeps its exact source file and page. The last heading seen on the page is stored with the chunk. 900 characters is roughly 150–220 English words or a short policy clause, which fits the 512-token limit of the model with room for the prefix. |
| Embed | `intfloat/multilingual-e5-small` with the `passage: ` and `query: ` prefixes, normalized vectors, so Arabic questions can find English text and the reverse. If the model cannot be loaded (offline, package missing) the code falls back to a character n-gram hashing embedder and says so in `meta.json`; set `DISCOVERY_EMBEDDER=hash` to force it. |
| Index | FAISS `IndexFlatIP` (cosine on normalized vectors) saved with `chunks.json`, `vectors.npy` and `meta.json` in `DISCOVERY_RAG_INDEX_DIR` (default: the system temp folder, `talia_discovery_rag`). The index rebuilds automatically when a document, the chunk settings or the model change; vectors of unchanged chunks are reused. |
| Retrieve | `retrieve(query, k=3) -> list[Snippet(text, source, page, score, chunk_id)]`. Returns an empty list when there are no documents, so the report can omit governance context with a note. |

## Commands

From `apps/api`:

```
uv run python -m app.modules.discovery.rag.index --rebuild
uv run python -m app.modules.discovery.rag.evaluate --write
```

The first run downloads the e5 model (about 470 MB) from Hugging Face.

## Evaluation

`eval_questions.json` holds 10 questions (5 English, 5 Arabic) with the terms a relevant passage must contain. Question q06 also accepts "مكتب الجهة": the Arabic NDMO policies define this term for an entity's data management office (definitions, page 15) and use it instead of the full name. It was added after the first run, once the retrieved passages had been read. `evaluate.py` prints, for each question, how many of the top 3 results are relevant and where they come from, plus the share of questions with at least one relevant result.

Results, written by `uv run python -m app.modules.discovery.rag.evaluate --write`:

<!-- results start -->
Run: 2026-12-06 · Model: intfloat/multilingual-e5-small · chunks: 805 · documents: deloitte_ndmo_summary.pdf, moh_data_governance_policy.pdf, ndmo_dm_pdp_standards_en.pdf, ndmo_policies_ar.pdf

| Id | Lang | Question | Relevant in top 3 | Sources |
|---|---|---|---|---|
| q01 | en | What are the dimensions of data quality? | 3 | ndmo_dm_pdp_standards_en.pdf p.43; moh_data_governance_policy.pdf p.14; ndmo_dm_pdp_standards_en.pdf p.53 |
| q02 | ar | ما أبعاد جودة البيانات؟ | 1 | ndmo_policies_ar.pdf p.77; ndmo_policies_ar.pdf p.63; ndmo_policies_ar.pdf p.12 |
| q03 | en | How must personal data be protected before it is processed? | 3 | moh_data_governance_policy.pdf p.61; moh_data_governance_policy.pdf p.63; moh_data_governance_policy.pdf p.61 |
| q04 | ar | ما متطلبات حماية البيانات الشخصية؟ | 3 | ndmo_policies_ar.pdf p.99; ndmo_policies_ar.pdf p.50; ndmo_policies_ar.pdf p.120 |
| q05 | en | Who is responsible for data governance inside an entity? | 3 | moh_data_governance_policy.pdf p.57; ndmo_dm_pdp_standards_en.pdf p.22; moh_data_governance_policy.pdf p.54 |
| q06 | ar | ما دور مكتب إدارة البيانات في الجهة؟ | 3 | ndmo_policies_ar.pdf p.82; ndmo_policies_ar.pdf p.83; ndmo_policies_ar.pdf p.82 |
| q07 | en | How should government data be classified? | 3 | ndmo_dm_pdp_standards_en.pdf p.135; moh_data_governance_policy.pdf p.50; moh_data_governance_policy.pdf p.55 |
| q08 | ar | ما مستويات تصنيف البيانات؟ | 3 | ndmo_policies_ar.pdf p.60; ndmo_policies_ar.pdf p.41; ndmo_policies_ar.pdf p.30 |
| q09 | en | What are the rules for sharing data between government entities? | 2 | ndmo_dm_pdp_standards_en.pdf p.145; moh_data_governance_policy.pdf p.43; moh_data_governance_policy.pdf p.44 |
| q10 | ar | ما ضوابط مشاركة البيانات بين الجهات؟ | 3 | ndmo_policies_ar.pdf p.65; ndmo_policies_ar.pdf p.65; ndmo_policies_ar.pdf p.62 |

Questions with at least one relevant result: 100% · precision@3: 0.9
<!-- results end -->

The unit tests (`tests/test_rag.py`) use a small synthetic corpus and the hashing embedder, so they run offline.
