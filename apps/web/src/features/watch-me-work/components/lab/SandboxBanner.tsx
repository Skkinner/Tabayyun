'use client';
/**
 * SandboxBanner — where the code runs: a locked-down container (no network, 512 MB, 1 CPU, 30 s,
 * read-only inputs), or "simulated" when the result came from fixtures and nothing ran.
 * WBS 4.6.2. Owner: Member 4.
 */
import { FlaskConical, ShieldCheck } from 'lucide-react';
import { useTranslations } from 'next-intl';

export function SandboxBanner({ simulated }: { simulated: boolean }) {
  const t = useTranslations('wmw.lab.banner');
  return (
    <p
      role="note"
      className={`flex items-start gap-2 rounded-lg border px-4 py-3 text-sm ${
        simulated ? 'border-warning bg-warning/10' : 'border-success bg-success/10'
      }`}
    >
      {simulated ? (
        <FlaskConical aria-hidden className="mt-0.5 size-4 shrink-0 text-warning" />
      ) : (
        <ShieldCheck aria-hidden className="mt-0.5 size-4 shrink-0 text-success" />
      )}
      <span>
        <span className="font-semibold">{simulated ? t('simulatedTitle') : t('sandboxTitle')}</span>{' '}
        {simulated ? t('simulatedBody') : t('sandboxBody')}
      </span>
    </p>
  );
}
