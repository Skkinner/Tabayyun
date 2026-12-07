import { cn } from "@/lib/utils";

/**
 * The guide's divider (§7): a nib-angled line with two copper dots. Drawn in CSS so the line can
 * follow the theme (Ink on light, Paper on dark — both allowed by the guide); dots stay Copper.
 */
export function BrandDivider({ className }: { className?: string }) {
  return (
    <div aria-hidden="true" className={cn("flex items-center gap-2", className)}>
      <span className="h-1 flex-1 -skew-x-[40deg] rounded-[1px] bg-text" />
      <span className="flex gap-1">
        <span className="size-2 rotate-45 bg-copper" />
        <span className="size-2 rotate-45 bg-copper" />
      </span>
    </div>
  );
}
