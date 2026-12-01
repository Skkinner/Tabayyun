import { screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { FeasibilityPreview } from '../components/feasibility/FeasibilityPreview';
import { renderWithIntl } from './render';

describe('Feasibility page skeleton (2.1.2)', () => {
  it('renders the Go fixture for Demo A with a note on every criterion', async () => {
    renderWithIntl(<FeasibilityPreview projectId="proj_demo_a" />);
    expect(await screen.findByText('Go')).toBeInTheDocument();
    expect(screen.getAllByRole('listitem')).toHaveLength(6);
    expect(screen.getByText('Simulated')).toBeInTheDocument();
  });

  it('renders the No-Go fixture for Demo C in Arabic', async () => {
    renderWithIntl(<FeasibilityPreview projectId="proj_demo_c" />, 'ar');
    expect(await screen.findByText('لا نمضي')).toBeInTheDocument();
  });
});
