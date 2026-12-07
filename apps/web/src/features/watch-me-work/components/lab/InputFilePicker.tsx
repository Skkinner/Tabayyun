'use client';
/**
 * InputFilePicker — the sample files the test runs on (uploaded supporting files, or the 10
 * synthetic Demo B invoices) and the expected file it is compared with. Files are changed on
 * the input page. WBS 4.6.2. Owner: Member 4.
 */
import { FileCheck2, FileText } from 'lucide-react';
import Link from 'next/link';
import { useTranslations } from 'next-intl';
import type { LabSamples } from '../../services/wmw.service';

export function InputFilePicker({ samples, inputHref }: { samples: LabSamples; inputHref: string }) {
  const t = useTranslations('wmw.lab.samples');
  return (
    <section aria-labelledby="wmw-samples-title" className="flex flex-col gap-2">
      <h2 id="wmw-samples-title" className="text-sm font-semibold">
        {t('title')}
      </h2>
      {samples.source === 'none' ? (
        <p role="alert" className="text-sm text-warning">
          {t('none')}
        </p>
      ) : (
        <>
          <p className="text-xs text-muted">{t(samples.source, { count: samples.inputs.length })}</p>
          <ul className="flex max-h-40 flex-col gap-1 overflow-auto text-sm">
            {samples.inputs.map((n) => (
              <li key={n} dir="ltr" className="flex items-center gap-1.5 font-mono text-xs">
                <FileText aria-hidden className="size-3.5 text-muted" /> {n}
              </li>
            ))}
          </ul>
          <p className="flex items-center gap-1.5 text-xs">
            <FileCheck2 aria-hidden className="size-3.5 text-success" />
            {samples.expected ? (
              <>
                {t('expected')}{' '}
                <span dir="ltr" className="font-mono">
                  {samples.expected}
                </span>
              </>
            ) : (
              <span className="text-warning">{t('noExpected')}</span>
            )}
          </p>
        </>
      )}
      <Link href={inputHref} className="text-sm text-primary hover:underline">
        {t('change')}
      </Link>
    </section>
  );
}
