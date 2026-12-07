/**
 * TALI'A (طليعة) — implementation brief (kept for reference).
 * Brief derived from talia-full-stack-plan-wbs.html (single source of truth).
 *
 * File: apps/web/src/components/shared/DataTable.tsx
 * Module: Platform & Core (shared)
 * Owner: Member 1 — Fahad · role: Team Leader · Platform, core backend & infrastructure
 * Branch: feature/platform-foundation
 * WBS Task ID: 1.3.2 Shared components (P0, 3.5 h)
 * Priority: P0
 * Scheduled Date: Thu 3 Dec – Fri 4 Dec 2026 (Days 3–4) · includes Friday 4 Dec half day (~4 h at
 *   own time, no meetings)
 * Status: Implemented — WBS 1.3.2 (Thu 3 Dec, shared release 0.3)
 *
 * Purpose: DataTable: TanStack Table wrapper: plain, sortable, diff-highlight and selectable
 *   variants; sticky header; numbers right-aligned.
 *
 * Responsibilities:
 *   - TanStack Table wrapper: plain, sortable, diff-highlight and selectable variants; sticky
 *     header; numbers right-aligned.
 *   - Purpose (section 12): Tabular data.
 *   - Variants: plain, sortable, diff-highlight, selectable.
 *   - Appearance: Zebra off, 13.5 px, sticky header.
 *   - Interaction: Sort, paginate, row select.
 *
 * Implementation Steps:
 *   1. Define the props interface for DataTable using types from src/contracts (no local
 *      re-definitions of contract types).
 *   2. Build it from shadcn/ui primitives in components/ui and design tokens (no raw hex
 *      colours, no gradients, one shadow level only on dialogs/drawer).
 *   3. Implement each listed variant and the loading / disabled / error presentations.
 *   4. Use logical CSS (ms-*, me-*, start, end) so RTL needs no overrides; mirror directional
 *      icons only.
 *   5. Take all user-visible text as props or translated keys — no hard-coded strings.
 *   6. Write a render test per variant in EN and AR.
 *
 * Required Technologies:
 *   - Next.js 15 App Router, TypeScript strict
 *   - Tailwind CSS with the design tokens in src/styles/tokens.css (logical properties
 *     ms-*\/me-*\/start/end only)
 *   - shadcn/ui primitives + Lucide icons (via src/components/ui)
 *   - next-intl (cookie locale, no locale routes)
 *   - TanStack Table
 *
 * Expected Interfaces:
 *   - export function DataTable(props: DataTableProps) — named export.
 *
 * Dependencies:
 *   - [WBS 1.3.2 depends on] 1.3.1
 *   - src/styles/tokens.css
 *   - src/components/ui primitives
 *
 * Independent Development Strategy: Member 1 is the upstream for shared services, so this file is
 *   built first and released in the shared releases (0.1 D1 18:00, 0.2 D2 18:00, 0.3 D3 18:00).
 *   Until a dependency inside the platform is ready, use in-memory adapters and the fixtures each
 *   module already ships; never block on module code — integration with modules happens on Day 6
 *   through their public.py / index.ts only.
 *
 * Edge Cases:
 *   - Loading: Row skeletons.
 *   - Error: Error row with retry.
 *   - Arabic / RTL: Columns order reversed; numbers right-aligned.
 *   - Accessibility: table semantics, scope=col, aria-sort.
 *
 * Acceptance Criteria:
 *   - [WBS 1.3.2] Variants per section 12; AA contrast; RTL; dropzone validation; dialogs trap
 *     focus.
 *
 * Testing Instructions:
 *   - [WBS 1.3.2] Render tests per component.
 *   - Render test for every variant of DataTable; RTL snapshot; keyboard interaction where
 *     interactive.
 *
 * Integration Notes: Released in a shared release; module owners import it from src/components and
 *   review M1 PRs that change it (≤ 15 min).
 *
 * Ownership Boundary: Shared file owned by Member 1 (feature/platform-foundation). Other members
 *   never edit it directly: they open an integration request (a PR to M1, labelled
 *   "integration-request", or "contracts" for contract changes) as described in
 *   docs/integration-guide.md. It must stay free of discovery, data or Watch Me Work business logic;
 *   modules plug in through their own routers, features and public APIs.
 */

"use client";

import {
  type ColumnDef,
  type Row,
  type RowData,
  createColumnHelper,
  createPaginatedRowModel,
  createSortedRowModel,
  rowPaginationFeature,
  rowSelectionFeature,
  rowSortingFeature,
  sortFn_alphanumeric,
  sortFn_basic,
  sortFn_datetime,
  sortFn_text,
  tableFeatures,
  useTable,
} from "@tanstack/react-table";
import type { CellData, TableFeatures } from "@tanstack/react-table";
import { useTranslations } from "next-intl";
import { useEffect, useMemo, useRef } from "react";
import { ArrowDown, ArrowUp, ArrowUpDown, ChevronLeft, ChevronRight } from "lucide-react";
import type { ErrorCode } from "@/contracts/common";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { ErrorState } from "./ErrorState";

