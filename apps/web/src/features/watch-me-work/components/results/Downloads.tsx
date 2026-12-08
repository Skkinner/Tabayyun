'use client';
/** Downloads — the approved script (.py) and a results record (.json), built in the browser. WBS 4.6.2. Owner: Member 4. */
import { Download, FileJson } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { AutomationScript } from '@/contracts/watch-me-work';
import { downloadScript } from '../lab/CodeViewer';

export function downloadText(fileName: string, text: string, type = 'application/json;charset=utf-8'): void {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement('a');
  a.href = url;
  a.download = fileName;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export interface DownloadsProps {
  script: AutomationScript;
  report: () => string;
  workflowId: string;
}

export function Downloads({ script, report, workflowId }: DownloadsProps) {
  const t = useTranslations('wmw.results.downloads');
  const btn = 'flex items-center gap-2 rounded-lg border border-border px-4 py-2.5 text-sm font-semibold hover:border-primary';
  return (
    <section aria-labelledby="wmw-downloads-title" className="flex flex-col gap-2 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-downloads-title" className="font-semibold">
        {t('title')}
      </h2>
      <div className="flex flex-wrap gap-3">
        <button type="button" className={btn} onClick={() => downloadScript(script)}>
          <Download aria-hidden className="size-4" /> {t('script', { name: script.entryPoint })}
        </button>
        <button type="button" className={btn} onClick={() => downloadText(`${workflowId}-results.json`, report())}>
          <FileJson aria-hidden className="size-4" /> {t('results')}
        </button>
      </div>
    </section>
  );
}
