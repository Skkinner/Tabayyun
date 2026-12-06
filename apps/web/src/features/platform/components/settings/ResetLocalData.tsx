/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/settings/ResetLocalData.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.6 Settings page (P0, 0.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.6 (Sat 5 Dec)
 *
 * Purpose: ResetLocalData — Reset local preferences / demo data with ConfirmDialog. Used on
 *   /settings (Settings).
 *
 * Responsibilities:
 *   - Reset local preferences / demo data with ConfirmDialog.
 *   - Page context (PS): Language, theme and local data controls.
 *
 * Implementation Steps:
 *   1. Define ResetLocalDataProps using types from contracts/project.ts, contracts/agents.ts; do
 *      not redefine contract types locally.
 *   2. Render: Reset local preferences / demo data with ConfirmDialog.
 *   3. Compose shared components from src/components (Button, DataTable, StatusBadge, AiBadge,
 *      EmptyState, ErrorState, Skeleton) instead of re-creating them.
 *   4. Read all strings from the "platform" next-intl namespace (features/platform/messages).
 *   5. Use logical CSS and tokens only; verify RTL, dark mode and 375 px width.
 *   6. Emit user actions through callbacks to the page/hook — no direct fetch calls inside the
 *      component.
 *   7. Add a component test in features/platform/tests.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *
 * Expected Interfaces:
 *   - export function ResetLocalData(props: ResetLocalDataProps)
 *
 * Dependencies:
 *   - [WBS 1.3.6 depends on] 1.3.2
 *   - features/platform/hooks and services
 *   - src/components/shared (M1)
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Empty data → EmptyState; loading → Skeleton; error → ErrorState with retry.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.6] Preferences persist.
 *   - [Page spec PS] Persisted; reset confirms.
 *
 * Testing Instructions:
 *   - [WBS 1.3.6] Manual check.
 *   - Component test for ResetLocalData: renders with fixture data in EN and AR; key interactions
 *     fire callbacks.
 *
 * Integration Notes: Integrated on Day 6 (Sun 6 Dec) by M1 following docs/integration-guide.md.
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

"use client";

import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useState } from "react";
import { RotateCcw } from "lucide-react";
import { toast } from "sonner";
import { sidebarCollapsedKey } from "@/components/layout/AppShell";
import { ConfirmDialog } from "@/components/shared/ConfirmDialog";
import { Button } from "@/components/ui/button";
import { localeCookie } from "@/i18n/config";
import { clearAgentEvents } from "@/lib/agent-events";
import { resetMockProjectRepository } from "@/lib/project-repository";
import { setThemePreference } from "@/lib/theme";
import { usePreferencesStore } from "../../store/preferences.store";

/**
 * Clears everything this browser keeps: language and theme cookies, sidebar and view choices, and
 * the MOCK-mode demo data (seeded projects, simulated agent events). Server data is never touched;
 * projects are deleted from /projects.
 */
export function resetLocalData(): void {
  document.cookie = `${localeCookie}=; path=/; max-age=0; samesite=lax`;
  setThemePreference("system");
  try {
    window.localStorage.removeItem(sidebarCollapsedKey);
  } catch {
    // Storage blocked: nothing was saved there.
  }
  usePreferencesStore.getState().reset();
  usePreferencesStore.persist.clearStorage();
  resetMockProjectRepository();
  clearAgentEvents();
}

export interface ResetLocalDataProps {
  /** Injected in tests. */
  onReset?: () => void;
}

/** "Reset local data" with a confirmation that says server data is kept. */
export function ResetLocalData({ onReset = resetLocalData }: ResetLocalDataProps) {
  const t = useTranslations("platform.settings.localData");
  const router = useRouter();
  const [open, setOpen] = useState(false);

  return (
    <>
      <Button variant="secondary" onClick={() => setOpen(true)}>
        <RotateCcw aria-hidden />
        {t("button")}
      </Button>
      <ConfirmDialog
        variant="reset"
        open={open}
        onOpenChange={setOpen}
        title={t("confirmTitle")}
        description={t("confirmDescription")}
        onConfirm={() => {
          onReset();
          toast.success(t("done"));
          router.refresh(); // re-render in the default language
        }}
      />
    </>
  );
}
