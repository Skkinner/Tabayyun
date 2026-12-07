import { cn } from "@/lib/utils";

/**
 * The guide's pattern (§7): the six dots of the name around a line. Background only — never behind
 * the logo or body text — so place it in an empty area of the parent (the parent is `relative`).
 */
export function BrandPattern({ tone, className }: { tone: "light" | "dark"; className?: string }) {
  return (
    <div
      aria-hidden="true"
      className={cn("pointer-events-none absolute bg-repeat", className)}
      style={{ backgroundImage: `url(/brand/pattern-${tone}.png)`, backgroundSize: "400px auto" }}
    />
  );
}
