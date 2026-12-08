from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.modules.discovery.core_bridge import CamelModel

DataOrigin = Literal["simulated", "computed", "user", "ai"]
Locale = Literal["en", "ar"]
AiTask = Literal[
    "forecasting", "classification", "regression", "clustering", "rule_based", "automation", "unknown"
]
MessageRole = Literal["agent", "user"]
MessageKind = Literal["question", "answer", "clarification", "summary"]
ProblemStatus = Literal["draft", "approved", "needs_review"]
FieldName = Literal[
    "businessObjective",
    "decisionMaker",
    "decisionToImprove",
    "currentProcess",
    "constraints",
    "decisionFrequency",
    "successCriteria",
    "potentialAiTask",
    "targetVariable",
    "stakeholders",
    "painPoints",
    "businessImpact",
]
ModelName = Literal[
    "naive_seasonal",
    "rule_based",
    "linear_regression",
    "gradient_boosting",
    "xgboost",
    "autogluon",
    "lstm",
    "prophet",
]


class ProjectContext(CamelModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="ignore")

    id: str
    name: str = ""
    organization: str = ""
    industry: str = ""
    initial_problem: str = ""
    desired_outcome: str = ""
    notes: str | None = None
    demo: Literal["A", "C"] | None = None


class ProblemStatementFields(CamelModel):
    business_objective: str = ""
    decision_maker: str = ""
    decision_to_improve: str = ""
    current_process: str = ""
    constraints: list[str] = Field(default_factory=list)
    decision_frequency: str = ""
    success_criteria: list[str] = Field(default_factory=list)
    potential_ai_task: AiTask = "unknown"
    target_variable: str | None = None
    stakeholders: list[str] = Field(default_factory=list)
    pain_points: list[str] = Field(default_factory=list)
    business_impact: str = ""


class ProblemStatement(ProblemStatementFields):
    id: str
    project_id: str
    version: int = 1
    summary: str = ""
    assumptions: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    initial_recommendation: str = ""
    status: ProblemStatus = "draft"
    approved_at: str | None = None
    origin: DataOrigin = "simulated"


class ProblemPatch(CamelModel):
    version: int | None = None
    business_objective: str | None = None
    decision_maker: str | None = None
    decision_to_improve: str | None = None
    current_process: str | None = None
    constraints: list[str] | None = None
    decision_frequency: str | None = None
    success_criteria: list[str] | None = None
    potential_ai_task: AiTask | None = None
    target_variable: str | None = None
    stakeholders: list[str] | None = None
    pain_points: list[str] | None = None
    business_impact: str | None = None
    summary: str | None = None
    assumptions: list[str] | None = None
    missing_information: list[str] | None = None
    initial_recommendation: str | None = None


class ProblemVersion(CamelModel):
    version: int
    status: ProblemStatus
    approved_at: str | None = None
    updated_at: str
    origin: DataOrigin


class InterviewMessage(CamelModel):
    id: str
    project_id: str
    role: MessageRole
    kind: MessageKind
    text: str
    suggested_answers: list[str] | None = None
    fields_updated: list[FieldName] | None = None
    created_at: str
    origin: DataOrigin


class InterviewRequest(CamelModel):
    action: Literal["start", "answer", "finish"] = "answer"
    text: str = ""
    locale: Locale = "en"
    project: ProjectContext | None = None


class InterviewProgress(CamelModel):
    filled: int
    required: int
    missing: list[FieldName]
    user_turns: int
    max_turns: int


class InterviewTurnResult(CamelModel):
    reply: InterviewMessage
    problem: ProblemStatement
    user_message: InterviewMessage | None = None
    progress: InterviewProgress
    finished: bool


class InterviewState(CamelModel):
    messages: list[InterviewMessage]
    problem: ProblemStatement | None = None
    progress: InterviewProgress
    finished: bool


