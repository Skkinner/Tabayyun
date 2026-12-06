/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/index.ts
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: Public frontend API of the platform feature. Pages and other features import ONLY from
 *   this file (section 25: module public APIs are read-only imports for others).
 *
 * Responsibilities:
 *   - Re-export page-level components and hooks used by app routes.
 *   - Export navigation helpers used across the app.
 *
 * Implementation Steps:
 *   1. Add explicit named re-exports (no export *).
 *   2. Do not export internal helpers.
 *   3. Freeze the surface at the P0 freeze.
 *
 * Required Technologies:
 *   - TypeScript
 *
 * Expected Interfaces:
 *   - Named re-exports only.
 *
 * Dependencies:
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Circular imports between features are forbidden.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

// Dashboard (P02)
export { DashboardMetrics, type MetricValue } from "./components/dashboard/DashboardMetrics";
export { PendingReviews } from "./components/dashboard/PendingReviews";
export { ProjectList } from "./components/dashboard/ProjectList";
export { RecentActivity } from "./components/dashboard/RecentActivity";
export { WorkflowsTile } from "./components/dashboard/WorkflowsTile";

// Landing (P01)
export { Explanation } from "./components/landing/Explanation";
export { FeatureBlocks } from "./components/landing/FeatureBlocks";
export { Footer } from "./components/landing/Footer";
export { Hero } from "./components/landing/Hero";
export { HowItWorks, howItWorksSteps } from "./components/landing/HowItWorks";
export { LandingCta } from "./components/landing/LandingCta";
export { Navbar } from "./components/landing/Navbar";
export { ProductPreview, previewTabs, type PreviewScreenshot, type PreviewTab } from "./components/landing/ProductPreview";
export { SaudiDataSection, saudiRules } from "./components/landing/SaudiDataSection";
export { landingSectionIds } from "./components/landing/sections";

// Projects (P03)
export { ProjectCard } from "./components/projects/ProjectCard";
export { ProjectsTable } from "./components/projects/ProjectsTable";
export {
  ProjectsToolbar,
  type ProjectFilters,
  type ProjectsView,
  defaultProjectFilters,
  filterProjects,
  hasActiveFilters,
} from "./components/projects/ProjectsToolbar";
export { RowActions, type ProjectActionHandlers, type ProjectActionKind } from "./components/projects/RowActions";

// Hooks
export { useModuleSummaries } from "./hooks/useModuleSummaries";
export { usePendingApprovals } from "./hooks/usePendingApprovals";
export { useProjects } from "./hooks/useProjects";
export { useRecentActivity } from "./hooks/useRecentActivity";

// Navigation
export { approvalRoute, continueRoute, isActiveProject, stageProgress, stageRoute } from "./navigation";

// Settings (PS)
export { LanguageSelect } from "./components/settings/LanguageSelect";
export { ResetLocalData, resetLocalData } from "./components/settings/ResetLocalData";
export { ThemeSelect } from "./components/settings/ThemeSelect";
export { usePreferencesStore } from "./store/preferences.store";