/** Features every DataTable registers (stable, module scope). */
export const dataTableFeatures = tableFeatures({
  rowSortingFeature,
  sortedRowModel: createSortedRowModel(),
  sortFns: { alphanumeric: sortFn_alphanumeric, text: sortFn_text, datetime: sortFn_datetime, basic: sortFn_basic },
  rowSelectionFeature,
  rowPaginationFeature,
  paginatedRowModel: createPaginatedRowModel(),
});
export type DataTableFeatures = typeof dataTableFeatures;
// Each column has its own value type, so the column list is heterogeneous in TValue.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type DataTableColumn<T extends RowData> = ColumnDef<DataTableFeatures, T, any>;

/** Typed column helper for DataTable: `const col = dataTableColumns<Row>()`. */
export function dataTableColumns<T extends RowData>() {
  return createColumnHelper<DataTableFeatures, T>();
}

declare module "@tanstack/table-core" {
  // Declaration merging needs the exact upstream type parameters, used or not.
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  interface ColumnMeta<in out TFeatures extends TableFeatures, in out TData extends RowData, TValue extends CellData = CellData> {
    /** Right-aligned, tabular digits, kept LTR inside Arabic text. */
    numeric?: boolean;
  }
}

export interface DataTableProps<T extends RowData> {
  /** Keep stable (module scope or useMemo). */
  columns: DataTableColumn<T>[];
  data: T[];
  /** Accessible name of the table (rendered as a visually hidden caption). */
  caption: string;
  /** Stable application ids (required for selection). */
  getRowId?: (row: T) => string;
  sortable?: boolean;
  selectable?: boolean;
  onSelectionChange?: (ids: string[]) => void;
  /** Paginate client-side when set. */
  pageSize?: number;
  /** Diff-highlight variant: marks changed cells (e.g. before/after cleaning). */
  isChanged?: (row: T, columnId: string) => boolean;
  loading?: boolean;
  error?: { code?: ErrorCode; onRetry?: () => void };
  /** Max height for the scroll area; the header stays sticky inside it. */
  maxHeight?: string;
  className?: string;
}

const EMPTY: never[] = [];

