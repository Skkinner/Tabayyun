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
import uuid
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, File, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from app.modules.data import stubs
from app.modules.data.services import cleaning, matching, ocr, profiling, report_html, validation
from app.modules.data.schemas import (
    CleaningDecision,
    CleaningResult,
    Dataset,
    IntegrationDecisions,
    IntegrationRequest,
    IntegrationResult,
    QualityReport,
)

router = APIRouter(tags=["data"])

FIXTURES = Path(__file__).resolve().parent / "fixtures"
DEMO_A = Path(__file__).resolve().parents[3] / "data" / "demo_a"
BENCH_RESULTS = Path(__file__).resolve().parents[3] / "bench" / "results.json"
MAX_BYTES = 25 * 1024 * 1024
ALLOWED = {"csv", "xlsx", "pdf"}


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


# ------------------------------------------------------------------ datasets
@router.post("/projects/{project_id}/datasets")
async def upload_dataset(project_id: str, file: UploadFile = File(...)):
    name = file.filename or "upload"
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext not in ALLOWED:
        return error(415, "UNSUPPORTED_FILE", f"{name} is not CSV, XLSX or PDF.", fileName=name)
    content = await file.read()
    if len(content) > MAX_BYTES:
        return error(413, "FILE_TOO_LARGE", f"{name} is larger than 25 MB.", fileName=name)
    stored = stubs.save(project_id, name, content)
    stubs.emit(project_id, "profiling", "file uploaded", fileName=name)
    # Day 1: answer with the Demo A dataset shape; profiling (3.2.2) fills the real schema.
    base = next(d for d in fixture("datasets.demo_a") if d["uploadStatus"] == "uploaded")
    data = dict(base, id=stored.id, projectId=project_id, name=name, fileName=name, kind=ext,
                sizeBytes=stored.size_bytes, ocrStatus="pending" if ext == "pdf" else "not_required")
    if ext == "pdf":   # 3.7.1: text-layer table, else OCR of the scanned pages (pending without an engine)
        data["ocrStatus"] = await run_in_threadpool(_pdf_ocr_status, content, project_id)
    return ok(dump(Dataset.model_validate(data)))


def _pdf_ocr_status(content: bytes, project_id: str) -> str:
    try:
        return ocr.read_pdf(content, project_id).ocr_status
    except Exception:  # a broken PDF must not fail the upload; the file is stored, OCR can be retried
        return "failed"


@router.get("/projects/{project_id}/datasets")
async def list_datasets(project_id: str):
    items = [dict(d, projectId=project_id) for d in fixture("datasets.demo_a")]
    return ok([dump(Dataset.model_validate(d)) for d in items])


# ------------------------------------------------------------------ quality
@router.get("/datasets/{dataset_id}/quality")
def get_quality(dataset_id: str):
    """Computed by the profiler for datasets with a file (Demo A); the fixture for the others.

    A plain `def`: profiling is CPU work, so FastAPI runs it in a worker thread.
    """
    if dataset_id in profiling.DATASET_FILES:
        return ok(dump(profiling.profile(dataset_id)), origin="computed")
    return ok(dump(QualityReport.model_validate(dict(fixture("quality.demo_a"), datasetId=dataset_id))))


@router.get("/datasets/{dataset_id}/quality/eda")
def get_quality_eda(dataset_id: str):
    """EDA numbers for the quality page (3.3.2): missing by column, numeric stats, top category values."""
    if dataset_id not in profiling.DATASET_FILES:
        return error(404, "NOT_FOUND", f"No file for dataset {dataset_id}.", datasetId=dataset_id)
    stats = profiling.eda(profiling.read_table(profiling.DATASET_FILES[dataset_id]))
    return ok({"missingByColumn": stats["missing_by_column"], "numbers": stats["numbers"],
               "categories": stats["categories"]}, origin="computed")


@router.get("/datasets/{dataset_id}/quality/schema")
def get_quality_schema(dataset_id: str, cleaned: bool = False):
    """pandera schema checks (3.2.2): the raw file, or with ?cleaned=true the cleaned copy."""
    if dataset_id not in profiling.DATASET_FILES:
        return error(404, "NOT_FOUND", f"No file for dataset {dataset_id}.", datasetId=dataset_id)
    return ok(validation.dataset_schema_report(dataset_id, cleaned=cleaned).to_dict(), origin="computed")


