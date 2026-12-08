"""FastAPI router for the data module (WBS 3.1.2 · Member 3).

Day 1: every endpoint returned the Demo A fixtures with origin "simulated".
Day 3: quality and cleaning are computed for datasets with a file (origin "computed").
Services replace the fixture calls as they land (profiling 3.2.2, cleaning 3.4.1, matching 3.5.1,
benchmark 3.6.1); the paths and shapes do not change.

  POST /api/projects/{id}/datasets            → Dataset              (multipart upload)
  GET  /api/projects/{id}/datasets            → Dataset[]
  GET  /api/datasets/{id}/quality             → QualityReport
  GET  /api/datasets/{id}/quality/eda         → EDA stats (missing, numbers, top values)
  GET  /api/datasets/{id}/quality/schema      → schema checks (pandera)
  GET  /api/datasets/{id}/quality/report      → HTML report (download)
  GET  /api/datasets/{id}/cleaning            → CleaningResult
  POST /api/datasets/{id}/cleaning/decisions  → CleaningResult
  GET  /api/datasets/{id}/cleaning/export     → CSV
  POST /api/projects/{id}/integration         → IntegrationResult (matching service for Demo A;
                                                 optional leftColumn / rightColumn = column mapping)
  POST /api/projects/{id}/integration/decisions → accept / reject matches under review
  GET  /api/bench/results                     → benchmark JSON
  GET  /api/data/summary                      → module summary (path to confirm with M1)

Member 1 mounts it on Day 6: app.include_router(data_router, prefix="/api").
Until then, mount it locally in your branch only.
"""
from __future__ import annotations

import json
import logging
import re
import uuid
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, File, Query, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from app.core import storage as core_storage
from app.core.errors import AppError
from app.modules.data import stubs
from app.modules.data.rules import pii
from app.modules.data.rules.types import is_blank
from app.modules.data.schemas import (
    CleaningDecision,
    CleaningResult,
    Dataset,
    IntegrationDecisions,
    IntegrationRequest,
    IntegrationResult,
    QualityReport,
)
from app.modules.data.services import (
    approvals_bridge,
    cleaning,
    matching,
    ocr,
    profiling,
    project_link,
    report_html,
    validation,
)

router = APIRouter(tags=["data"])
log = logging.getLogger("talia.data.router")
approvals_bridge.register()   # decisions from the approvals API reach cleaning and matching

FIXTURES = Path(__file__).resolve().parent / "fixtures"
DEMO_A = Path(__file__).resolve().parents[3] / "data" / "demo_a"
BENCH_RESULTS = Path(__file__).resolve().parents[3] / "bench" / "results.json"
MAX_BYTES = 25 * 1024 * 1024
ALLOWED = {"csv", "xlsx", "pdf"}
CHUNK = 1024 * 1024
# Cleaning sessions are per project; the web sends ?projectId=, older callers share "default".
ProjectQuery = Query(cleaning.DEFAULT_PROJECT, alias="projectId")
# Uploaded datasets per project (id → Dataset JSON); refilled from core storage after a restart.
UPLOADS: dict[str, dict[str, dict]] = {}


@lru_cache
def fixture(name: str) -> object:
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


def ok(data: object, origin: str = "simulated") -> dict:
    return {"ok": True, "data": data, "origin": origin, "requestId": f"req_{uuid.uuid4().hex[:8]}"}


def error(status: int, code: str, message: str, **details: object) -> JSONResponse:
    body = {"ok": False, "error": {"code": code, "message": message, "details": details or None},
            "requestId": f"req_{uuid.uuid4().hex[:8]}"}
    return JSONResponse(body, status_code=status)


def dump(model) -> dict:
    return model.model_dump(by_alias=True, mode="json")


def _real(project_id: str) -> bool:
    return bool(project_id) and project_id != cleaning.DEFAULT_PROJECT


def fixture_ids() -> set[str]:
    return {d["id"] for d in fixture("datasets.demo_a")}


def not_found(dataset_id: str) -> JSONResponse:
    return error(404, "NOT_FOUND", f"No dataset {dataset_id}.", datasetId=dataset_id)


