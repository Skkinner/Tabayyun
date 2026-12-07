/**
 * TALI'A (طليعة) — Mobile navigation sheet (WBS 1.3.1, shared release 0.2).
 * Owner: Member 1 — Fahad · Branch: feature/platform-foundation
 *
 * The Sidebar inside a modal sheet below 768 px. Built here rather than on components/ui/sheet
 * because that primitive arrives with 1.3.2; it can switch to it then without changing AppShell.
 * Modal behaviour: focus moves in and is trapped, Escape or the backdrop closes it, focus returns
 * to the menu button, the page behind does not scroll. Opens from the start edge (right in RTL).
 */

"use client";

import { useTranslations } from "next-intl";
import { useEffect, useRef } from "react";
import { X } from "lucide-react";
import { Sidebar } from "./Sidebar";

export interface MobileNavProps {
  open: boolean;
  /** Keep this stable (useCallback): the focus trap re-binds when it changes. */
  onClose: () => void;
}

const FOCUSABLE = 'a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])';

export function MobileNav({ open, onClose }: MobileNavProps) {
  const t = useTranslations("platform.shell");
  const panelRef = useRef<HTMLDivElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!open) return;
    const previous = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const { body } = document;
    const overflow = body.style.overflow;
    body.style.overflow = "hidden";
    closeRef.current?.focus();

    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        event.preventDefault();
        onClose();
        return;
      }
      if (event.key !== "Tab" || !panelRef.current) return;
      const items = Array.from(panelRef.current.querySelectorAll<HTMLElement>(FOCUSABLE));
      if (items.length === 0) return;
      const first = items[0];
      const last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }

    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("keydown", onKeyDown);
      body.style.overflow = overflow;
      previous?.focus();
    };
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 tablet:hidden">
      <div aria-hidden className="absolute inset-0 bg-sidebar/60 animate-in fade-in" onClick={onClose} />
      <div
        ref={panelRef}
        role="dialog"
        aria-modal="true"
        aria-label={t("primaryNav")}
        className="absolute inset-y-0 start-0 w-sidebar max-w-[85vw] shadow-overlay animate-in slide-in-from-left rtl:slide-in-from-right"
      >
        <button
          ref={closeRef}
          type="button"
          onClick={onClose}
          aria-label={t("closeMenu")}
          className="absolute end-3 top-3 z-10 inline-flex size-10 items-center justify-center rounded-md text-sidebar-foreground/70 transition-colors hover:bg-sidebar-foreground/5 hover:text-sidebar-foreground focus-visible:outline-verdigris"
        >
          <X aria-hidden className="size-5" />
        </button>
        <Sidebar variant="sheet" onNavigate={onClose} />
      </div>
    </div>
  );
}
