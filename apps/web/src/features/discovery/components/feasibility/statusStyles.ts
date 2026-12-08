export const CRITERION_STYLE = {
  pass: 'border-success/40 bg-success/10 text-success',
  warn: 'border-warning/50 bg-warning/10 text-warning',
  fail: 'border-error/50 bg-error/10 text-error',
} as const;

export const CRITERION_MARK = { pass: '✓', warn: '!', fail: '✕' } as const;

export const DECISION_STYLE = {
  go: 'border-success/50 bg-success/10 text-success',
  no_go: 'border-error/50 bg-error/10 text-error',
  needs_more_data: 'border-warning/60 bg-warning/10 text-warning',
} as const;
