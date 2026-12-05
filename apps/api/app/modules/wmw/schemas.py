"""Watch Me Work Pydantic models (WBS 4.1.2).

Owner: Member 4 (feature/watch-me-work).

Exact mirror of contracts/watch-me-work.ts (section 16 of the plan) with camelCase on the
wire. Applied decisions from docs/open-questions.md:
  * Q01 — DataOrigin includes "ai" for live LLM output.
  * Q03 — AutomationTestResult.simulated is a boolean (real Docker run in live mode).

Python code uses snake_case attributes; JSON uses camelCase (``model_dump(by_alias=True)``).
Internal agent I/O models (vision per image, text analysis, analysis result) are at the end.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

# Swap for app.schemas.common.CamelModel once M1 ships shared release 0.1.


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")

    def dump(self) -> dict:
        return self.model_dump(by_alias=True, exclude_none=True, mode="json")


ID = str
ISODate = str
Confidence = float
DataOrigin = Literal["simulated", "computed", "user", "ai"]

InputMode = Literal["text", "screenshots", "video"]
ImageMime = Literal["image/png", "image/jpeg", "image/webp"]
VideoMime = Literal["video/mp4", "video/webm"]
Certainty = Literal["observed", "inferred", "user_confirmed"]
WorkflowCategory = Literal[
    "data_entry", "reporting", "consolidation", "form_filling", "file_management", "other"
]
WorkflowStatus = Literal[
    "draft",
    "input_ready",
    "analyzing",
    "analyzed",
    "needs_info",
    "automation_proposed",
    "testing",
    "approved",
    "not_feasible",
    "rejected",
]
Feasibility = Literal["high", "medium", "low", "not_feasible"]


# ---------------------------------------------------------------- contract mirror


MAX_ANNOTATIONS = 10


class Annotation(CamelModel):
    """A box the user drew on a screenshot (WBS 4.8.1): fractions of the image (0–1), so it
    does not depend on the display size; the note is a hint for the vision prompt."""

    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    w: float = Field(gt=0, le=1)
    h: float = Field(gt=0, le=1)
    note: str = Field(min_length=1, max_length=300)


class Screenshot(CamelModel):
    id: ID
    file_name: str
    mime_type: ImageMime
    size_bytes: int = Field(ge=0)
    order: int = Field(ge=0)
    object_url: str | None = None
    description: str | None = None
    annotations: list[Annotation] | None = Field(default=None, max_length=MAX_ANNOTATIONS)


class TextInput(CamelModel):
    description: str
    tools: list[str] = Field(default_factory=list)
    inputs: str | None = None
    expected_output: str | None = None


class VideoInput(CamelModel):
    file_name: str
    mime_type: VideoMime
    size_bytes: int = Field(ge=0)
    duration_sec: float = Field(ge=0)
    object_url: str | None = None


class SupportingFile(CamelModel):
    name: str
    size_bytes: int = Field(ge=0)
    kind: str


class WorkflowInput(CamelModel):
    workflow_id: ID
    modes: list[InputMode]
    privacy_acknowledged: bool
    text: TextInput | None = None
    screenshots: list[Screenshot] | None = None
    overall_description: str | None = None
    video: VideoInput | None = None
    supporting_files: list[SupportingFile] | None = None
    frequency_per_day: float | None = None
    manual_seconds_per_run: float | None = None


class WorkflowEvidence(CamelModel):
    source: InputMode
    ref: str  # text span id | screenshot id | "t=00:13"
    start_sec: float | None = None
    end_sec: float | None = None
    excerpt: str | None = None


class WorkflowStep(CamelModel):
    id: ID
    order: int
    description: str
    application: str
    input: str | None = None
    output: str | None = None
    evidence: list[WorkflowEvidence]
    confidence: Confidence = Field(ge=0, le=1)
    certainty: Certainty
    repeated: bool = False
    repetition_group: str | None = None
    estimated_seconds: float | None = None
    edited_by_user: bool | None = None


class Frequency(CamelModel):
    per_day: float = Field(ge=0)
    working_days_per_week: float = Field(ge=0, le=7)


class Workflow(CamelModel):
    id: ID
    name: str
    category: WorkflowCategory
    applications: list[str]
    frequency: Frequency
    steps: list[WorkflowStep]
    status: WorkflowStatus
    created_at: ISODate
    updated_at: ISODate
    demo: Literal["B"] | None = None


class AutomationOpportunity(CamelModel):
    id: ID
    workflow_id: ID
    title: str
    step_ids: list[ID]
    feasibility: Feasibility
    seconds_per_transaction: float
    transactions_per_day: float
    working_days_per_week: float
    reduction_pct: float
    weekly_manual_hours: float
    weekly_savings_hours: float
    technology: list[str]
    required_inputs: list[str]
    expected_outputs: list[str]
    risks: list[str]
    is_estimate: Literal[True] = True


class AutomationScript(CamelModel):
    id: ID
    opportunity_id: ID
    language: Literal["python"] = "python"
    code: str
    libraries: list[str]
    entry_point: str
    inputs: list[str]
    outputs: list[str]
    version: int = Field(ge=1)


class LogLine(CamelModel):
    at: ISODate
    level: Literal["info", "warn", "error"]
    message: str


class AutomationTestResult(CamelModel):
    id: ID
    script_id: ID
    status: Literal["queued", "running", "passed", "failed"]
    simulated: bool
    logs: list[LogLine]
    error: str | None = None
    manual_duration_sec: float
    automated_duration_sec: float
    rows_compared: int
    mismatches: int


class ModuleSummary(CamelModel):
    module: Literal["discovery", "data", "wmw"]
    active: int
    pending_reviews: int
    last_activity_at: ISODate | None = None


# ---------------------------------------------------------------- request bodies


class NewWorkflowInput(CamelModel):
    name: str = Field(min_length=3, max_length=120)
    category: WorkflowCategory
    applications: list[str] = Field(default_factory=list, max_length=12)
    frequency: Frequency
    expected_outcome: str | None = Field(default=None, max_length=500)


class WorkflowPatch(CamelModel):
    name: str | None = Field(default=None, min_length=3, max_length=120)
    category: WorkflowCategory | None = None
    applications: list[str] | None = None
    frequency: Frequency | None = None
    steps: list[WorkflowStep] | None = None
    status: WorkflowStatus | None = None


# ---------------------------------------------------------------- agent I/O (internal)


class DraftStep(CamelModel):
    """One step as the model proposes it, before ids/order are assigned."""

    description: str
    application: str
    input: str | None = None
    output: str | None = None
    certainty: Literal["observed", "inferred"]
    confidence: Confidence = Field(ge=0, le=1)
    evidence: list[WorkflowEvidence]
    estimated_seconds: float | None = None


class TextAnalysis(CamelModel):
    """Structured output of prompt wmw/analysis.v1."""

    steps: list[DraftStep]
    clarification_questions: list[str] = Field(default_factory=list)
    insufficient: bool = False


class DetectedElement(CamelModel):
    kind: Literal["button", "field", "icon", "text", "menu", "tab", "other"]
    label: str
    box: list[float] | None = None  # x, y, w, h in pixels


class VisionAnalysis(CamelModel):
    """Structured output of prompt wmw/vision.v1 for one screenshot or keyframe."""

    ref: str
    application: str
    visible_elements: list[DetectedElement] = Field(default_factory=list)
    likely_action: str
    confidence: Confidence = Field(ge=0, le=1)


class InputConflictModel(CamelModel):
    field: str
    text_value: float
    observed_value: float
    message: str


class RepetitionSummary(CamelModel):
    id: str
    loop_length: int
    repeat_count: int
    step_ids: list[ID]
    seconds_per_repetition: float | None = None


class AnalysisResult(CamelModel):
    """What POST /workflows/{id}/analyze returns inside the envelope."""

    workflow_id: ID
    combination: Literal["C1", "C2", "C3", "C4", "C5", "C6", "C7"]
    status: Literal["analyzed", "needs_info"]
    steps: list[WorkflowStep]
    clarification_questions: list[str] = Field(default_factory=list)
    conflicts: list[InputConflictModel] = Field(default_factory=list)
    repetitions: list[RepetitionSummary] = Field(default_factory=list)
    prompt_version: str
    origin: DataOrigin
