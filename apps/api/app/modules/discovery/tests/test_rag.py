import json

import pytest

from app.modules.discovery.rag import chunking, embeddings, evaluate, index, ingest, retrieve

ENGLISH = (
    "Data Quality\n\n"
    "Data quality is measured by completeness, accuracy, consistency, timeliness and validity. "
    "Each entity defines quality rules for its critical data elements "
    "and reports issues to the data management office."
    "\f"
    "Data Classification\n\n"
    "Government data is classified into four levels: top secret, secret, restricted and public. "
    "The data owner decides the classification level and reviews it regularly."
    "\f"
    "Data Sharing\n\n"
    "A data sharing request states the purpose, the legal basis and the data required. "
    "Entities share only the minimum data needed for the purpose."
)
ARABIC = (
    "حماية البيانات الشخصية\n\n"
    "لا تعالج الجهة البيانات الشخصية إلا بعد موافقة صاحب البيانات أو وجود سند نظامي، "
    "وتحفظها بشكل آمن."
    "\f"
    "مكتب إدارة البيانات\n\n"
    "يتولى مكتب إدارة البيانات في الجهة وضع السياسات ومتابعة الالتزام بها وتعيين أمناء البيانات."
)


def tiny_pdf(path, pages):
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        None,
        "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    kids = []
    for lines in pages:
        content = "BT /F1 12 Tf 72 720 Td " + " ".join("(" + line + ") Tj 0 -16 Td" for line in lines) + " ET"
        objects.append("<< /Length " + str(len(content)) + " >>\nstream\n" + content + "\nendstream")
        content_id = len(objects)
        objects.append(
            "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            + "/Resources << /Font << /F1 3 0 R >> >> /Contents "
            + str(content_id)
            + " 0 R >>"
        )
        kids.append(str(len(objects)) + " 0 R")
    objects[1] = "<< /Type /Pages /Kids [" + " ".join(kids) + "] /Count " + str(len(kids)) + " >>"
    output = "%PDF-1.4\n"
    offsets = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(output.encode("latin-1")))
        output = output + str(number) + " 0 obj\n" + body + "\nendobj\n"
    start = len(output.encode("latin-1"))
    output = output + "xref\n0 " + str(len(objects) + 1) + "\n0000000000 65535 f \n"
    for offset in offsets:
        output = output + str(offset).zfill(10) + " 00000 n \n"
    output = (
        output
        + "trailer\n<< /Size "
        + str(len(objects) + 1)
        + " /Root 1 0 R >>\nstartxref\n"
        + str(start)
        + "\n%%EOF\n"
    )
    path.write_bytes(output.encode("latin-1"))


@pytest.fixture
def corpus(tmp_path, monkeypatch):
    monkeypatch.setenv("DISCOVERY_EMBEDDER", "hash")
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "governance_en.txt").write_text(ENGLISH, encoding="utf-8")
    (docs / "governance_ar.txt").write_text(ARABIC, encoding="utf-8")
    (docs / "README.md").write_text("Not a source document.", encoding="utf-8")
    folder = tmp_path / "index"
    index._cache.clear()
    return docs, folder


def test_text_documents_keep_source_and_page(corpus):
    docs, folder = corpus
    pages = ingest.load_documents(docs)
    assert [(page["source"], page["page"]) for page in pages] == [
        ("governance_ar.txt", 1),
        ("governance_ar.txt", 2),
        ("governance_en.txt", 1),
        ("governance_en.txt", 2),
        ("governance_en.txt", 3),
    ]


def test_pdf_pages_keep_page_numbers_and_skip_pages_without_text(tmp_path):
    path = tmp_path / "standards.pdf"
    tiny_pdf(
        path,
        [
            ["Data Governance", "Every entity appoints a chief data officer."],
            [],
            ["Open Data", "Public datasets are published."],
        ],
    )
    pages = ingest.load_documents(tmp_path)
    assert [page["page"] for page in pages] == [1, 3]
    assert pages[0]["source"] == "standards.pdf"
    assert "chief data officer" in pages[0]["text"]


def test_clean_text_removes_arabic_marks_and_extra_spaces():
    assert ingest.clean_text("البَيَانَات   الشخصـــية\n\n\n\nنص") == "البيانات الشخصية\n\nنص"


def test_every_chunk_keeps_its_metadata_and_size():
    long_page = {
        "text": "Data Governance\n\n" + ("Every entity keeps a register of its data assets. " * 60),
        "source": "a.pdf",
        "page": 7,
    }
    chunks = chunking.chunk(
        [long_page, {"text": "Short page.", "source": "b.pdf", "page": 1}], size=400, overlap=80
    )
    assert len(chunks) > 3
    for item in chunks:
        assert item.source in ("a.pdf", "b.pdf") and item.page in (7, 1)
        assert len(item.text) <= 480
        assert item.chunk_id.startswith(item.source + "#p" + str(item.page))
    assert len({item.chunk_id for item in chunks}) == len(chunks)
    assert chunks[0].heading == "Data Governance"


def test_english_question_finds_the_classification_page(corpus):
    docs, folder = corpus
    results = retrieve.retrieve("How should government data be classified?", 3, docs, folder)
    assert results[0].source == "governance_en.txt" and results[0].page == 2
    assert results[0].score >= results[-1].score
    assert len(results) == 3


def test_arabic_question_finds_the_arabic_page(corpus):
    docs, folder = corpus
    results = retrieve.retrieve("ما دور مكتب إدارة البيانات؟", 3, docs, folder)
    assert results[0].source == "governance_ar.txt" and results[0].page == 2