/** TanStack Table v9 wrapper: plain, sortable, diff-highlight and selectable; sticky header. */
export function DataTable<T extends RowData>({
  columns,
  data,
  caption,
  getRowId,
  sortable = false,
  selectable = false,
  onSelectionChange,
  pageSize,
  isChanged,
  loading,
  error,
  maxHeight,
  className,
}: DataTableProps<T>) {
  const t = useTranslations("platform.table");
  const table = useTable({
    features: dataTableFeatures,
    columns,
    data: data ?? EMPTY,
    getRowId: getRowId ? (row: T) => getRowId(row) : undefined,
    enableSorting: sortable,
    enableRowSelection: selectable,
    enableSortingRemoval: true,
    initialState: { pagination: { pageIndex: 0, pageSize: pageSize ?? Math.max(data.length, 1) } },
  });

  const selection = table.state.rowSelection;
  const reported = useRef(selection);
  useEffect(() => {
    if (reported.current === selection) return;
    reported.current = selection;
    // Report ids in row order (not click order) so callers get a predictable list.
    onSelectionChange?.(table.getCoreRowModel().rows.map((r) => r.id).filter((id) => selection[id]));
  }, [selection, onSelectionChange, table]);

  const paginate = pageSize !== undefined;
  const rows = paginate ? table.getRowModel().rows : table.getSortedRowModel().rows;
  const leafCount = table.getAllLeafColumns().length + (selectable ? 1 : 0);
  const pageCount = paginate ? table.getPageCount() : 1;
  const pageIndex = table.state.pagination.pageIndex;

  const allSelected = table.getIsAllPageRowsSelected();
  const someSelected = table.getIsSomePageRowsSelected();
  const selectAllRef = useRef<HTMLInputElement>(null);
  useEffect(() => {
    if (selectAllRef.current) selectAllRef.current.indeterminate = someSelected && !allSelected;
  }, [someSelected, allSelected]);

  const body = useMemo(() => {
    if (loading) {
      return Array.from({ length: Math.min(pageSize ?? 5, 8) }, (_, i) => (
        <tr key={`sk-${i}`} aria-hidden>
          {Array.from({ length: leafCount }, (__, j) => (
            <td key={j} className="px-3 py-2.5">
              <div className="h-3.5 animate-pulse rounded-sm bg-border/70" />
            </td>
          ))}
        </tr>
      ));
    }
    if (error) {
      return (
        <tr>
          <td colSpan={leafCount} className="p-3">
            <ErrorState code={error.code} onRetry={error.onRetry} />
          </td>
        </tr>
      );
    }
    if (rows.length === 0) {
      return (
        <tr>
          <td colSpan={leafCount} className="px-3 py-8 text-center text-muted">
            {t("empty")}
          </td>
        </tr>
      );
    }
    return rows.map((row: Row<DataTableFeatures, T>) => (
      <tr
        key={row.id}
        aria-selected={selectable ? row.getIsSelected() : undefined}
        className={cn("border-b border-border transition-colors last:border-b-0 hover:bg-background/60", row.getIsSelected() && "bg-accent/50")}
      >
        {selectable && (
          <td className="w-10 px-3 py-2">
            <input
              type="checkbox"
              aria-label={t("selectRow")}
              checked={row.getIsSelected()}
              disabled={!row.getCanSelect()}
              onChange={row.getToggleSelectedHandler()}
              className="size-4 accent-[rgb(var(--color-primary))]"
            />
          </td>
        )}
        {row.getAllCells().map((cell) => {
          const numeric = cell.column.columnDef.meta?.numeric;
          const changed = isChanged?.(row.original, cell.column.id) ?? false;
          return (
            <td
              key={cell.id}
              className={cn(
                "px-3 py-2 align-top",
                numeric && "text-right tabular-nums ltr-isolate",
                changed && "bg-warning/10 font-medium",
              )}
            >
              <table.FlexRender cell={cell} />
              {changed && <span className="sr-only"> ({t("changed")})</span>}
            </td>
          );
        })}
      </tr>
    ));
  }, [loading, error, rows, leafCount, pageSize, selectable, isChanged, t, table]);

  return (
    <div className={cn("flex flex-col gap-2", className)}>
      <div
        className="overflow-auto rounded-lg border border-border bg-surface"
        style={maxHeight ? { maxHeight } : undefined}
      >
        <table className="w-full border-collapse text-[13.5px]" aria-busy={loading || undefined}>
          <caption className="sr-only">{caption}</caption>
          <thead className="sticky top-0 z-10 bg-background">
            {table.getHeaderGroups().map((group) => (
              <tr key={group.id} className="border-b border-border">
                {selectable && (
                  <th scope="col" className="w-10 px-3 py-2 text-start">
                    <input
                      ref={selectAllRef}
                      type="checkbox"
                      aria-label={t("selectAll")}
                      checked={allSelected}
                      onChange={table.getToggleAllPageRowsSelectedHandler()}
                      className="size-4 accent-[rgb(var(--color-primary))]"
                    />
                  </th>
                )}
                {group.headers.map((header) => {
                  const numeric = header.column.columnDef.meta?.numeric;
                  const canSort = sortable && header.column.getCanSort();
                  const sorted = header.column.getIsSorted();
                  const Icon = sorted === "asc" ? ArrowUp : sorted === "desc" ? ArrowDown : ArrowUpDown;
                  const content = header.isPlaceholder ? null : <table.FlexRender header={header} />;
                  return (
                    <th
                      key={header.id}
                      scope="col"
                      aria-sort={
                        canSort ? (sorted === "asc" ? "ascending" : sorted === "desc" ? "descending" : "none") : undefined
                      }
                      className={cn(
                        "whitespace-nowrap px-3 py-2.5 text-xs font-semibold uppercase tracking-wide text-muted",
                        numeric ? "text-right" : "text-start",
                      )}
                    >
                      {canSort ? (
                        <button
                          type="button"
                          onClick={header.column.getToggleSortingHandler()}
                          className={cn(
                            "inline-flex items-center gap-1 rounded-sm hover:text-text",
                            sorted && "text-text",
                          )}
                        >
                          {content}
                          <Icon aria-hidden className={cn("size-3.5", !sorted && "opacity-50")} />
                        </button>
                      ) : (
                        content
                      )}
                    </th>
                  );
                })}
              </tr>
            ))}
          </thead>
          <tbody>{body}</tbody>
        </table>
      </div>

      {paginate && pageCount > 1 && !loading && !error && (
        <div className="flex items-center justify-end gap-2 text-sm">
          <span className="text-muted">{t("page", { page: pageIndex + 1, pages: pageCount })}</span>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => table.previousPage()}
            disabled={!table.getCanPreviousPage()}
          >
            <ChevronLeft aria-hidden className="rtl:-scale-x-100" />
            {t("previous")}
          </Button>
          <Button variant="secondary" size="sm" onClick={() => table.nextPage()} disabled={!table.getCanNextPage()}>
            {t("next")}
            <ChevronRight aria-hidden className="rtl:-scale-x-100" />
          </Button>
        </div>
      )}
    </div>
  );
}
