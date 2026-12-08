'use client';
/**
 * EvidencePanel — why the agent believes the selected step: the sentence from the description,
 * the screenshot, and/or the moment in the recording. Adapts to whatever sources the step has
 * (C1–C7). WBS 4.4.3. Owner: Member 4.
 */
import { FileText, Image as ImageIcon, Video } from 'lucide-react';
import { useState } from 'react';
import { useTranslations } from 'next-intl';
import type { WorkflowEvidence, WorkflowInput, WorkflowStep } from '@/contracts/watch-me-work';
import { clock } from '../../services/stepsEdit';

export interface EvidencePanelProps {
  step: WorkflowStep | null;
  input: WorkflowInput | null;
  screenshotUrl(id: string): string | null;
}

function Shot({ ev, input, url }: { ev: WorkflowEvidence; input: WorkflowInput | null; url: string | null }) {
  const t = useTranslations('wmw.analysis.evidence');
  const [broken, setBroken] = useState(false);
  const meta = input?.screenshots?.find((s) => s.id === ev.ref);
  const name = meta?.fileName ?? ev.ref;
  return (
    <figure className="flex flex-col gap-1">
      {url && !broken ? (
        // eslint-disable-next-line @next/next/no-img-element -- private API image, not a static asset
        <img
          src={url}
          alt={t('screenshotAlt', { name })}
          onError={() => setBroken(true)}
          className="max-h-72 w-full rounded-lg border border-border bg-background object-contain"
        />
      ) : (
        <div className="flex h-28 items-center justify-center gap-2 rounded-lg border border-dashed border-border bg-muted/10 text-sm text-muted">
          <ImageIcon aria-hidden className="size-5" /> {t('noPreview')}
        </div>
      )}
      <figcaption dir="auto" className="text-xs text-muted">
        {name}
        {meta?.description ? ` · ${meta.description}` : ''}
      </figcaption>
    </figure>
  );
}

export function EvidencePanel({ step, input, screenshotUrl }: EvidencePanelProps) {
  const t = useTranslations('wmw.analysis.evidence');
  return (
    <aside aria-labelledby="wmw-evidence-title" className="flex flex-col gap-3 rounded-lg border bg-surface border-border p-4">
      <h2 id="wmw-evidence-title" className="font-semibold">
        {t('title')}
      </h2>
      {!step ? (
        <p className="text-sm text-muted">{t('pick')}</p>
      ) : (
        <>
          <p dir="auto" className="text-sm">
            <span className="font-semibold">
              {step.order}. {step.description || t('untitled')}
            </span>{' '}
            <span className="text-muted">· {step.application || '—'}</span>
          </p>
          <p className="text-xs text-muted">
            {t(`certainty.${step.certainty}`)} · {t('confidence', { pct: Math.round(step.confidence * 100) })}
          </p>
          {step.evidence.length === 0 && <p className="text-sm text-muted">{t('none')}</p>}
          <ul className="flex flex-col gap-3">
            {step.evidence.map((ev, i) => (
              <li key={`${ev.source}-${ev.ref}-${i}`} className="flex flex-col gap-1.5">
                <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wide text-muted">
                  {ev.source === 'text' && <FileText aria-hidden className="size-4" />}
                  {ev.source === 'screenshots' && <ImageIcon aria-hidden className="size-4" />}
                  {ev.source === 'video' && <Video aria-hidden className="size-4" />}
                  {t(`source.${ev.source}`)}
                </p>
                {ev.source === 'text' && (
                  <blockquote dir="auto" className="border-s-4 border-primary ps-3 text-sm">
                    {ev.excerpt ?? ev.ref}
                  </blockquote>
                )}
                {ev.source === 'screenshots' && <Shot ev={ev} input={input} url={screenshotUrl(ev.ref)} />}
                {ev.source === 'video' && (
                  <p className="text-sm">
                    <span dir="ltr" className="rounded bg-muted/15 px-1.5 py-0.5 font-mono">
                      {ev.startSec != null ? clock(ev.startSec) : ev.ref.replace(/^t=/, '')}
                      {ev.endSec != null ? `–${clock(ev.endSec)}` : ''}
                    </span>{' '}
                    <span className="text-muted">{t('videoDeleted')}</span>
                  </p>
                )}
              </li>
            ))}
          </ul>
        </>
      )}
    </aside>
  );
}
