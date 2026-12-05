// App routes shared by layout, shared components and features (lib may not import a feature).
// features/platform/navigation.ts re-exports these for pages.

import type { AgentEvent, HumanApprovalRequest } from "@/contracts/agents";
import type { DiscoveryStage } from "@/contracts/project";

/** Route of one project stage: /projects/[id]/<stage>. */
export function stageRoute(projectId: string, stage: DiscoveryStage): string {
  return `/projects/${encodeURIComponent(projectId)}/${stage}`;
}

/** The stage page that owns an approval raised by each project agent. */
const projectApprovalStage: Partial<Record<HumanApprovalRequest["agent"], DiscoveryStage>> = {
  discovery: "problem",
  profiling: "quality",
  cleaning: "cleaning",
  matching: "integration",
  feasibility: "feasibility",
  reporting: "report",
};

/**
 * The page that owns an approval (problem, cleaning, integration, report, WMW analysis or lab).
 * Works for a HumanApprovalRequest and for the awaiting_approval AgentEvent that announced it.
 */
export function approvalRoute(request: Pick<HumanApprovalRequest | AgentEvent, "agent" | "scope">): string {
  const { projectId, workflowId } = request.scope ?? {};
  if (workflowId) {
    const page = request.agent === "automation" ? "test" : "analysis";
    return `/automations/${encodeURIComponent(workflowId)}/${page}`;
  }
  if (projectId) return stageRoute(projectId, projectApprovalStage[request.agent] ?? "problem");
  return "/dashboard";
}

export interface ActivityScope {
  projectId?: string;
  workflowId?: string;
}

/** Scope of the agent drawer from the URL: a project, a workflow, or everything. */
export function activityScopeFromPath(pathname: string | null | undefined): ActivityScope {
  const [, section, id] = (pathname ?? "").split("/");
  if (!id || id === "new") return {};
  if (section === "projects") return { projectId: decodeURIComponent(id) };
  if (section === "automations") return { workflowId: decodeURIComponent(id) };
  return {};
}