def test_index_is_saved_and_reused(corpus):
    docs, folder = corpus
    first = index.ensure_index(docs, folder)
    assert (folder / "index.faiss").exists() and (folder / "meta.json").exists()
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    assert meta["model"] == embeddings.HASH_NAME and meta["chunks"] == first[0].ntotal
    index._cache.clear()
    loaded = index.load_index(folder)
    assert loaded is not None and loaded[0].ntotal == first[0].ntotal


def test_changed_documents_rebuild_the_index_and_reuse_vectors(corpus):
    docs, folder = corpus
    before = index.ensure_index(docs, folder)
    (docs / "extra.txt").write_text(
        "Open Data\n\nPublic datasets are published with a licence.", encoding="utf-8"
    )
    after = index.ensure_index(docs, folder)
    assert after[0].ntotal == before[0].ntotal + 1
    assert after[2]["reusedVectors"] == before[0].ntotal


def test_broken_metadata_rebuilds_the_index(corpus):
    docs, folder = corpus
    index.ensure_index(docs, folder)
    (folder / "chunks.json").write_text("[]", encoding="utf-8")
    index._cache.clear()
    assert index.load_index(folder) is None
    rebuilt = index.ensure_index(docs, folder)
    assert rebuilt[0].ntotal > 0


def test_missing_documents_return_no_snippets(tmp_path, monkeypatch):
    monkeypatch.setenv("DISCOVERY_EMBEDDER", "hash")
    index._cache.clear()
    assert retrieve.retrieve("data quality", 3, tmp_path / "empty", tmp_path / "index") == []
    assert retrieve.status(tmp_path / "empty", tmp_path / "index")["ready"] is False
    assert retrieve.retrieve("   ", 3, tmp_path, tmp_path / "index") == []


def test_evaluation_counts_relevant_results(corpus):
    docs, folder = corpus
    questions = [
        {
            "id": "a",
            "language": "en",
            "question": "What are the data quality dimensions?",
            "expected": ["completeness"],
        },
        {
            "id": "b",
            "language": "ar",
            "question": "متى تعالج الجهة البيانات الشخصية؟",
            "expected": ["موافقة صاحب البيانات"],
        },
    ]
    result = evaluate.evaluate(questions, 3, docs, folder)
    assert result["hitRate"] == 1.0
    assert result["rows"][0]["sources"][0] == "governance_en.txt p.1"


def test_the_shipped_question_set_has_ten_questions_in_two_languages():
    data = json.loads(evaluate.QUESTIONS_FILE.read_text(encoding="utf-8"))
    languages = [item["language"] for item in data["questions"]]
    assert len(languages) == 10
    assert languages.count("en") == 5 and languages.count("ar") == 5


def test_e5_model_falls_back_to_hashing_when_it_cannot_load(monkeypatch):
    def broken():
        raise OSError("no internet")

    monkeypatch.setenv("DISCOVERY_EMBEDDER", "e5")
    monkeypatch.setattr(embeddings, "E5Embedder", broken)
    embeddings._loaded.clear()
    assert embeddings.get_embedder().name == embeddings.HASH_NAME
    embeddings._loaded.clear()


def test_results_are_written_between_the_markers(tmp_path, monkeypatch):
    readme = tmp_path / "README.md"
    readme.write_text("Intro\n" + evaluate.START + "\nold\n" + evaluate.END + "\nAfter\n", encoding="utf-8")
    monkeypatch.setattr(evaluate, "README_FILE", readme)
    evaluate.write_results("new table")
    text = readme.read_text(encoding="utf-8")
    assert "new table" in text
    assert "old" not in text
    assert text.startswith("Intro\n") and text.endswith("\nAfter\n")


def test_reversed_arabic_pdf_text_is_put_back_in_order():
    extracted = "ةمكوح تاسايس\nةينطولا تانايبلا\nيناثلا رادصلأا\nم2021/05/26 خيراتلا"
    fixed = ingest.fix_arabic_order(extracted)
    assert fixed.split("\n") == ["سياسات حوكمة", "البيانات الوطنية", "الأصدار الثاني", "التاريخ 2021/05/26م"]


def test_reversed_arabic_lines_keep_english_lines_as_they_are():
    extracted = (
        "ةهجلا لخاد تايلوؤسملاو راودلأا .4.1.6\nتانايبلا فينصت تايوتسم\n"
        "ةينطولا تانايبلا ةمكوح\nData Governance Office 12"
    )
    fixed = ingest.fix_arabic_order(extracted).split("\n")
    assert fixed[0].endswith("الأدوار والمسؤوليات داخل الجهة")
    assert fixed[1] == "مستويات تصنيف البيانات"
    assert fixed[2] == "حوكمة البيانات الوطنية"
    assert fixed[3] == "Data Governance Office 12"


def test_reversed_words_that_start_with_hamza_or_hold_lam_alef_are_fixed():
    extracted = "ىلإ ةيلآ يجيتارتسلاا لا رصحلا\nةينطولا تانايبلا"
    fixed = ingest.fix_arabic_order(extracted).split("\n")
    assert fixed[0] == "الحصر لا الاستراتيجي آلية إلى"
    assert fixed[1] == "البيانات الوطنية"


def test_arabic_text_in_normal_order_is_not_changed():
    text = "سياسة حوكمة البيانات الوطنية والتصنيف والمشاركة والتاريخ"
    assert ingest.fix_arabic_order(text) == text
    assert ingest.fix_arabic_order("Data classification levels") == "Data classification levels"
