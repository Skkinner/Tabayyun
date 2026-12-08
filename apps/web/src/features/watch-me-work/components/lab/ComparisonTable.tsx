'use client';
/**
 * ComparisonTable — the automated output against the expected (manual) output: rows compared,
 * matched, mismatched; and the time for the sample batch by hand vs by the script. These are
 * measured in the sandbox (or simulated), shown apart from the calculator's estimate.
 * WBS 4.6.2. Owner: Member 4.
 */
import { CheckCircle2, XCircle } from 'lucide-react';
import { useLocale, useTranslations } from 'next-intl';
import type { AutomationTestResult } from '@/contracts/watch-me-work';

export function ComparisonTable({ run }: { run: AutomationTestResult }) {
  const t = useTranslations('wmw.lab.compare');
  const locale = useLocale();
  const fmt = new Intl.NumberFormat(locale === 'ar' ? 'ar-SA-u-nu-latn' : 'en', { maximumFractionDigits: 1 });
  const matched = Math.max(0, run.rowsCompared - run.mismatches);
  const passed = run.status === 'passed';
  const faster = run.automatedDurationSec > 0 ? run.manualDurationSec / run.automatedDurationSec : null;
  const rows: [string, string, string][] = [
    [t('rowsCompared'), fmt.format(run.rowsCompared), ''],
    [t('matched'), fmt.format(matched), ''],
    [t('mismatches'), fmt.format(run.mismatches), run.mismatches ? 'text-error' : ''],
    [t('manualTime'), t('seconds', { s: fmt.format(run.manualDurationSec) }), ''],
    [t('automatedTime'), t('seconds', { s: fmt.format(run.automatedDurationSec) }), ''],
  ];
  return (
    <section aria-labelledby="wmw-compare-title" className="flex flex-col gap-2">
      <h2 id="wmw-compare-title" className="flex flex-wrap items-center gap-2 font-semibold">
        {t('title')}
        <span className="rounded-full bg-muted/15 px-2 py-0.5 text-xs font-semibold text-muted">
          {run.simulated ? t('simulated') : t('measured')}
        </span>
      </h2>
      <p data-testid="run-status" className={`flex items-center gap-1.5 text-sm font-semibold ${passed ? 'text-success' : 'text-error'}`}>
        {passed ? <CheckCircle2 aria-hidden className="size-4" /> : <XCircle aria-hidden className="size-4" />}
        {passed ? t('passed') : t('failed')}
      </p>
      {run.error && (
        <p dir="auto" className="text-sm text-error">
          {run.error}
        </p>
      )}
      <table className="w-full text-sm">
        <tbody>
          {rows.map(([label, value, cls]) => (
            <tr key={label} className="border-b border-border last:border-0">
              <th scope="row" className="py-1.5 text-start font-normal text-muted">
                {label}
              </th>
              <td className={`py-1.5 text-end font-semibold tabular-nums ${cls}`}>{value}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {faster && passed && <p className="text-xs text-muted">{t('faster', { x: fmt.format(faster) })}</p>}
    </section>
  );
}
