import type { ProjectStatus } from "@/contracts/project";
import type { StatusVariant } from "@/components/shared/StatusBadge";

/** Badge colour per project status (the text always says the status too). */
export const projectStatusVariant: Record<ProjectStatus, StatusVariant> = {
  draft: "neutral",
  interviewing: "info",
  problem_approved: "info",
  data_preparation: "info",
  feasibility: "info",
  reporting: "warning",
  completed: "success",
  archived: "neutral",
};