def safe_name(value: str) -> str:
    """File-name part for Content-Disposition: letters, digits, _ and - only."""
    return re.sub(r"[^A-Za-z0-9_-]", "_", value)[:80] or "dataset"


def _db_session():
    from sqlmodel import Session

    from app.core.db import get_engine

    return Session(get_engine())


def pdf_table_path(pdf: Path, ocr_status: str = "not_required") -> Path:
    """Where the table read from an uploaded PDF is kept: next to the stored file, so it survives a
    restart and goes away with the project's folder. `.ocr.csv` when it came from OCR."""
    return pdf.with_name(f"{pdf.stem}.{'ocr' if ocr_status == 'done' else 'table'}.csv")


def _kept_pdf_table(pdf: Path) -> tuple[Path, str] | None:
    for status in ("not_required", "done"):
        if pdf_table_path(pdf, status).exists():
            return pdf_table_path(pdf, status), status
    return None


def _pdf_table(pdf: Path, project_id: str) -> tuple[Path | None, str]:
    """(table CSV, ocrStatus) for an uploaded PDF: the kept table, else read it now (text layer, then
    OCR). No table → (None, status): pending without an OCR engine, failed when nothing was found."""
    kept = _kept_pdf_table(pdf)
    if kept is not None:
        return kept
    try:
        read = ocr.read_pdf(pdf.read_bytes(), project_id)
    except Exception:  # noqa: BLE001 — a broken PDF must not fail the upload; it is stored, can be retried
        return None, "failed"
    if read.frame is None or read.frame.empty:
        return None, "pending" if read.ocr_status == "pending" else "failed"
    table = pdf_table_path(pdf, read.ocr_status)
    read.frame.to_csv(table, index=False, encoding="utf-8-sig")
    return table, read.ocr_status


def _dataset_json(project_id: str, dataset_id: str, name: str, ext: str, size: int,
                  path: Path | None) -> dict:
    """Dataset contract for an uploaded file, computed from the file itself (not Demo A).

    PDF: the table read from it (text layer or OCR) is what quality, cleaning and integration use.
    """
    data = {"id": dataset_id, "projectId": project_id, "name": name, "fileName": name, "kind": ext,
            "sizeBytes": size, "rowCount": 0, "columnCount": 0, "schema": {"columns": []},
            "uploadStatus": "uploaded", "piiStatus": "not_checked",
            "ocrStatus": "pending" if ext == "pdf" else "not_required", "origin": "computed"}
    table = path if ext in ("csv", "xlsx") else None
    if path is not None and ext == "pdf":
        table, data["ocrStatus"] = _pdf_table(path, project_id)
    if table is not None:
        df = profiling.read_table(table)
        types = profiling.column_types(df)
        personal = pii.pii_columns(df)   # {column: name | national_id | phone | email}
        cols = []
        for c in df.columns:
            values = [str(v) for v in df[c] if not is_blank(v)]
            # pii kind on the column: the page badges it and never offers it as a join key
            cols.append({"name": str(c), "type": types.get(c, "string"), "nullable": len(values) < len(df),
                         "pii": personal.get(c), "sample": ["•••" if c in personal else v for v in values[:3]]})
        data.update(rowCount=len(df), columnCount=df.shape[1], schema={"columns": cols},
                    piiStatus="found" if personal else "none_found")
        profiling.DATASET_FILES[dataset_id] = table   # quality, cleaning and export now use this table
    return data


def _has_file(dataset_id: str) -> bool:
    """True when the dataset has a table: Demo A, an upload of this run, or one in core storage
    (a PDF once its table was read)."""
    if dataset_id in profiling.DATASET_FILES:
        return True
    try:
        with _db_session() as s:
            row = core_storage.get_for_module(s, dataset_id, "data")
            path = core_storage.open_for_module(s, dataset_id, "data")
            if row.kind in ("csv", "xlsx"):
                profiling.DATASET_FILES[dataset_id] = path
                return True
            kept = _kept_pdf_table(path) if row.kind == "pdf" else None
            if kept is not None:
                profiling.DATASET_FILES[dataset_id] = kept[0]
                return True
    except Exception:  # noqa: BLE001 — unknown id, or no database (module tests)
        pass
    return False


