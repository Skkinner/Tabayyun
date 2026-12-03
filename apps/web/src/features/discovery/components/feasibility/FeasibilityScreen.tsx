'use client';

import Link from 'next/link';
import { useTranslations } from 'next-intl';
import { errorKey } from '../../hooks/errors';
import { useFeasibility } from '../../hooks/useFeasibility';
import { DEMO_PROJECTS } from '../../mocks';
import { EmptyBlock, ErrorBlock, LoadingBlock, PageHeader } from '../shared/StateViews';
import { primaryButtonClass, secondaryButtonClass } from '../shared/styles';
import { DecisionCard } from './DecisionCard';
import { MetricsTable } from './MetricsTable';
import { ModelComparisonChart } from './ModelComparisonChart';
import { NextSteps } from './NextSteps';
import { ReadinessChecklist } from './ReadinessChecklist';
import { RuleAlternativeCard } from './RuleAlternativeCard';
import { ScenarioSwitch } from './ScenarioSwitch';

export function FeasibilityScreen({ projectId }: { projectId: string }) {
  const t = useTranslations('discovery');
  const feasibility = useFeasibility(projectId);
  const { data, status, mode } = feasibility;
  const fallback = DEMO_PROJECTS.find((project) => project.id === projectId)?.demo === 'C' ? 'no_go' : 'go';
  const actions =
    mode === 'mock' ? (
      <ScenarioSwitch
        value={feasibility.scenario}
        fallback={data?.decision ?? fallback}
        onChange={feasibility.actions.chooseScenario}
        disabled={status === 'loading'}
      />
    ) : (
      <button type="button" className={secondaryButtonClass} onClick={feasibility.actions.rerun} disabled={feasibility.rerunning || status === 'loading'}>
        {feasibility.rerunning ? t('feasibility.rerunning') : t('feasibility.runAgain')}
      </button>
    );
  const header = <PageHeader eyebrow="2.5" title={t('feasibility.title')} description={t('feasibility.description')} actions={actions} />;

  if (status === 'needsApproval') {
    return (
      <div>
        {header}
        <EmptyBlock
          title={t('feasibility.needsApprovalTitle')}
          body={t('feasibility.needsApprovalBody')}
          action={
            <Link href={`/projects/${projectId}/problem`} className={primaryButtonClass}>
              {t('feasibility.goToProblem')}
            </Link>
          }
        />
      </div>
    );
  }
  if (status === 'error') {
    return (
      <div>
        {header}
        <ErrorBlock message={t(errorKey(feasibility.error))} onRetry={feasibility.actions.reload} />
      </div>
    );
  }
  if (status === 'loading' || !data) {
    return (
      <div>
        {header}
        <p className="mb-3 text-sm text-muted-foreground" aria-live="polite">
          {t('feasibility.loadingSlow')}
        </p>
        <LoadingBlock lines={6} />
      </div>
    );
  }
  const rule = data.criteria.find((item) => item.key === 'rule_alternative');
  return (
    <div className="flex flex-col gap-4" aria-busy={feasibility.rerunning}>
      {header}
      <div className="grid gap-4 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
        <div className="flex flex-col gap-4">
          <DecisionCard decision={data.decision} suggestedTask={data.suggestedTask} recommendedBaseline={data.recommendedBaseline} origin={data.origin} />
          <RuleAlternativeCard ruleAlternative={data.ruleAlternative} status={rule?.status} />
        </div>
        <ReadinessChecklist criteria={data.criteria} />
      </div>
      <ModelComparisonChart evaluations={data.evaluations} />
      {data.evaluations.length ? <MetricsTable evaluations={data.evaluations} /> : null}
      <NextSteps limitations={data.limitations} nextSteps={data.nextSteps} />
      <div className="flex justify-end">
        <Link href={`/projects/${projectId}/report`} className={primaryButtonClass}>
          {t('feasibility.continueToReport')}
        </Link>
      </div>
    </div>
  );
}
