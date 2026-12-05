// Contracts v1 parity (WBS 1.1.3): the shared JSON fixture must type-check against the TS contracts
// here, and validate against the Pydantic mirror in apps/api/tests/core/test_contracts_fixtures.py.
import { describe, expect, it } from "vitest";
import type {
  AgentEvent,
  ApiError,
  ApiResponse,
  ApiSuccess,
  DataOrigin,
  HumanApprovalRequest,
  ModuleSummary,
  Project,
} from "@/contracts";
import fixture from "../fixtures/contracts-v1.json";

// Typed copies: if a contract changes shape, tsc fails here; if the JSON drifts, toEqual fails.
const projectSuccess: ApiSuccess<Project> = {
  ok: true,
  origin: "user",
  requestId: "req_8f2c",
  data: {
    id: "prj_001",
    name: "Hajj season ER demand",
    organization: "Makkah Health Cluster",
    industry: "Healthcare",
    initialProblem: "Emergency rooms are overcrowded during Hajj.",
    desiredOutcome: "Forecast daily ER visits per hospital two weeks ahead.",
    notes: "Demo A",
    status: "interviewing",
    currentStage: "interview",
    stages: {
      interview: "in_progress",
      problem: "not_started",
      data: "not_started",
      quality: "not_started",
      cleaning: "not_started",
      integration: "skipped",
      feasibility: "not_started",
      report: "not_started",
    },
    createdAt: "2026-12-01T09:00:00Z",
    updatedAt: "2026-12-01T09:30:00Z",
    demo: "A",
  },
};

const error: ApiError = {
  ok: false,
  requestId: "req_91aa",
  error: { code: "UNSUPPORTED_FILE", message: "visits.numbers is not CSV, XLSX or PDF", details: { fileName: "visits.numbers" } },
};

const agentEvent: AgentEvent = {
  id: "evt_001",
  agent: "cleaning",
  scope: { projectId: "prj_001" },
  action: "Convert Hijri dates",
  status: "awaiting_approval",
  progress: 0.6,
  artifact: { label: "Cleaning plan", href: "/projects/prj_001/cleaning" },
  message: "12 ambiguous dates need a decision",
  approvalRequestId: "apr_001",
  at: "2026-12-01T10:05:00Z",
  simulated: true,
};

const approvalRequest: HumanApprovalRequest = {
  id: "apr_001",
  agent: "cleaning",
  scope: { projectId: "prj_001" },
  title: "Ambiguous dates",
  question: "Treat 1445-12-10 as Hijri?",
  options: [
    { value: "hijri", label: "Hijri" },
    { value: "gregorian", label: "Gregorian" },
  ],
  status: "pending",
};

const allOrigins: DataOrigin[] = ["simulated", "computed", "user", "ai"];

describe("Contracts v1 shared fixture", () => {
  it("matches the typed Project envelope", () => {
    expect(fixture.projectSuccess).toEqual(projectSuccess);
  });

  it("matches the typed error envelope", () => {
    expect(fixture.error).toEqual(error);
  });

  it("matches the typed AgentEvent and HumanApprovalRequest", () => {
    expect(fixture.agentEvent).toEqual(agentEvent);
    expect(fixture.approvalRequest).toEqual(approvalRequest);
  });

  it("covers every DataOrigin value", () => {
    const origins = (fixture.originsSuccess as ApiSuccess<ModuleSummary>[]).map((r) => r.origin);
    expect([...origins].sort()).toEqual([...allOrigins].sort());
  });

  it("narrows ApiResponse on ok", () => {
    const responses: ApiResponse<Project>[] = [projectSuccess, error];
    const names = responses.map((r) => (r.ok ? r.data.name : r.error.code));
    expect(names).toEqual(["Hajj season ER demand", "UNSUPPORTED_FILE"]);
  });
});
