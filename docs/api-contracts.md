# API contracts

| Owner | Branch | WBS | Status |
|---|---|---|---|
| Member 1 — Fahad | `feature/platform-foundation` | 1.1.3 | Skeleton documentation — implementation not started |

Version 1, frozen at 13:00 on Day 1 (Tue 1 Dec). `?` marks optional fields. The TS files in `apps/web/src/contracts/` are the spec; each owner writes the Pydantic model for their module on Day 1 plus a test that validates the shared JSON fixture on both sides. Field names are camelCase on the wire.

## TypeScript contracts (from the plan, with kickoff decisions Q01–Q03 applied on Tue 1 Dec)

```ts
// src/contracts/common.ts 
export type ID = string; export type ISODate = string; export type Locale = 'en' | 'ar' ;
export type Confidence = number; // 0..1 
export type DataOrigin = 'simulated' | 'computed' | 'user' | 'ai' ; // 'simulated' → Simulated badge, 'ai' → AI-generated badge ('ai' added at kickoff, Q01)
export type ErrorCode = 'VALIDATION' | 'UNSUPPORTED_FILE' | 'FILE_TOO_LARGE' | 'UPLOAD_FAILED' | 'NOT_FOUND' 
| 'INSUFFICIENT_DATA' | 'MISSING_TARGET' | 'SANDBOX_FAILED' | 'UNKNOWN' ;
export interface ApiSuccess<T> { ok: true ; data: T; origin: DataOrigin; requestId: string }
export interface ApiError { ok: false ; error: { code: ErrorCode; message: string; details?: Record<string, unknown> }; requestId: string }
export type ApiResponse<T> = ApiSuccess<T> | ApiError;
// src/contracts/project.ts 
export type ProjectStatus = 'draft' | 'interviewing' | 'problem_approved' | 'data_preparation' | 'feasibility' | 'reporting' | 'completed' | 'archived' ;
export type DiscoveryStage = 'interview' | 'problem' | 'data' | 'quality' | 'cleaning' | 'integration' | 'feasibility' | 'report' ;
export type StageState = 'not_started' | 'in_progress' | 'needs_review' | 'done' | 'skipped' ;
export interface Project {
id: ID; name: string; organization: string; industry: string;
initialProblem: string; desiredOutcome: string; notes?: string;
status: ProjectStatus; currentStage: DiscoveryStage; stages: Record<DiscoveryStage, StageState>;
createdAt: ISODate; updatedAt: ISODate; demo?: 'A' | 'C' ;
}
export type NewProjectInput = Pick<Project, 'name' | 'organization' | 'industry' | 'initialProblem' | 'desiredOutcome' | 'notes' >;
export interface ProjectRepository { // M2/M3 use an in-memory adapter until M1's store lands 
list(): Promise<Project[]>; get(id: ID): Promise<Project | undefined>;
create(input: NewProjectInput): Promise<Project>; update(id: ID, patch: Partial<Project>): Promise<Project>; archive(id: ID): Promise<void>; remove(id: ID): Promise<void>;
}
// src/contracts/discovery.ts 
export interface InterviewMessage {
id: ID; projectId: ID; role: 'agent' | 'user' ; kind: 'question' | 'answer' | 'clarification' | 'summary' ;
text: string; suggestedAnswers?: string[]; fieldsUpdated?: (keyof ProblemStatementFields)[]; createdAt: ISODate; origin: DataOrigin;
}
export type AiTask = 'forecasting' | 'classification' | 'regression' | 'clustering' | 'rule_based' | 'automation' | 'unknown' ;
export interface ProblemStatementFields {
businessObjective: string; decisionMaker: string; decisionToImprove: string; currentProcess: string;
constraints: string[]; decisionFrequency: string; successCriteria: string[]; potentialAiTask: AiTask;
targetVariable?: string; stakeholders: string[]; painPoints: string[]; businessImpact: string;
}
export interface ProblemStatement extends ProblemStatementFields {
id: ID; projectId: ID; version: number; summary: string; assumptions: string[]; missingInformation: string[];
initialRecommendation: string; status: 'draft' | 'approved' | 'needs_review' ; approvedAt?: ISODate; origin: DataOrigin;
}
// src/contracts/data.ts 
export type FileKind = 'csv' | 'xlsx' | 'pdf' ;
export type ColumnType = 'string' | 'number' | 'date' | 'hijri_date' | 'mixed_date' | 'category' | 'id' ;
export interface DatasetSchema { columns: { name: string; type: ColumnType; nullable: boolean; pii?: 'national_id' | 'phone' | 'name' | 'email' ; sample: string[] }[] }
export interface Dataset {
id: ID; projectId: ID; name: string; fileName: string; kind: FileKind; sizeBytes: number; rowCount: number; columnCount: number;
schema: DatasetSchema; uploadStatus: 'queued' | 'uploading' | 'uploaded' | 'failed' ;
piiStatus: 'not_checked' | 'none_found' | 'found' | 'masked' ; ocrStatus: 'not_required' | 'pending' | 'done' | 'failed' ; origin: DataOrigin;
}
export type QualityDimension = 'completeness' | 'validity' | 'consistency' | 'uniqueness' | 'timeliness' ;
export type IssueType = 'mixed_calendar' | 'arabic_indic_digits' | 'region_name_variant' | 'arabic_normalization' | 'aggregate_row' 
| 'missing_as_text' | 'hospital_name_variant' | 'pii' | 'duplicate' | 'type_mismatch' ;
export interface DataQualityIssue {
id: ID; datasetId: ID; column?: string; type: IssueType; severity: 'low' | 'medium' | 'high' | 'critical' ;
dimension: QualityDimension; affectedRows: number; examples: string[]; recommendedFix: string; origin: DataOrigin;
}
export interface QualityReport {
datasetId: ID; score: number; dimensionScores: Record<QualityDimension, number>; weights: Record<QualityDimension, number>;
rows: number; columns: number; missingCells: number; duplicateRows: number; invalidValues: number; issues: DataQualityIssue[]; origin: DataOrigin;
}
export interface CleaningOperation {
id: ID; issueId: ID; title: string; rule: 'convert_hijri' | 'normalize_digits' | 'map_region' | 'normalize_arabic' | 'drop_aggregate_row' 
| 'text_to_null' | 'map_hospital' | 'mask_pii' | 'drop_duplicate' ;
kind: 'deterministic' | 'ambiguous' ; affectedCells: number; decision: 'pending' | 'approved' | 'rejected' ; question?: string; code: string;
}
export interface CellChange { row: number; column: string; before: string; after: string | null ; operationId: ID }
export interface CleaningResult {
datasetId: ID; operations: CleaningOperation[]; changes: CellChange[]; qualityBefore: number; qualityAfter: number;
script: string; history: { at: ISODate; operationId: ID; decision: 'approved' | 'rejected' | 'undone' }[]; origin: DataOrigin;
}
export interface DatasetMatch {
id: ID; leftValue: string; rightValue?: string; rightKey?: string; confidence: Confidence;
method: 'exact' | 'code' | 'fuzzy' ; status: 'auto' | 'needs_review' | 'accepted' | 'rejected' | 'unmatched' ;
}
export interface IntegrationResult {
leftDatasetId: ID; rightDatasetId: ID; joinKeys: { left: string; right: string }[]; matches: DatasetMatch[];
matchedCount: number; unmatchedCount: number; skipped: boolean; mergedPreview: Record<string, string | number | null >[]; origin: DataOrigin;
}
// src/contracts/feasibility.ts 
export interface ModelEvaluation {
model: 'naive_seasonal' | 'rule_based' | 'linear_regression' | 'gradient_boosting' | 'xgboost' | 'autogluon' | 'lstm' | 'prophet' ; /* extra models: Q02 */ label: string;
metric: 'MAE' | 'MAPE' | 'F1' ; value: number; deltaVsNaive?: number; illustrative: boolean ; /* Q02: false for measured results */
}
export interface FeasibilityResult {
projectId: ID; decision: 'go' | 'no_go' | 'needs_more_data' ;
criteria: { key: 'data_available' | 'target_defined' | 'history_sufficient' | 'features_relevant' | 'business_fit' | 'rule_alternative' ;
status: 'pass' | 'warn' | 'fail' ; note: string }[];
suggestedTask: AiTask; recommendedBaseline: string; ruleAlternative: string; evaluations: ModelEvaluation[];
limitations: string[]; nextSteps: string[]; origin: DataOrigin;
}
export interface DiagnosticReport {
id: ID; projectId: ID; locale: Locale; status: 'draft' | 'approved' ; generatedAt: ISODate; approvedAt?: ISODate; origin: DataOrigin;
sections: { key: 'executive_summary' | 'problem' | 'context' | 'quality' | 'cleaning' | 'integration' | 'feasibility' 
| 'evaluation' | 'risks' | 'next_steps' | 'evidence' ; title: string; body: string; evidenceRefs: string[] }[];
}
// src/contracts/watch-me-work.ts 
export type InputMode = 'text' | 'screenshots' | 'video' ;
export interface Screenshot { id: ID; fileName: string; mimeType: 'image/png' | 'image/jpeg' | 'image/webp' ; sizeBytes: number;
order: number; objectUrl?: string; description?: string; annotations?: { x: number; y: number; w: number; h: number; note: string }[] }
export interface WorkflowInput { // any non-empty combination of modes is valid 
workflowId: ID; modes: InputMode[]; privacyAcknowledged: boolean;
text?: { description: string; tools: string[]; inputs?: string; expectedOutput?: string };
screenshots?: Screenshot[]; overallDescription?: string;
video?: { fileName: string; mimeType: 'video/mp4' | 'video/webm' ; sizeBytes: number; durationSec: number; objectUrl?: string };
supportingFiles?: { name: string; sizeBytes: number; kind: string }[];
frequencyPerDay?: number; manualSecondsPerRun?: number;
}
export interface WorkflowEvidence { source: InputMode; ref: string; startSec?: number; endSec?: number; excerpt?: string } // ref = text span id | screenshot id | "t=00:13" 
export interface WorkflowStep {
id: ID; order: number; description: string; application: string; input?: string; output?: string;
evidence: WorkflowEvidence[]; confidence: Confidence; certainty: 'observed' | 'inferred' | 'user_confirmed' ;
repeated: boolean; repetitionGroup?: string; estimatedSeconds?: number; editedByUser?: boolean;
}
export interface Workflow {
id: ID; name: string; category: 'data_entry' | 'reporting' | 'consolidation' | 'form_filling' | 'file_management' | 'other' ;
applications: string[]; frequency: { perDay: number; workingDaysPerWeek: number }; steps: WorkflowStep[];
status: 'draft' | 'input_ready' | 'analyzing' | 'analyzed' | 'needs_info' | 'automation_proposed' | 'testing' | 'approved' | 'not_feasible' | 'rejected' ;
createdAt: ISODate; updatedAt: ISODate; demo?: 'B' ;
}
export interface AutomationOpportunity {
id: ID; workflowId: ID; title: string; stepIds: ID[]; feasibility: 'high' | 'medium' | 'low' | 'not_feasible' ;
secondsPerTransaction: number; transactionsPerDay: number; workingDaysPerWeek: number; reductionPct: number;
weeklyManualHours: number; weeklySavingsHours: number; technology: string[]; requiredInputs: string[]; expectedOutputs: string[];
risks: string[]; isEstimate: true ;
}
export interface AutomationScript { id: ID; opportunityId: ID; language: 'python' ; code: string; libraries: string[]; entryPoint: string; inputs: string[]; outputs: string[]; version: number }
export interface AutomationTestResult {
id: ID; scriptId: ID; status: 'queued' | 'running' | 'passed' | 'failed' ; simulated: boolean ; /* Q03: false for real sandbox runs */
logs: { at: ISODate; level: 'info' | 'warn' | 'error' ; message: string }[]; error?: string;
manualDurationSec: number; automatedDurationSec: number; rowsCompared: number; mismatches: number;
}
// src/contracts/agents.ts 
export type AgentName = 'discovery' | 'profiling' | 'cleaning' | 'matching' | 'feasibility' | 'reporting' | 'workflow_analysis' | 'automation' ;
export interface AgentEvent {
id: ID; agent: AgentName; scope: { projectId?: ID; workflowId?: ID }; action: string;
status: 'queued' | 'running' | 'succeeded' | 'warning' | 'failed' | 'awaiting_approval' ;
progress?: number; artifact?: { label: string; href: string }; message?: string; approvalRequestId?: ID; at: ISODate; simulated: boolean;
}
export interface HumanApprovalRequest {
id: ID; agent: AgentName; scope: { projectId?: ID; workflowId?: ID }; title: string; question: string;
options: { value: string; label: string }[]; status: 'pending' | 'approved' | 'rejected' | 'answered' ; answer?: string; decidedAt?: ISODate;
}
export interface ModuleSummary { module: 'discovery' | 'data' | 'wmw' ; active: number; pendingReviews: number; lastActivityAt?: ISODate } // read by the dashboard 
// src/lib/agent-events.ts (M1, stub on Day 1): export function emitAgentEvent(e: Omit<AgentEvent,'id'|'at'>): void
```