def _read_limited(file: UploadFile) -> bytes | None:
    """The upload's bytes, read in chunks; None as soon as it passes MAX_BYTES."""
    file.file.seek(0)
    parts, total = [], 0
    while chunk := file.file.read(CHUNK):
        total += len(chunk)
        if total > MAX_BYTES:
            return None
        parts.append(chunk)
    return b"".join(parts)


def _store(project_id: str, file: UploadFile, name: str) -> tuple[str, Path, int]:
    """Save through core storage (streamed size check, random names); local fallback without a DB."""
    try:
        with _db_session() as s:
            row = core_storage.save(s, file, owner_module="data", project_id=project_id)
            return row.id, core_storage.path_of(row), row.size_bytes
    except AppError:
        raise
    except Exception as exc:  # noqa: BLE001 — no database or project row (module tests): local folder
        log.info("upload kept in the local folder (%s)", type(exc).__name__)
    content = _read_limited(file)
    if content is None:
        raise AppError("FILE_TOO_LARGE", f"{name} is larger than 25 MB.")
    try:
        stored = stubs.save(project_id, name, content)
    except ValueError as exc:
        raise AppError("VALIDATION", "The project id is not valid.") from exc
    return stored.id, stored.path, stored.size_bytes


# ------------------------------------------------------------------ datasets
@router.post("/projects/{project_id}/datasets")
async def upload_dataset(project_id: str, file: UploadFile = File(...)):
    name = file.filename or "upload"
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in ALLOWED:
        return error(415, "UNSUPPORTED_FILE", f"{name} is not CSV, XLSX or PDF.", fileName=name)
    try:
        file_id, path, size = await run_in_threadpool(_store, project_id, file, name)
    except AppError as exc:
        return error(exc.status_code, exc.code, exc.message, fileName=name)
    stubs.emit(project_id, "profiling", "file uploaded", fileName=name)
    try:   # the real file's rows, columns and schema (personal values never sampled); a PDF's table
        data = await run_in_threadpool(_dataset_json, project_id, file_id, name, ext, size, path)
    except Exception:  # noqa: BLE001 — unreadable table: stored, shown with no schema
        data = _dataset_json(project_id, file_id, name, ext, size, None)
        if ext == "pdf":
            data["ocrStatus"] = "failed"
    UPLOADS.setdefault(project_id, {})[file_id] = data
    project_link.mark_stage(project_id, "data", "done")   # the project has data now
    return ok(dump(Dataset.model_validate(data)))


@router.get("/projects/{project_id}/datasets")
def list_datasets(project_id: str):
    """Demo fixtures plus this project's uploads (from core storage, so they survive a restart)."""
    uploads = UPLOADS.setdefault(project_id, {})
    try:
        with _db_session() as s:
            for row in core_storage.list_for_project(s, project_id, "data"):
                if row.id in uploads:
                    continue
                try:
                    path: Path | None = core_storage.path_of(row)
                    uploads[row.id] = _dataset_json(project_id, row.id, row.original_name, row.kind,
                                                    row.size_bytes, path)
                except Exception:  # noqa: BLE001 — unreadable: list it without a schema
                    uploads[row.id] = _dataset_json(project_id, row.id, row.original_name, row.kind,
                                                    row.size_bytes, None)
    except Exception:  # noqa: BLE001 — no database (module tests): uploads of this run only
        pass
    # The Demo A files belong to a Demo A project only (review: Demo C listed the hospital files).
    demo_a = project_link.is_demo_a(project_id)
    demo = [dict(d, projectId=project_id) for d in fixture("datasets.demo_a")] if demo_a else []
    items = demo + list(uploads.values())
    return ok([dump(Dataset.model_validate(d)) for d in items])


