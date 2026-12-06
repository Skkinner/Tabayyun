"""Pydantic models for the Data Intelligence module (WBS 3.1.2 · Member 3).

Exact mirror of src/contracts/data.ts (Contracts v1, frozen Tue 1 Dec 13:00), camelCase on the wire.
The shared envelope (ApiSuccess, ApiError, DataOrigin, ErrorCode) and the CamelModel base come from
app.schemas.common (Member 1, shared release 0.1); this file only adds the data.ts types.
"""
from __future__ import annotations

from typing import Literal

from pydantic import Field

# Shared envelope and base model from Member 1 (Contracts v1, shared release 0.1).
from app.schemas.common import ApiError, ApiErrorBody, ApiSuccess, CamelModel, DataOrigin, ErrorCode  # noqa: F401

Model = CamelModel  # camelCase on the wire, unknown fields refused (extra="forbid")


FileKind = Literal["csv", "xlsx", "pdf"]
ColumnType = Literal["string", "number", "date", "hijri_date", "mixed_date", "category", "id"]
PiiKind = Literal["national_id", "phone", "name", "email"]


class SchemaColumn(Model):
    name: str
    type: ColumnType
    nullable: bool
    pii: PiiKind | None = None
    sample: list[str]


class DatasetSchema(Model):
    columns: list[SchemaColumn]


class Dataset(Model):
    id: str
    project_id: str
    name: str
    file_name: str
    kind: FileKind
    size_bytes: int
    row_count: int
    column_count: int
    schema_: DatasetSchema = Field(alias="schema")
    upload_status: Literal["queued", "uploading", "uploaded", "failed"]
    pii_status: Literal["not_checked", "none_found", "found", "masked"]
    ocr_status: Literal["not_required", "pending", "done", "failed"]
    origin: DataOrigin


QualityDimension = Literal["completeness", "validity", "consistency", "uniqueness", "timeliness"]
IssueType = Literal["mixed_calendar", "arabic_indic_digits", "region_name_variant", "arabic_normalization",
                    "aggregate_row", "missing_as_text", "hospital_name_variant", "pii", "duplicate", "type_mismatch"]


class DataQualityIssue(Model):
    id: str
    dataset_id: str
    column: str | None = None
    type: IssueType
    severity: Literal["low", "medium", "high", "critical"]
    dimension: QualityDimension
    affected_rows: int
    examples: list[str]
    recommended_fix: str
    origin: DataOrigin


class QualityReport(Model):
    dataset_id: str
    score: float
    dimension_scores: dict[QualityDimension, float]
    weights: dict[QualityDimension, float]
    rows: int
    columns: int
    missing_cells: int
    duplicate_rows: int
    invalid_values: int
    issues: list[DataQualityIssue]
    origin: DataOrigin


CleaningRule = Literal["convert_hijri", "normalize_digits", "map_region", "normalize_arabic", "drop_aggregate_row",
                       "text_to_null", "map_hospital", "mask_pii", "drop_duplicate"]


class CleaningOperation(Model):
    id: str
    issue_id: str
    title: str
    rule: CleaningRule
    kind: Literal["deterministic", "ambiguous"]
    affected_cells: int
    decision: Literal["pending", "approved", "rejected"]
    question: str | None = None
    code: str


class CellChange(Model):
    row: int
    column: str
    before: str
    after: str | None
    operation_id: str


class CleaningHistoryItem(Model):
    at: str
    operation_id: str
    decision: Literal["approved", "rejected", "undone"]


class CleaningResult(Model):
    dataset_id: str
    operations: list[CleaningOperation]
    changes: list[CellChange]
    quality_before: float
    quality_after: float
    script: str
    history: list[CleaningHistoryItem]
    origin: DataOrigin


class CleaningDecision(Model):
    operation_id: str
    decision: Literal["approved", "rejected", "pending"]   # "pending" = undo (module-internal input)


class DatasetMatch(Model):
    id: str
    left_value: str
    right_value: str | None = None
    right_key: str | None = None
    confidence: float
    method: Literal["exact", "code", "fuzzy"]
    status: Literal["auto", "needs_review", "accepted", "rejected", "unmatched"]


class JoinKey(Model):
    left: str
    right: str


class IntegrationResult(Model):
    left_dataset_id: str
    right_dataset_id: str
    join_keys: list[JoinKey]
    matches: list[DatasetMatch]
    matched_count: int
    unmatched_count: int
    skipped: bool
    merged_preview: list[dict[str, str | int | float | None]]
    origin: DataOrigin


class IntegrationRequest(Model):
    left_dataset_id: str
    right_dataset_id: str
    skip: bool = False
    # Column mapping (3.5.2), module extension, optional: the left column to match and the reference
    # column to show and join. Omitted → the suggested pair (hospital ↔ name_en for Demo A).
    left_column: str | None = None
    right_column: str | None = None
    # Way back from Skip (module extension): true matches again. Picking columns also resumes.
    resume: bool = False


class MatchDecision(Model):
    """Module-internal (not in data.ts): decision on a needs_review match."""
    match_id: str
    decision: Literal["accepted", "rejected"]


class IntegrationDecisions(Model):
    """Module-internal body of POST /projects/{id}/integration/decisions."""
    left_dataset_id: str
    right_dataset_id: str
    decisions: list[MatchDecision]


# ---- module-internal (not in data.ts) ----
from app.modules.data.rules.types import Change, Finding  # noqa: E402  rule Change record (row, column, before, after, rule_id)


class DataSummary(Model):
    """Returned by public.get_summary() for Discovery's report."""
    project_id: str
    quality_score: float | None
    rows: int
    issues: list[dict]
    operations_pending: int
    matched_count: int
    origin: DataOrigin


__all__ = [n for n in dir() if not n.startswith("_")] + ["Change", "Finding"]
