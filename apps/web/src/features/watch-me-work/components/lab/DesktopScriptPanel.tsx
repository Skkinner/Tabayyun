'use client';
/**
 * DesktopScriptPanel — for routines in desktop-only apps: generates a pyautogui script the
 * employee downloads and runs on their own computer. Tali'a never runs it (not in the sandbox,
 * not in the browser), so it has no test run or approval here; the warning says so before the
 * download. WBS 4.6.5 (P1). Owner: Member 4.
 */
import { AlertTriangle, Download, Monitor } from 'lucide-react';
import { useState } from 'react';
import { useTranslations } from 'next-intl';
import type { ErrorCode } from '@/contracts/common';
import type { AutomationScript } from '@/contracts/watch-me-work';
import { getWmwService } from '../../services/wmw.service';
import { useErrorText } from '../states';
import { downloadScript } from './CodeViewer';

const btn =
  'flex items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-semibold hover:border-primary disabled:cursor-not-allowed disabled:opacity-50';

export function DesktopScriptPanel({ workflowId }: { workflowId: string }) {
  const t = useTranslations('wmw.lab.desktop');
  const errorText = useErrorText();
  const [script, setScript] = useState<AutomationScript | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const onGenerate = async () => {
    setBusy(true);
    setError(null);
    const svc = await getWmwService();
    const res = await svc.generateDesktopScript(workflowId);
    setBusy(false);
    if (!res.ok) return setError(errorText(res.error.code as ErrorCode, res.error.message));
    setScript(res.data);
  };

  return (
    <section aria-labelledby="wmw-desktop-title" className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-desktop-title" className="flex items-center gap-2 font-semibold">
        <Monitor aria-hidden className="size-4" /> {t('title')}
      </h2>
      <p className="max-w-prose text-sm text-muted">{t('body')}</p>
      {!script && (
        <button type="button" className={`${btn} self-start`} disabled={busy} onClick={() => void onGenerate()}>
          {busy ? t('generating') : t('generate')}
        </button>
      )}
      {error && (
        <p role="alert" className="text-sm text-error">
          {error}
        </p>
      )}
      {script && (
        <>
          <div role="note" className="flex gap-3 rounded-lg border border-warning bg-warning/10 p-3 text-sm">
            <AlertTriangle aria-hidden className="mt-0.5 size-4 shrink-0 text-warning" />
            <div className="flex flex-col gap-1">
              <p className="font-semibold">{t('warningTitle')}</p>
              <ul className="list-disc ps-5">
                <li>{t('notTested')}</li>
                <li>{t('readFirst')}</li>
                <li>{t('stop')}</li>
                <li>{t('screens')}</li>
              </ul>
            </div>
          </div>
          <button type="button" className={`${btn} self-start`} onClick={() => downloadScript(script)}>
            <Download aria-hidden className="size-4" /> {t('download', { name: script.entryPoint })}
          </button>
          <details className="text-sm">
            <summary className="cursor-pointer text-primary">{t('preview')}</summary>
            <pre dir="ltr" tabIndex={0} className="mt-2 max-h-72 overflow-auto rounded-lg border border-sidebar-foreground/10 bg-sidebar p-4 text-start font-mono text-xs leading-5 text-sidebar-foreground">
              <code>{script.code}</code>
            </pre>
          </details>
        </>
      )}
    </section>
  );
}