# ------------------------------------------------------------------ quality
@router.get("/datasets/{dataset_id}/quality")
def get_quality(dataset_id: str, project_id: str = ProjectQuery):
    """Computed by the profiler for datasets with a file (Demo A); the fixture for the others.

    A plain `def`: profiling is CPU work, so FastAPI runs it in a worker thread.
    """
    if _has_file(dataset_id):
        events_to = project_id if _real(project_id) else None   # the project's drawer
        report = profiling.profile(dataset_id, events_to)
        if events_to:
            project_link.mark_stage(project_id, "data", "done")
            project_link.mark_stage(project_id, "quality", "done")
        return ok(dump(report), origin="computed")
    if dataset_id not in fixture_ids():
        return not_found(dataset_id)
    return ok(dump(QualityReport.model_validate(dict(fixture("quality.demo_a"), datasetId=dataset_id))))


@router.get("/datasets/{dataset_id}/quality/eda")
def get_quality_eda(dataset_id: str):
    """EDA numbers for the quality page (3.3.2): missing by column, numeric stats, top category values."""
    if not _has_file(dataset_id):
        return error(404, "NOT_FOUND", f"No file for dataset {dataset_id}.", datasetId=dataset_id)
    stats = profiling.eda(profiling.read_table(profiling.DATASET_FILES[dataset_id]))
    return ok({"missingByColumn": stats["missing_by_column"], "numbers": stats["numbers"],
               "categories": stats["categories"]}, origin="computed")


@router.get("/datasets/{dataset_id}/quality/schema")
def get_quality_schema(dataset_id: str, cleaned: bool = False, project_id: str = ProjectQuery):
    """pandera schema checks (3.2.2): the raw file, or with ?cleaned=true the cleaned copy."""
    if not _has_file(dataset_id):
        return error(404, "NOT_FOUND", f"No file for dataset {dataset_id}.", datasetId=dataset_id)
    report = validation.dataset_schema_report(dataset_id, cleaned=cleaned, project_id=project_id)
    return ok(report.to_dict(), origin="computed")