@router.get("/datasets/{dataset_id}/quality/report")
def get_quality_report(dataset_id: str, engine: str = "talia"):
    """Downloadable HTML report (3.2.2). engine=ydata gives the ydata-profiling report when installed."""
    if dataset_id not in profiling.DATASET_FILES:
        return error(404, "NOT_FOUND", f"No file for dataset {dataset_id}.", datasetId=dataset_id)
    text, used = report_html.dataset_report(dataset_id, engine)
    return Response(text, media_type="text/html; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{dataset_id}_quality_{used}.html"'})


# ------------------------------------------------------------------ cleaning
# Datasets with a file (Demo A) go through the cleaning engine (3.4.1); the others answer the fixture.
# Plain `def`: cleaning is CPU work, so FastAPI runs it in a worker thread.
@router.get("/datasets/{dataset_id}/cleaning")
def get_cleaning(dataset_id: str):
    if dataset_id in profiling.DATASET_FILES:
        return ok(dump(cleaning.to_result(cleaning.session_for(dataset_id))), origin="computed")
    return ok(dump(CleaningResult.model_validate(dict(fixture("cleaning.demo_a"), datasetId=dataset_id))))


@router.post("/datasets/{dataset_id}/cleaning/decisions")
def post_decisions(dataset_id: str, decisions: list[CleaningDecision]):
    if dataset_id in profiling.DATASET_FILES:
        session = cleaning.session_for(dataset_id)
        try:
            cleaning.decide(session, [(d.operation_id, d.decision) for d in decisions])
        except ValueError as exc:
            return error(422, "VALIDATION", str(exc))
        return ok(dump(cleaning.to_result(session)), origin="computed")
    result = CleaningResult.model_validate(dict(fixture("cleaning.demo_a"), datasetId=dataset_id))
    by_id = {d.operation_id: d.decision for d in decisions}
    for op in result.operations:
        op.decision = by_id.get(op.id, op.decision)
    return ok(dump(result))


@router.get("/datasets/{dataset_id}/cleaning/export")
def export_cleaned(dataset_id: str):
    """Cleaned CSV (UTF-8 BOM). Only approved operations are applied; the original file is untouched."""
    if dataset_id in profiling.DATASET_FILES:
        content = cleaning.export_csv(cleaning.session_for(dataset_id))
    else:
        content = (DEMO_A / "er_visits_model_ready.csv").read_bytes()
    return Response(content, media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{dataset_id}_clean.csv"'})


# ------------------------------------------------------------------ integration
# Demo A (ds_er_visits ↔ ds_hospitals) runs the matching service (3.5.1); other pairs: NOT_FOUND, or skipped.
def _computed_pair(req: IntegrationRequest | IntegrationDecisions) -> bool:
    return req.left_dataset_id in profiling.DATASET_FILES and req.right_dataset_id in matching.REFERENCE_FILES


@router.post("/projects/{project_id}/integration")
def post_integration(project_id: str, req: IntegrationRequest):
    if _computed_pair(req):
        try:
            session = matching.session_for(project_id, req.left_dataset_id, req.right_dataset_id,
                                           req.left_column, req.right_column)
        except ValueError as exc:   # column mapping: unknown or personal-data column
            return error(422, "VALIDATION", str(exc))
        return ok(dump(matching.to_result(session, skipped=req.skip)), origin="computed")
    data = dict(fixture("integration.demo_a"), leftDatasetId=req.left_dataset_id, rightDatasetId=req.right_dataset_id)
    if not req.skip:   # 5.3.1: no reference list for this pair → say so instead of showing Demo A matches
        return error(404, "NOT_FOUND", "There is no reference list or shared column for these files.",
                     leftDatasetId=req.left_dataset_id, rightDatasetId=req.right_dataset_id)
    data.update(matches=[], matchedCount=0, unmatchedCount=0, skipped=True, mergedPreview=[])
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
