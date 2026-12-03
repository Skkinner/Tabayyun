import type { ModelEvaluation } from '@/contracts/feasibility';

export type PrimaryMetric = 'MAE' | 'F1';

export interface ModelRow {
  model: ModelEvaluation['model'];
  label: string;
  mae?: number;
  mape?: number;
  f1?: number;
  delta?: number;
  value: number;
  illustrative: boolean;
  isBaseline: boolean;
  isBest: boolean;
}

export function primaryMetric(evaluations: ModelEvaluation[]): PrimaryMetric {
  return evaluations.some((item) => item.metric === 'F1') ? 'F1' : 'MAE';
}

export function baselineModel(metric: PrimaryMetric): ModelEvaluation['model'] {
  return metric === 'F1' ? 'rule_based' : 'naive_seasonal';
}

export function modelRows(evaluations: ModelEvaluation[]): ModelRow[] {
  const metric = primaryMetric(evaluations);
  const baseline = baselineModel(metric);
  const rows: ModelRow[] = [];
  for (const item of evaluations) {
    let row = rows.find((existing) => existing.model === item.model);
    if (!row) {
      row = { model: item.model, label: item.label, value: 0, illustrative: item.illustrative, isBaseline: item.model === baseline, isBest: false };
      rows.push(row);
    }
    if (item.metric === 'MAE') row.mae = item.value;
    if (item.metric === 'MAPE') row.mape = item.value;
    if (item.metric === 'F1') row.f1 = item.value;
    if (item.metric === metric) {
      row.value = item.value;
      row.delta = item.deltaVsNaive ?? undefined;
    }
    row.illustrative = row.illustrative || item.illustrative;
  }
  const candidates = rows.filter((row) => !row.isBaseline);
  if (candidates.length) {
    let best = candidates[0];
    for (const row of candidates) {
      if (metric === 'F1' ? row.value > best.value : row.value < best.value) best = row;
    }
    best.isBest = true;
  }
  return rows;
}
