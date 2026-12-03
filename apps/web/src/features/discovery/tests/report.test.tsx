import './reset-storage';
import { screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ReportPreview } from '../components/report/ReportPreview';
import { renderWithIntl } from './render';

describe('Report page skeleton (2.1.2)', () => {
  it('renders all 11 sections of the English fixture', async () => {
    renderWithIntl(<ReportPreview projectId="proj_demo_a" />);
    expect(await screen.findByRole('heading', { name: 'Executive summary' })).toBeInTheDocument();
    expect(screen.getAllByRole('heading', { level: 2 })).toHaveLength(11);
  });

  it('renders the Arabic report right to left', async () => {
    renderWithIntl(<ReportPreview projectId="proj_demo_a" />, 'ar');
    const heading = await screen.findByRole('heading', { name: 'الملخص التنفيذي' });
    expect(heading.closest('article')).toHaveAttribute('dir', 'rtl');
  });
});