## Pydantic mirror (backend)

```python
# apps/api/app/schemas/common.py (M1) — module models follow the same pattern in modules/<m>/schemas.py 
from pydantic import BaseModel
from typing import Generic, Literal, TypeVar
T = TypeVar( "T" )
DataOrigin = Literal[ "simulated" , "computed" , "user" , "ai" ] # "ai" = produced by Claude in live mode 
class ApiSuccess(BaseModel, Generic[T]): ok: Literal[ True ] = True ; data: T; origin: DataOrigin; requestId: str
class ApiErrorBody(BaseModel): code: str; message: str; details: dict | None = None 
class ApiError(BaseModel): ok: Literal[ False ] = False ; error: ApiErrorBody; requestId: str
# Field names stay camelCase on the wire (model_config alias_generator) so TS and Python match 1:1.
```

## Envelopes

```json
{ "ok": true, "origin": "ai", "requestId": "req_8f2c", "data": { "decision": "go", "recommendedBaseline": "Gradient boosting on 5 Hajj seasons" } }
{ "ok": false, "requestId": "req_91aa", "error": { "code": "UNSUPPORTED_FILE", "message": "visits.numbers is not CSV, XLSX or PDF" } }
```

## Endpoints

| Method | Endpoint | Returns | Owner |
|---|---|---|---|
| GET / POST | `/api/projects` | Project[] / Project | M1 |
| PATCH / DELETE | `/api/projects/{id}` | Project | M1 |
| POST | `/api/files (multipart)` | file id + metadata | M1 |
| GET (SSE) | `/api/events/stream?projectId=\|workflowId=` | stream of AgentEvent | M1 |
| GET / POST | `/api/approvals · /api/approvals/{id}/decide` | HumanApprovalRequest | M1 |
| POST | `/api/projects/{id}/interview/messages` | { reply: InterviewMessage; problem: ProblemStatement } | M2 |
| GET / PUT / POST | `/api/projects/{id}/problem · /problem/approve` | ProblemStatement | M2 |
| GET | `/api/projects/{id}/feasibility` | FeasibilityResult (measured ModelEvaluation[]) | M2 |
| POST / GET | `/api/projects/{id}/report?locale=ar\|en` | DiagnosticReport | M2 |
| POST | `/api/projects/{id}/datasets` | Dataset | M3 |
| GET | `/api/datasets/{id}/quality` | QualityReport | M3 |
| GET / POST | `/api/datasets/{id}/cleaning · /cleaning/decisions · /cleaning/export` | CleaningResult · CSV | M3 |
| POST | `/api/projects/{id}/integration` | IntegrationResult | M3 |
| GET | `/api/bench/results` | benchmark JSON | M3 |
| GET / POST | `/api/workflows · /api/workflows/{id}/inputs` | Workflow · WorkflowInput | M4 |
| POST | `/api/workflows/{id}/analyze` | Workflow (steps) or INSUFFICIENT_DATA | M4 |
| GET | `/api/workflows/{id}/opportunities` | AutomationOpportunity[] | M4 |
| POST | `/api/workflows/{id}/script · /api/scripts/{id}/test` | AutomationScript · AutomationTestResult | M4 |
| GET | `/api/<module>/summary` | ModuleSummary (read by dashboard) | M2, M3, M4 |

Module summary endpoints are named in section 16 as `GET /api/<module>/summary`; the exact module path segment (discovery, data, wmw) is to be confirmed by M1.

## Change process

1. Propose an **additive** change (new optional field or enum value) in a PR labelled `contracts`.
2. Update both the TS file and the Pydantic model(s) plus shared fixtures.
3. Affected owners approve; M1 merges and announces in the next shared release.
4. Known pending items: see [open-questions.md](open-questions.md).

