"use client";

import { useRouter } from "next/navigation";
import { useLocale, useTranslations } from "next-intl";
import { useTransition } from "react";
import { setLocalePreference } from "@/components/layout/LanguageSwitch";
import { type AppLocale, locales, resolveLocale } from "@/i18n/config";
import { SegmentedControl } from "./SegmentedControl";

export interface LanguageSelectProps {
  labelledBy: string;
}

/** English | العربية, each label in its own language. Saved in the locale cookie. */
export function LanguageSelect({ labelledBy }: LanguageSelectProps) {
  const t = useTranslations("platform.language");
  const locale = resolveLocale(useLocale());
  const router = useRouter();
  const [pending, startTransition] = useTransition();

  return (
    <SegmentedControl
      name="language"
      labelledBy={labelledBy}
      value={locale}
      disabled={pending}
      onChange={(value) => {
        setLocalePreference(value as AppLocale);
        startTransition(() => router.refresh());
      }}
      options={locales.map((value) => ({ value, label: t(`names.${value}`), lang: value }))}
    />
  );
}
