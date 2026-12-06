// WBS 1.3.7 Landing page: the short "why" explanation between the hero and the capabilities.
import { useTranslations } from "next-intl";
import { cn } from "@/lib/utils";
import { landingHeading, landingSection } from "./sections";

export interface ExplanationProps {
  className?: string;
}

/** Why Tali'a exists: the stalled first week of an AI project. */
export function Explanation({ className }: ExplanationProps) {
  const t = useTranslations("platform.landing.explanation");

  return (
    <section aria-labelledby="landing-why" className={cn(landingSection, "py-12", className)}>
      <div className="max-w-3xl">
        <h2 id="landing-why" className={cn(landingHeading, "text-2xl")}>
          {t("title")}
        </h2>
        <p className="mt-4 text-lg text-muted">{t("body")}</p>
      </div>
    </section>
  );
}
