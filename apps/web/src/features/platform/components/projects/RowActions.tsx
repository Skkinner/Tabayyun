/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/features/platform/components/projects/RowActions.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.4 Dashboard and projects page on the real API (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Sat 5 Dec 2026 (Day 5)
 * Status: Implemented — WBS 1.3.4 (Sat 5 Dec)
 *
 * Purpose: RowActions — Continue, rename, archive, delete (ConfirmDialog) actions per project.
 *   Used on /projects (Project management).
 *
 * Responsibilities:
 *   - Continue, rename, archive, delete (ConfirmDialog) actions per project.
 *   - Page context (P03): Find, resume and manage AI projects.
 *
 * Implementation Steps:
 *   1. Define RowActionsProps using types from contracts/project.ts, contracts/agents.ts; do not
 *      redefine contract types locally.
 *   2. Render: Continue, rename, archive, delete (ConfirmDialog) actions per project.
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
 *   - export function RowActions(props: RowActionsProps)
 *
 * Dependencies:
 *   - [WBS 1.3.4 depends on] 1.2.1, 1.3.3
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
 *   - [WBS 1.3.4] Data comes from the API; Continue resumes currentStage; no login anywhere;
 *     actions persist in the database.
 *   - [Page spec P03] All actions persist; filters combine; delete confirms; archived hidden by
 *     default with toggle.
 *
 * Testing Instructions:
 *   - [WBS 1.3.4] Component + API integration tests.
 *   - Component test for RowActions: renders with fixture data in EN and AR; key interactions fire
 *     callbacks.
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

import Link from "next/link";
import { useTranslations } from "next-intl";
import { type FormEvent, useEffect, useId, useState } from "react";
import { Archive, ArchiveRestore, ArrowRight, Pencil, Trash2 } from "lucide-react";
import type { ApiResponse } from "@/contracts/common";
import type { Project } from "@/contracts/project";
import { ConfirmDialog } from "@/components/shared/ConfirmDialog";
import { ErrorState } from "@/components/shared/ErrorState";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { errorStateProps } from "@/lib/api";
import { cn } from "@/lib/utils";
import { continueRoute } from "../../navigation";

export type ProjectActionKind = "rename" | "archive" | "restore" | "delete";

export interface ProjectActionHandlers {
  rename(id: string, name: string): Promise<ApiResponse<Project>>;
  archive(id: string): Promise<ApiResponse<Project>>;
  restore(id: string): Promise<ApiResponse<Project>>;
  remove(id: string): Promise<ApiResponse<Project>>;
}

export interface RowActionsProps {
  project: Project;
  actions: ProjectActionHandlers;
  /** Called after every action with its result (the page shows feedback or the error). */
  onResult?: (kind: ProjectActionKind, result: ApiResponse<Project>, project: Project) => void;
  className?: string;
}

/** Continue, rename, archive / restore and delete (confirmed) for one project. */
export function RowActions({ project, actions, onResult, className }: RowActionsProps) {
  const t = useTranslations("platform.projects");
  const [renaming, setRenaming] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [busy, setBusy] = useState(false);
  const archived = project.status === "archived";
  const name = project.name;

  async function toggleArchive() {
    setBusy(true);
    const kind = archived ? "restore" : "archive";
    const res = await (archived ? actions.restore(project.id) : actions.archive(project.id));
    setBusy(false);
    onResult?.(kind, res, project);
  }

  async function remove() {
    const res = await actions.remove(project.id);
    onResult?.("delete", res, project);
    if (!res.ok) throw new Error(res.error.message); // keeps the dialog open
  }

  return (
    <div className={cn("flex items-center gap-1", className)}>
      {!archived && (
        <Button asChild size="sm">
          <Link href={continueRoute(project)} aria-label={t("actions.continueNamed", { name })}>
            {t("actions.continue")}
            <ArrowRight aria-hidden className="rtl:-scale-x-100" />
          </Link>
        </Button>
      )}
      <Button
        variant="ghost"
        size="icon"
        aria-label={t("actions.renameNamed", { name })}
        title={t("actions.rename")}
        onClick={() => setRenaming(true)}
      >
        <Pencil aria-hidden />
      </Button>
      <Button
        variant="ghost"
        size="icon"
        aria-label={t(archived ? "actions.restoreNamed" : "actions.archiveNamed", { name })}
        title={t(archived ? "actions.restore" : "actions.archive")}
        onClick={toggleArchive}
        loading={busy}
      >
        {!busy && (archived ? <ArchiveRestore aria-hidden /> : <Archive aria-hidden />)}
      </Button>
      <Button
        variant="ghost"
        size="icon"
        aria-label={t("actions.deleteNamed", { name })}
        title={t("actions.delete")}
        onClick={() => setDeleting(true)}
        className="text-error hover:text-error"
      >
        <Trash2 aria-hidden />
      </Button>

      <RenameDialog
        open={renaming}
        onOpenChange={setRenaming}
        project={project}
        onSave={async (next) => {
          const res = await actions.rename(project.id, next);
          onResult?.("rename", res, project);
          return res;
        }}
      />
      <ConfirmDialog
        variant="delete"
        open={deleting}
        onOpenChange={setDeleting}
        title={t("delete.title", { name })}
        description={t("delete.description")}
        onConfirm={remove}
      />
    </div>
  );
}

interface RenameDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  project: Project;
  onSave: (name: string) => Promise<ApiResponse<Project>>;
}

function RenameDialog({ open, onOpenChange, project, onSave }: RenameDialogProps) {
  const t = useTranslations("platform.projects.rename");
  const id = useId();
  const [value, setValue] = useState(project.name);
  const [invalid, setInvalid] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<ApiResponse<Project> | undefined>();

  useEffect(() => {
    if (open) {
      setValue(project.name);
      setInvalid(false);
      setError(undefined);
    }
  }, [open, project.name]);

  async function submit(e: FormEvent) {
    e.preventDefault();
    const next = value.trim();
    if (!next) {
      setInvalid(true);
      return;
    }
    if (next === project.name) {
      onOpenChange(false);
      return;
    }
    setSaving(true);
    const res = await onSave(next);
    setSaving(false);
    if (res.ok) onOpenChange(false);
    else setError(res);
  }

  return (
    <Dialog open={open} onOpenChange={(o) => !saving && onOpenChange(o)}>
      <DialogContent>
        <form onSubmit={submit} className="flex flex-col gap-4" noValidate>
          <DialogHeader>
            <DialogTitle>{t("title")}</DialogTitle>
            <DialogDescription className="sr-only">{project.name}</DialogDescription>
          </DialogHeader>
          <div className="flex flex-col gap-1.5">
            <label htmlFor={`${id}-name`} className="text-sm font-medium">
              {t("label")}
            </label>
            <Input
              id={`${id}-name`}
              value={value}
              dir="auto"
              maxLength={200}
              autoFocus
              aria-invalid={invalid || undefined}
              aria-describedby={invalid ? `${id}-err` : undefined}
              onChange={(e) => {
                setValue(e.target.value);
                setInvalid(false);
              }}
            />
            {invalid && (
              <p id={`${id}-err`} className="text-sm text-error">
                {t("required")}
              </p>
            )}
          </div>
          {error && !error.ok && <ErrorState {...errorStateProps(error)} />}
          <DialogFooter>
            <Button type="button" variant="secondary" onClick={() => onOpenChange(false)} disabled={saving}>
              {t("cancel")}
            </Button>
            <Button type="submit" loading={saving}>
              {t("save")}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
