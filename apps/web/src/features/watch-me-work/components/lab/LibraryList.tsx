'use client';
/** LibraryList — the modules the script imports; all are on the sandbox allow-list. WBS 4.6.2. Owner: Member 4. */
import { useTranslations } from 'next-intl';

export function LibraryList({ libraries }: { libraries: string[] }) {
  const t = useTranslations('wmw.lab.libraries');
  return (
    <section aria-labelledby="wmw-libs-title" className="flex flex-col gap-2">
      <h2 id="wmw-libs-title" className="text-sm font-semibold">
        {t('title')}
      </h2>
      <ul className="flex flex-wrap gap-2">
        {libraries.map((l) => (
          <li key={l} dir="ltr" className="rounded-md bg-muted/15 px-2 py-0.5 font-mono text-xs">
            {l}
          </li>
        ))}
      </ul>
      <p className="text-xs text-muted">{t('allowlisted')}</p>
    </section>
  );
}
