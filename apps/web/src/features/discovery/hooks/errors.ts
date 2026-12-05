import type { ApiError } from '@/contracts/common';

export type DiscoveryFailure = ApiError['error'];

export type ErrorMessageKey =
  | 'common.networkError'
  | 'common.unknownError'
  | 'common.conflictError'
  | 'common.missingMandatory'
  | 'common.notFound'
  | 'common.timeoutError'
  | 'common.aiError';

export function errorKey(error: DiscoveryFailure | null): ErrorMessageKey {
  if (!error) return 'common.unknownError';
  const details = error.details ?? {};
  if (details.network) return 'common.networkError';
  if (details.timeout) return 'common.timeoutError';
  if (details.conflict) return 'common.conflictError';
  if (error.code === 'VALIDATION' && Array.isArray(details.missing)) return 'common.missingMandatory';
  if (error.code === 'NOT_FOUND') return 'common.notFound';
  if (details.ai) return 'common.aiError';
  return 'common.unknownError';
}

export function missingOf(error: DiscoveryFailure | null): string[] {
  const missing = error?.details?.missing;
  return Array.isArray(missing) ? (missing as string[]) : [];
}
