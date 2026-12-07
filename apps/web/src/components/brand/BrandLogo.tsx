import Image from "next/image";
import { cn } from "@/lib/utils";

/**
 * Tabayyun logo from the brand guide's supplied files (public/brand). Never recoloured, cropped
 * or retyped. Keeps the guide's minimum screen sizes and its 2x clear space
 * (x = one copper dot ≈ 4.4% of the logo width).
 */
export type BrandLogoVariant = "horizontal" | "latin" | "symbol" | "wordmark";
export type BrandLogoTone = "colour" | "reversed";

export interface BrandLogoProps {
  variant: BrandLogoVariant;
  /** colour: on Paper or white. reversed: on Ink. */
  tone?: BrandLogoTone;
  /** Rendered width in px; raised to the guide's minimum when smaller. */
  size?: number;
  /** Adds the 2x clear space around the logo (default true). */
  clearSpace?: boolean;
  /** Empty alt text when the brand name is already written next to it. */
  decorative?: boolean;
  className?: string;
  priority?: boolean;
}

/** Intrinsic width/height of each file, for the aspect ratio. */
const ratio: Record<BrandLogoVariant, number> = {
  horizontal: 279 / 640,
  latin: 168 / 640,
  symbol: 1,
  wordmark: 316 / 400,
};
const minWidth: Record<BrandLogoVariant, number> = { horizontal: 160, latin: 160, symbol: 16, wordmark: 96 };
/** Files that exist in both tones; the others only exist in colour. */
const hasReversed = new Set<BrandLogoVariant>(["horizontal", "symbol"]);

export const brandName = "Tabayyun تبيُّن";

export function BrandLogo({
  variant,
  tone = "colour",
  size,
  clearSpace = true,
  decorative = false,
  className,
  priority,
}: BrandLogoProps) {
  const width = Math.max(size ?? (variant === "symbol" ? 32 : 160), minWidth[variant]);
  const file =
    variant === "symbol" && width < 32
      ? "symbol-small"
      : `${variant}-${tone === "reversed" && hasReversed.has(variant) ? "reversed" : "colour"}`;
  const pad = clearSpace ? Math.round(width * 0.088) : 0;

  return (
    <span className={cn("inline-flex shrink-0", className)} style={pad ? { padding: pad } : undefined}>
      <Image
        src={`/brand/${file}.png`}
        alt={decorative ? "" : brandName}
        width={width}
        height={Math.round(width * ratio[variant])}
        unoptimized
        priority={priority}
        draggable={false}
      />
    </span>
  );
}
