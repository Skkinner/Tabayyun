'use client';
/**
 * ClarificationQuestions — the agent could not map the routine (needs_info) and asks.
 * Answers are added to the task description and the analysis runs again. WBS 4.4.3. Owner: Member 4.
 */
import { MessageCircleQuestion } from 'lucide-react';
import Link from 'next/link';
import { useId, useState } from 'react';
import { useTranslations } from 'next-intl';
import { fieldCls } from '../input/TextDescriptionInput';

export interface ClarificationQuestionsProps {
  questions: string[];
  /** Show the "your answers are needed" variant (no steps yet) instead of optional questions. */
  blocking: boolean;
  submitting: boolean;
  inputHref: string;
  onSubmit(answers: { question: string; answer: string }[]): void;
}

export function ClarificationQuestions({ questions, blocking, submitting, inputHref, onSubmit }: ClarificationQuestionsProps) {
  const t = useTranslations('wmw.analysis.questions');
  const id = useId();
  const [answers, setAnswers] = useState<string[]>(() => questions.map(() => ''));
  if (!questions.length) return null;
  const filled = answers.some((a) => a.trim());

  return (
    <section
      aria-labelledby={`${id}-title`}
      className={`flex flex-col gap-3 rounded-xl border p-4 ${blocking ? 'border-warning bg-warning/10' : 'border-border'}`}
    >
      <h2 id={`${id}-title`} className="flex items-center gap-2 font-semibold">
        <MessageCircleQuestion aria-hidden className="size-5" /> {blocking ? t('blockingTitle') : t('title')}
      </h2>
      <p className="text-sm text-muted">{blocking ? t('blockingBody') : t('body')}</p>
      <ol className="flex flex-col gap-3">
        {questions.map((q, i) => (
          <li key={q} className="flex flex-col gap-1.5">
            <label htmlFor={`${id}-q${i}`} dir="auto" className="text-sm font-semibold">
              {i + 1}. {q}
            </label>
            <textarea
              id={`${id}-q${i}`}
              dir="auto"
              rows={2}
              maxLength={1000}
              className={fieldCls}
              value={answers[i] ?? ''}
              onChange={(e) => setAnswers((prev) => prev.map((a, k) => (k === i ? e.target.value : a)))}
            />
          </li>
        ))}
      </ol>
      <div className="flex flex-wrap items-center gap-3">
        <button
          type="button"
          disabled={!filled || submitting}
          onClick={() =>
            onSubmit(questions.map((question, i) => ({ question, answer: answers[i] ?? '' })).filter((a) => a.answer.trim()))
          }
          className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {submitting ? t('submitting') : t('submit')}
        </button>
        <Link href={inputHref} className="text-sm text-primary underline-offset-2 hover:underline">
          {t('editInputs')}
        </Link>
      </div>
    </section>
  );
}
