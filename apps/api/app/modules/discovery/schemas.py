from typing import Literal, Optional

from pydantic import BaseModel, Field

from app.modules.discovery.core_bridge import CamelModel

DataOrigin = Literal["simulated", "computed", "user", "ai"]
Locale = Literal["en", "ar"]
AiTask = Literal["forecasting", "classification", "regression", "clustering", "rule_based", "automation", "unknown"]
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
    id: str
    name: str = ""
    organization: str = ""
    industry: str = ""
    initial_problem: str = ""
    desired_outcome: str = ""
    notes: Optional[str] = None
    demo: Optional[Literal["A", "C"]] = None


class ProblemStatementFields(CamelModel):
    business_objective: str = ""
    decision_maker: str = ""
    decision_to_improve: str = ""
    current_process: str = ""
    constraints: list[str] = Field(default_factory=list)
    decision_frequency: str = ""
    success_criteria: list[str] = Field(default_factory=list)
    potential_ai_task: AiTask = "unknown"
    target_variable: Optional[str] = None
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
    approved_at: Optional[str] = None
    origin: DataOrigin = "simulated"


class ProblemPatch(CamelModel):
    version: Optional[int] = None
    business_objective: Optional[str] = None
    decision_maker: Optional[str] = None
    decision_to_improve: Optional[str] = None
    current_process: Optional[str] = None
    constraints: Optional[list[str]] = None
    decision_frequency: Optional[str] = None
    success_criteria: Optional[list[str]] = None
    potential_ai_task: Optional[AiTask] = None
    target_variable: Optional[str] = None
    stakeholders: Optional[list[str]] = None
    pain_points: Optional[list[str]] = None
    business_impact: Optional[str] = None
    summary: Optional[str] = None
    assumptions: Optional[list[str]] = None
    missing_information: Optional[list[str]] = None
    initial_recommendation: Optional[str] = None


class ProblemVersion(CamelModel):
    version: int
    status: ProblemStatus
    approved_at: Optional[str] = None
    updated_at: str
    origin: DataOrigin


class InterviewMessage(CamelModel):
    id: str
    project_id: str
    role: MessageRole
    kind: MessageKind
    text: str
    suggested_answers: Optional[list[str]] = None
    fields_updated: Optional[list[FieldName]] = None
    created_at: str
    origin: DataOrigin


class InterviewRequest(CamelModel):
    action: Literal["start", "answer", "finish"] = "answer"
    text: str = ""
    locale: Locale = "en"
    project: Optional[ProjectContext] = None


class InterviewProgress(CamelModel):
    filled: int
    required: int
    missing: list[FieldName]
    user_turns: int
    max_turns: int


class InterviewTurnResult(CamelModel):
    reply: InterviewMessage
    problem: ProblemStatement
    user_message: Optional[InterviewMessage] = None
    progress: InterviewProgress
    finished: bool


class InterviewState(CamelModel):
    messages: list[InterviewMessage]
    problem: Optional[ProblemStatement] = None
    progress: InterviewProgress
    finished: bool


class ModelEvaluation(CamelModel):
    model: ModelName
    label: str
    metric: Literal["MAE", "MAPE", "F1"]
    value: float
    delta_vs_naive: Optional[float] = None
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


class DiagnosticReport(CamelModel):
    id: str
    project_id: str
    locale: Locale
    status: Literal["draft", "approved"]
    generated_at: str
    approved_at: Optional[str] = None
    origin: DataOrigin
    sections: list[ReportSection]


class ModuleSummary(CamelModel):
    module: Literal["discovery", "data", "wmw"]
    active: int
    pending_reviews: int
    last_activity_at: Optional[str] = None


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