class ModelEvaluation(CamelModel):
    model: ModelName
    label: str
    metric: Literal["MAE", "MAPE", "F1"]
    value: float
    delta_vs_naive: float | None = None
    illustrative: bool


class FeasibilityCriterion(CamelModel):
    key: Literal[
        "data_available",
        "target_defined",
        "history_sufficient",
        "features_relevant",
        "business_fit",
        "rule_alternative",
    ]
    status: Literal["pass", "warn", "fail"]
    note: str


class FeasibilityResult(CamelModel):
    project_id: str
    decision: Literal["go", "no_go", "needs_more_data"]
    criteria: list[FeasibilityCriterion]
    suggested_task: AiTask
    recommended_baseline: str
    rule_alternative: str
    evaluations: list[ModelEvaluation]
    limitations: list[str]
    next_steps: list[str]
    origin: DataOrigin


class ReportSection(CamelModel):
    key: Literal[
        "executive_summary",
        "problem",
        "context",
        "quality",
        "cleaning",
        "integration",
        "feasibility",
        "evaluation",
        "risks",
        "next_steps",
        "evidence",
    ]
    title: str
    body: str
    evidence_refs: list[str]


SectionKey = Literal[
    "executive_summary",
    "problem",
    "context",
    "quality",
    "cleaning",
    "integration",
    "feasibility",
    "evaluation",
    "risks",
    "next_steps",
    "evidence",
]


class ReportDraftSection(CamelModel):
    key: SectionKey
    body: str = Field(description="Plain text. One fact per line; lines starting with '- ' are bullets.")
    evidence_refs: list[str] = Field(description="Ids from the evidence list that support this section.")


class ReportDraft(CamelModel):
    sections: list[ReportDraftSection]


class EvidenceItem(CamelModel):
    id: str
    kind: Literal[
        "problem", "data", "feasibility", "model", "quality", "cleaning", "integration", "governance"
    ]
    label: str
    value: str
    source: str


class GroundingResult(CamelModel):
    passed: bool
    numbers_checked: int
    grounded_count: int
    ungrounded: list[str]
    unknown_refs: list[str]
    sections_without_evidence: list[str]


class ReportEvidence(CamelModel):
    project_id: str
    locale: Locale
    items: list[EvidenceItem]
    grounding: GroundingResult


RubricKey = Literal[
    "need_discovery", "decision_clarity", "target_measurability", "fidelity", "efficiency", "language"
]


class ClientReply(CamelModel):
    reply: str


class RubricScore(CamelModel):
    dimension: RubricKey
    score: int = Field(ge=1, le=5)
    reason: str


class JudgeScore(CamelModel):
    scores: list[RubricScore]
    hidden_need_found: bool
    summary: str


class DiagnosticReport(CamelModel):
    id: str
    project_id: str
    locale: Locale
    status: Literal["draft", "approved"]
    generated_at: str
    approved_at: str | None = None
    origin: DataOrigin
    sections: list[ReportSection]


class ModuleSummary(CamelModel):
    module: Literal["discovery", "data", "wmw"]
    active: int
    pending_reviews: int
    last_activity_at: str | None = None


class FieldPatch(BaseModel):
    field: FieldName
    value: str
    quote: str


class InterviewTurn(BaseModel):
    reply: str
    kind: Literal["question", "clarification"]
    answer_was_vague: bool
    problem_patch: list[FieldPatch]
    missing: list[FieldName]
    suggested_answers: list[str]
    reply_language: Locale


class InterviewSummary(BaseModel):
    reply: str
    summary: str
    assumptions: list[str]
    initial_recommendation: str
    potential_ai_task: AiTask


CriterionStatus = Literal["pass", "warn", "fail"]


class FeasibilityJudgment(BaseModel):
    business_fit_status: CriterionStatus
    business_fit_note: str
    rule_alternative_status: CriterionStatus
    rule_alternative_note: str
    rule_alternative: str
    next_steps: list[str]
    limitations: list[str]
