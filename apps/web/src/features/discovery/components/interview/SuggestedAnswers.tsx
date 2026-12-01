'use client';

import { useTranslations } from 'next-intl';
import { cardClass } from '../shared/styles';

export interface SuggestedAnswersProps {
  suggestions: string[];
  onPick: (text: string) => void;
  disabled?: boolean;
}

export function SuggestedAnswers({ suggestions, onPick, disabled }: SuggestedAnswersProps) {
  const t = useTranslations('discovery.interview');
  if (suggestions.length === 0) return null;
  return (
    <section className={`${cardClass} py-3 sm:py-3`} aria-labelledby="suggested-answers-title">
      <h2 id="suggested-answers-title" className="mb-2 text-xs font-semibold text-muted-foreground">
        {t('suggestions')}
      </h2>
      <div className="flex flex-col gap-2">
        {suggestions.map((suggestion) => (
          <button
            key={suggestion}
            type="button"
            disabled={disabled}
            onClick={() => onPick(suggestion)}
            className="rounded-lg border border-dashed border-primary/50 bg-background px-3 py-2 text-start text-sm hover:bg-accent focus-visible:outline-2 focus-visible:outline-ring disabled:opacity-50"
            aria-label={`${t('useSuggestion')}: ${suggestion}`}
            dir="auto"
          >
            {suggestion}
          </button>
        ))}
      </div>
    </section>
  );
}
