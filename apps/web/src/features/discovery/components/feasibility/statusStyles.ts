export const CRITERION_STYLE = {
  pass: 'border-emerald-600/40 bg-emerald-50 text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200',
  warn: 'border-amber-600/50 bg-amber-50 text-amber-900 dark:bg-amber-950/40 dark:text-amber-100',
  fail: 'border-destructive/50 bg-destructive/10 text-destructive',
} as const;

export const CRITERION_MARK = { pass: '✓', warn: '!', fail: '✕' } as const;

export const DECISION_STYLE = {
  go: 'border-emerald-600/50 bg-emerald-50 text-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-100',
  no_go: 'border-destructive/50 bg-destructive/10 text-destructive',
  needs_more_data: 'border-amber-600/60 bg-amber-50 text-amber-950 dark:bg-amber-950/40 dark:text-amber-100',
} as const;
