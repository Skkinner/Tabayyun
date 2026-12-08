'use client';
/** RunButton — run the test, or run it again after a failure; disabled while running. WBS 4.6.2. Owner: Member 4. */
import { Play, RotateCcw } from 'lucide-react';
import { useTranslations } from 'next-intl';

export interface RunButtonProps {
  running: boolean;
  retry: boolean;
  disabled?: boolean;
  onRun(): void;
}

export function RunButton({ running, retry, disabled, onRun }: RunButtonProps) {
  const t = useTranslations('wmw.lab.run');
  return (
    <button
      type="button"
      onClick={onRun}
      disabled={running || disabled}
      aria-busy={running}
      className="flex items-center justify-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
    >
      {retry ? <RotateCcw aria-hidden className="size-4" /> : <Play aria-hidden className="size-4" />}
      {running ? t('running') : retry ? t('retry') : t('run')}
    </button>
  );
}
