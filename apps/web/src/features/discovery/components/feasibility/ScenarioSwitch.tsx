'use client';

import { useTranslations } from 'next-intl';
import type { FeasibilityScenario } from '../../types';

export interface ScenarioSwitchProps {
  value: FeasibilityScenario | undefined;
  fallback: FeasibilityScenario;
  onChange: (value: FeasibilityScenario) => void;
  disabled?: boolean;
}

const OPTIONS: FeasibilityScenario[] = ['go', 'no_go', 'needs_more_data'];

export function ScenarioSwitch({ value, fallback, onChange, disabled }: ScenarioSwitchProps) {
  const t = useTranslations('discovery.feasibility');
  const selected = value ?? fallback;
  return (
    <div role="radiogroup" aria-label={t('scenario')} className="inline-flex flex-wrap items-center gap-1 rounded-lg border border-border bg-card p-1">
      <span className="px-2 text-xs font-medium text-muted-foreground">{t('scenario')}</span>
      {OPTIONS.map((option) => (
        <button
          key={option}
          type="button"
          role="radio"
          aria-checked={selected === option}
          disabled={disabled}
          onClick={() => onChange(option)}
          className={`rounded-md px-3 py-1 text-xs font-medium transition focus-visible:outline-2 focus-visible:outline-ring disabled:opacity-50 ${
            selected === option ? 'bg-primary text-primary-foreground' : 'text-foreground hover:bg-muted'
          }`}
        >
          {t(`decision.${option}`)}
        </button>
      ))}
    </div>
  );
}
