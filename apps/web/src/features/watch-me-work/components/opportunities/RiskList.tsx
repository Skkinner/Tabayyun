'use client';
/** RiskList — what the employee should check before trusting the automation. WBS 4.5.1. Owner: Member 4. */
import { AlertTriangle } from 'lucide-react';
import { useTranslations } from 'next-intl';

export function RiskList({ risks }: { risks: string[] }) {
  const t = useTranslations('wmw.opportunities.risks');
  if (!risks.length) return null;
  return (
    <section aria-labelledby="wmw-risks-title" className="flex flex-col gap-2 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-risks-title" className="font-semibold">
        {t('title')}
      </h2>
      <ul className="flex flex-col gap-2 text-sm">
        {risks.map((r) => (
          <li key={r} dir="auto" className="flex items-start gap-2">
            <AlertTriangle aria-hidden className="mt-0.5 size-4 shrink-0 text-warning" />
            {r}
          </li>
        ))}
      </ul>
    </section>
  );
}
