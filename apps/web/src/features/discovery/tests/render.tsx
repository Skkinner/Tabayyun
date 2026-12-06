import { render } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import type { ReactElement } from 'react';
import ar from '../messages/ar.json';
import en from '../messages/en.json';

export function renderWithIntl(ui: ReactElement, locale: 'en' | 'ar' = 'en') {
  return render(
    <NextIntlClientProvider locale={locale} messages={{ discovery: locale === 'ar' ? ar : en }} timeZone="Asia/Riyadh">
      {ui}
    </NextIntlClientProvider>,
  );
}
