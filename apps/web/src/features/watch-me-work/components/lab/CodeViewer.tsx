'use client';
/**
 * CodeViewer — the generated script, read-only, LTR monospace with line numbers, plus download.
 * The code is shown as text only; nothing on this page executes it. WBS 4.6.2. Owner: Member 4.
 */
import { Download } from 'lucide-react';
import { useTranslations } from 'next-intl';
import type { AutomationScript } from '@/contracts/watch-me-work';

/** Download the script as a .py file (client-side; the code never runs in the browser). */
export function downloadScript(script: Pick<AutomationScript, 'code' | 'entryPoint'>): void {
  const blob = new Blob([script.code], { type: 'text/x-python;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = script.entryPoint.replace(/[^\w.-]/g, '_') || 'automation.py';
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export function CodeViewer({ script }: { script: AutomationScript }) {
  const t = useTranslations('wmw.lab.code');
  const lines = script.code.replace(/\n$/, '').split('\n');
  return (
    <section aria-labelledby="wmw-code-title" className="flex min-w-0 flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 id="wmw-code-title" className="flex items-center gap-2 font-semibold">
          <span dir="ltr" className="font-mono">
            {script.entryPoint}
          </span>
          <span className="rounded-full bg-muted/15 px-2 py-0.5 text-xs text-muted">{t('version', { v: script.version })}</span>
        </h2>
        <button
          type="button"
          onClick={() => downloadScript(script)}
          className="flex items-center gap-1 rounded-md border border-border px-3 py-1.5 text-sm hover:border-primary"
        >
          <Download aria-hidden className="size-4" /> {t('download')}
        </button>
      </div>
      <pre
        dir="ltr"
        tabIndex={0}
        aria-label={t('label', { name: script.entryPoint })}
        className="max-h-[28rem] overflow-auto rounded-lg border border-sidebar-foreground/10 bg-sidebar p-4 text-start font-mono text-xs leading-5 text-sidebar-foreground"
      >
        <code>
          {lines.map((line, i) => (
            <span key={i} className="block">
              <span aria-hidden className="me-3 inline-block w-8 select-none text-end text-sidebar-foreground/40">
                {i + 1}
              </span>
              {line || ' '}
            </span>
          ))}
        </code>
      </pre>
    </section>
  );
}
