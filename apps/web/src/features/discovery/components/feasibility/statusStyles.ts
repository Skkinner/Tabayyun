export const CRITERION_STYLE = {
  pass: 'border-primary/40 bg-accent text-accent-foreground',
  warn: 'border-warning/50 bg-warning/10 text-warning',
  fail: 'border-error/50 bg-error/10 text-error',
} as const;

export const CRITERION_MARK = { pass: '✓', warn: '!', fail: '✕' } as const;

export const DECISION_STYLE = {
  go: 'border-primary/50 bg-accent text-accent-foreground',
  no_go: 'border-error/50 bg-error/10 text-error',
  needs_more_data: 'border-warning/60 bg-warning/10 text-warning',
} as const;
