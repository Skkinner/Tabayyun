'use client';

import { BrandDivider } from '@/components/brand';
import { useTranslations } from 'next-intl';
import { useState } from 'react';
import type { DiagnosticReport } from '@/contracts/feasibility';
import type { EvidenceItem } from '../../types';
import { sectionAnchor } from './ReportContents';
import { EvidenceDetail, EvidenceRef } from './EvidenceRef';
import { LtrRuns } from '../shared/LtrRuns';

type Section = DiagnosticReport['sections'][number];
type Block = { kind: 'p'; text: string } | { kind: 'ul'; items: string[] };

export interface ReportSectionProps {
  section: Section;
  evidence: Record<string, EvidenceItem>;
  sourcesLabel: string;
}

export function bodyBlocks(body: string): Block[] {
  const blocks: Block[] = [];
  for (const raw of body.split('\n')) {
    const line = raw.trim();
    if (!line) continue;
    if (line.startsWith('- ')) {
      const last = blocks[blocks.length - 1];
      if (last && last.kind === 'ul') last.items.push(line.slice(2));
      else blocks.push({ kind: 'ul', items: [line.slice(2)] });
    } else {
      blocks.push({ kind: 'p', text: line });
    }
  }
  return blocks;
}

export function ReportSection({ section, evidence, sourcesLabel }: ReportSectionProps) {
  const t = useTranslations('discovery.report');
  const [open, setOpen] = useState<string | null>(null);
  const headingId = `${sectionAnchor(section.key)}-title`;
  const detailId = `${sectionAnchor(section.key)}-evidence`;
  return (
    <section
      id={sectionAnchor(section.key)}
      aria-labelledby={headingId}
      data-section={section.key}
      className="report-section group/section scroll-mt-24"
    >
      <BrandDivider className="report-divider mb-5 group-first/section:hidden" />
      <h2 id={headingId} className="mb-2 text-base font-semibold text-text">
        {section.title}
      </h2>
      <div className="flex flex-col gap-2 text-sm leading-relaxed text-text">
        {bodyBlocks(section.body).map((block, index) =>
          block.kind === 'p' ? (
            <p key={index}>
              <LtrRuns text={block.text} />
            </p>
          ) : (
            <ul key={index} className="list-disc ps-5">
              {block.items.map((item, position) => (
                <li key={position}>
                  <LtrRuns text={item} />
                </li>
              ))}
            </ul>
          ),
        )}
      </div>
      {section.evidenceRefs.length ? (
        <>
          <div role="group" aria-label={t('evidenceFor', { title: section.title })} className="mt-3 flex flex-wrap gap-1.5 print:hidden">
            {section.evidenceRefs.map((ref) => (
              <EvidenceRef
                key={ref}
                refId={ref}
                item={evidence[ref]}
                expanded={open === ref}
                controls={detailId}
                onToggle={() => setOpen(open === ref ? null : ref)}
              />
            ))}
          </div>
          {open ? <EvidenceDetail id={detailId} refId={open} item={evidence[open]} /> : null}
          {section.key === 'evidence' ? null : (
            <p className="report-sources mt-2 hidden text-xs text-muted print:block" dir="auto">
              {sourcesLabel}: {section.evidenceRefs.join(', ')}
            </p>
          )}
        </>
      ) : null}
    </section>
  );
}
