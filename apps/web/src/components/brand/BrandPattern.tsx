import { cn } from "@/lib/utils";

/**
 * The guide's pattern (§7): the six dots of the name around a line. Background only — never behind
 * the logo or body text — so place it in an empty area of a `relative` parent.
 * `auto` follows the theme (Paper pattern in light, Ink pattern in dark).
 */
export function BrandPattern({ tone = "auto", className }: { tone?: "light" | "dark" | "auto"; className?: string }) {
  const image = tone === "auto" ? "var(--brand-pattern)" : `url(/brand/pattern-${tone}.png)`;
  return (
    <div
      aria-hidden="true"
      className={cn("pointer-events-none absolute bg-repeat", className)}
      style={{ backgroundImage: image, backgroundSize: "400px auto" }}
    />
  );
}
