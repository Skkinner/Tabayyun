'use client';

import { useTranslations } from 'next-intl';
import { useRef } from 'react';
import type { ProblemStatement } from '@/contracts/discovery';
import { AI_TASKS } from '../../lib/problem-fields';
import type { ProblemPatch } from '../../types';
import { cardClass } from '../shared/styles';
import { EditableField, type EditableKind } from './EditableField';

type EditableKey =
  | 'businessObjective'
  | 'decisionToImprove'
  | 'decisionMaker'
  | 'currentProcess'
  | 'decisionFrequency'
  | 'targetVariable'
  | 'potentialAiTask'
  | 'painPoints'
  | 'successCriteria'
  | 'constraints'
  | 'stakeholders'
  | 'businessImpact'
  | 'summary'
  | 'assumptions'
  | 'missingInformation'
  | 'initialRecommendation';

const KINDS: Record<EditableKey, EditableKind> = {
  businessObjective: 'textarea',
  decisionToImprove: 'text',
  decisionMaker: 'text',
  currentProcess: 'textarea',
  decisionFrequency: 'text',
  targetVariable: 'text',
  potentialAiTask: 'select',
  painPoints: 'list',
  successCriteria: 'list',
  constraints: 'list',
  stakeholders: 'list',
  businessImpact: 'textarea',
  summary: 'textarea',
  assumptions: 'list',
  missingInformation: 'list',
  initialRecommendation: 'textarea',
};

const SECTIONS: { key: 'decision' | 'target' | 'lists' | 'impact' | 'summary'; fields: EditableKey[] }[] = [
  { key: 'decision', fields: ['businessObjective', 'decisionToImprove', 'decisionMaker', 'currentProcess', 'decisionFrequency'] },
  { key: 'target', fields: ['targetVariable', 'potentialAiTask'] },
  { key: 'lists', fields: ['painPoints', 'successCriteria', 'constraints'] },
  { key: 'impact', fields: ['stakeholders', 'businessImpact'] },
  { key: 'summary', fields: ['summary', 'assumptions', 'missingInformation', 'initialRecommendation'] },
];

export interface ProblemStatementEditorProps {
  problem: ProblemStatement;
  disabled: boolean;
  onSaveField: (patch: ProblemPatch) => Promise<boolean>;
  onEditingChange: (editing: boolean) => void;
}

export function ProblemStatementEditor({ problem, disabled, onSaveField, onEditingChange }: ProblemStatementEditorProps) {
  const t = useTranslations('discovery');
  const openFields = useRef<Set<string>>(new Set());

  function labelOf(key: EditableKey): string {
    if (key === 'summary') return t('problem.summaryLabel');
    if (key === 'assumptions') return t('problem.assumptions');
    if (key === 'missingInformation') return t('problem.missingInformation');
    if (key === 'initialRecommendation') return t('problem.initialRecommendation');
    return t(`fields.${key}`);
  }

  function valueOf(key: EditableKey): string | string[] {
    const value = problem[key];
    if (Array.isArray(value)) return value;
    return value ?? '';
  }

  function trackEditing(key: string, editing: boolean) {
    if (editing) openFields.current.add(key);
    else openFields.current.delete(key);
    onEditingChange(openFields.current.size > 0);
  }

  const taskOptions = AI_TASKS.map((task) => ({ value: task, label: t(`aiTasks.${task}`) }));

  return (
    <div className="flex flex-col gap-4">
      {SECTIONS.map((section) => (
        <section key={section.key} className={`${cardClass} flex flex-col gap-1`} aria-labelledby={`sec-${section.key}`}>
          <h2 id={`sec-${section.key}`} className="mb-1 text-base font-semibold">
            {t(`problem.sections.${section.key}`)}
          </h2>
          {section.fields.map((key) => (
            <EditableField
              key={`${key}-${problem.version}`}
              id={`problem-${key}`}
              label={labelOf(key)}
              kind={KINDS[key]}
              value={valueOf(key)}
              options={key === 'potentialAiTask' ? taskOptions : undefined}
              disabled={disabled}
              onSave={(value) => onSaveField({ [key]: value } as ProblemPatch)}
              onEditingChange={(editing) => trackEditing(key, editing)}
            />
          ))}
        </section>
      ))}
    </div>
  );
}
