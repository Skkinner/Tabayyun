"use client";

import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

export interface SegmentedOption {
  value: string;
  label: string;
  icon?: LucideIcon;
  /** BCP 47 tag when the label is in another language (e.g. "العربية" on the English page). */
  lang?: string;
}

export interface SegmentedControlProps {
  name: string;
  labelledBy: string;
  value: string;
  options: SegmentedOption[];
  onChange: (value: string) => void;
  disabled?: boolean;
}

/** Radio group drawn as segments: arrow keys move between options, the choice applies at once. */
export function SegmentedControl({ name, labelledBy, value, options, onChange, disabled }: SegmentedControlProps) {
  return (
    <div
      role="radiogroup"
      aria-labelledby={labelledBy}
      className="inline-flex flex-wrap gap-1 rounded-sm border border-border bg-background p-1"
    >
      {options.map(({ value: option, label, icon: Icon, lang }) => (
        <label
          key={option}
          className={cn(
            "relative inline-flex cursor-pointer items-center gap-2 rounded-sm px-4 py-1.5 text-sm",
            "has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-primary",
            value === option ? "bg-accent font-medium text-accent-foreground shadow-sm" : "text-muted hover:text-text",
            disabled && "cursor-not-allowed opacity-60",
          )}
        >
          <input
            type="radio"
            name={name}
            value={option}
            checked={value === option}
            disabled={disabled}
            onChange={() => onChange(option)}
            className="sr-only"
          />
          {Icon && <Icon aria-hidden className="size-4" />}
          <span lang={lang}>{label}</span>
        </label>
      ))}
    </div>
  );
}
