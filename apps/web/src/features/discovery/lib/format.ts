export function formatDate(value: string | null | undefined, locale: string): string {
  if (!value) return '';
  return new Intl.DateTimeFormat(locale === 'ar' ? 'ar-u-nu-latn' : 'en-GB', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(value));
}

export function formatNumber(value: number | undefined, locale: string, digits = 2): string {
  if (value === undefined || value === null || Number.isNaN(value)) return '—';
  const tag = locale === 'ar' ? 'ar-u-nu-latn' : 'en';
  return new Intl.NumberFormat(tag, { maximumFractionDigits: digits }).format(value);
}

export function formatSigned(value: number | undefined, locale: string, digits = 2): string {
  if (value === undefined || value === null || Number.isNaN(value)) return '—';
  const text = formatNumber(Math.abs(value), locale, digits);
  if (value > 0) return `+${text}`;
  if (value < 0) return `−${text}`;
  return text;
}