@router.get("/datasets/{dataset_id}/quality/report")
def get_quality_report(dataset_id: str, engine: str = "talia"):
    """Downloadable HTML report (3.2.2). engine=ydata gives the ydata-profiling report when installed."""
    if not _has_file(dataset_id):
        return error(404, "NOT_FOUND", f"No file for dataset {dataset_id}.", datasetId=dataset_id)
    text, used = report_html.dataset_report(dataset_id, engine)
    file_name = f"{safe_name(dataset_id)}_quality_{used}.html"
    return Response(text, media_type="text/html; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{file_name}"'})


# ------------------------------------------------------------------ cleaning
# Datasets with a file (Demo A) go through the cleaning engine (3.4.1); the others answer the fixture.
# Plain `def`: cleaning is CPU work, so FastAPI runs it in a worker thread.
@router.get("/datasets/{dataset_id}/cleaning")
def get_cleaning(dataset_id: str, project_id: str = ProjectQuery):
    if _has_file(dataset_id):
        session = cleaning.session_for(dataset_id, project_id)
        if _real(project_id):
            project_link.cleaning_stage(project_id, session)
        return ok(dump(cleaning.to_result(session)), origin="computed")
    if dataset_id not in fixture_ids():
        return not_found(dataset_id)
    return ok(dump(CleaningResult.model_validate(dict(fixture("cleaning.demo_a"), datasetId=dataset_id))))


@router.post("/datasets/{dataset_id}/cleaning/decisions")
def post_decisions(dataset_id: str, decisions: list[CleaningDecision], project_id: str = ProjectQuery):
    if _has_file(dataset_id):
        session = cleaning.session_for(dataset_id, project_id)
        try:
            cleaning.decide(session, [(d.operation_id, d.decision) for d in decisions])
        except ValueError as exc:
            return error(422, "VALIDATION", str(exc))
        if _real(project_id):
            project_link.cleaning_stage(project_id, session)
        return ok(dump(cleaning.to_result(session)), origin="computed")
    if dataset_id not in fixture_ids():
        return not_found(dataset_id)
    result = CleaningResult.model_validate(dict(fixture("cleaning.demo_a"), datasetId=dataset_id))
    by_id = {d.operation_id: d.decision for d in decisions}
    for op in result.operations:
        op.decision = by_id.get(op.id, op.decision)
    return ok(dump(result))


@router.get("/datasets/{dataset_id}/cleaning/export")
def export_cleaned(dataset_id: str, project_id: str = ProjectQuery):
    """Cleaned CSV (UTF-8 BOM). Only approved operations are applied; the original file is untouched."""
    if _has_file(dataset_id):
        content = cleaning.export_csv(cleaning.session_for(dataset_id, project_id))
    elif dataset_id in fixture_ids():
        content = (DEMO_A / "er_visits_model_ready.csv").read_bytes()
    else:
        return not_found(dataset_id)
    file_name = f"{safe_name(dataset_id)}_clean.csv"
    return Response(content, media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{file_name}"'})


# ------------------------------------------------------------------ integration
# Demo A (ds_er_visits ↔ ds_hospitals) runs the matching service (3.5.1); other pairs: NOT_FOUND, or skipped.
def _computed_pair(req: IntegrationRequest | IntegrationDecisions) -> bool:
    return req.left_dataset_id in profiling.DATASET_FILES and req.right_dataset_id in matching.REFERENCE_FILES


@router.post("/projects/{project_id}/integration")
def post_integration(project_id: str, req: IntegrationRequest):
    session = None
    if _computed_pair(req):
        try:
            session = matching.session_for(project_id, req.left_dataset_id, req.right_dataset_id,
                                           req.left_column, req.right_column)
        except ValueError as exc:
            if not req.skip and (req.left_column or req.right_column):   # column mapping: unknown or personal-data column
                return error(422, "VALIDATION", str(exc))
            # The file has no column for this reference list (building permits ↔ hospitals): answered below.
    if session is not None:
        if req.skip:   # kept on the session: a reload or a later call still answers "skipped"
            matching.set_skipped(session, True)
        elif req.resume or req.left_column or req.right_column:   # the way back: undo Skip, or map columns
            matching.set_skipped(session, False)
        project_link.integration_stage(project_id, session)
        return ok(dump(matching.to_result(session)), origin="computed")
    data = dict(fixture("integration.demo_a"), leftDatasetId=req.left_dataset_id, rightDatasetId=req.right_dataset_id)
    if not req.skip:   # 5.3.1: no reference list for this pair → say so instead of showing Demo A matches
        return error(404, "NOT_FOUND", "There is no reference list or shared column for these files.",
                     leftDatasetId=req.left_dataset_id, rightDatasetId=req.right_dataset_id)
    data.update(matches=[], matchedCount=0, unmatchedCount=0, skipped=True, mergedPreview=[])
    project_link.mark_stage(project_id, "integration", "skipped")   # a file with nothing to link to
    return ok(dump(IntegrationResult.model_validate(data)))


@router.post("/projects/{project_id}/integration/decisions")
def post_integration_decisions(project_id: str, req: IntegrationDecisions):
    """accepted / rejected for matches that need review (module endpoint, not in Contracts v1)."""
    if not _computed_pair(req):
        return error(404, "NOT_FOUND", "No computed integration for these datasets.")
    session = matching.session_for(project_id, req.left_dataset_id, req.right_dataset_id)
    try:
        matching.decide(session, [(d.match_id, d.decision) for d in req.decisions])
    except ValueError as exc:
        return error(422, "VALIDATION", str(exc))
    project_link.integration_stage(project_id, session)
    return ok(dump(matching.to_result(session)), origin="computed")


# ------------------------------------------------------------------ benchmark and summary
@router.get("/bench/results")
async def get_bench_results():
    """bench/results.json from `python -m bench.cli` (3.6.1); the fixture before the first run."""
    if BENCH_RESULTS.exists():
        data = json.loads(BENCH_RESULTS.read_text(encoding="utf-8"))
        data.pop("perSeed", None)
        return ok(data, origin="computed")
    return ok(fixture("bench.results"))


@router.get("/data/summary")
async def get_data_summary():
    return ok(fixture("summary"))
