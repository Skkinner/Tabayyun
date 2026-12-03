import './reset-storage';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { NewProjectForm } from '../components/new-project/NewProjectForm';
import { NewProjectScreen } from '../components/new-project/NewProjectScreen';
import { memoryProjectRepository } from '../services/project-repository';
import { renderWithIntl } from './render';

const push = vi.fn();
vi.mock('next/navigation', () => ({ useRouter: () => ({ push, refresh: vi.fn() }) }));

describe('NewProjectForm', () => {
  beforeEach(() => push.mockReset());

  it('shows required-field errors in English and does not submit', async () => {
    const onSubmit = vi.fn();
    renderWithIntl(<NewProjectForm onSubmit={onSubmit} submitting={false} failed={false} />);
    await userEvent.click(screen.getByRole('button', { name: 'Begin discovery' }));
    expect(screen.getByText('Project name is required.')).toBeInTheDocument();
    expect(screen.getByText('Organization is required.')).toBeInTheDocument();
    expect(screen.getByText('Choose an industry.')).toBeInTheDocument();
    expect(screen.getByText('Describe the problem in at least 20 characters.')).toBeInTheDocument();
    expect(screen.getByLabelText(/Project name/)).toHaveAttribute('aria-invalid', 'true');
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it('shows errors in Arabic', async () => {
    renderWithIntl(<NewProjectForm onSubmit={vi.fn()} submitting={false} failed={false} />, 'ar');
    await userEvent.click(screen.getByRole('button', { name: 'ابدأ الاكتشاف' }));
    expect(screen.getByText('اسم المشروع مطلوب.')).toBeInTheDocument();
  });

  it('sends the values and the chosen demo through the callback', async () => {
    const onSubmit = vi.fn();
    renderWithIntl(<NewProjectForm onSubmit={onSubmit} submitting={false} failed={false} />);
    await userEvent.click(screen.getByRole('button', { name: 'Demo C · permits' }));
    expect(screen.getByLabelText(/Project name/)).toHaveValue('Building permit delays');
    await userEvent.click(screen.getByRole('button', { name: 'Begin discovery' }));
    expect(onSubmit).toHaveBeenCalledWith(expect.objectContaining({ name: 'Building permit delays', industry: 'government' }), 'C');
  });

  it('shows the failure message from the parent', () => {
    renderWithIntl(<NewProjectForm onSubmit={vi.fn()} submitting={false} failed={true} />);
    expect(screen.getByRole('alert')).toHaveTextContent('The project could not be created');
  });
});

describe('NewProjectScreen', () => {
  beforeEach(() => push.mockReset());

  it('creates an interviewing project from Arabic input and opens the interview', async () => {
    renderWithIntl(<NewProjectScreen />, 'ar');
    await userEvent.type(screen.getByLabelText(/اسم المشروع/), 'مشروع الطوارئ');
    await userEvent.type(screen.getByLabelText(/الجهة/), 'تجمع مكة الصحي');
    await userEvent.selectOptions(screen.getByLabelText(/القطاع/), 'healthcare');
    await userEvent.type(screen.getByLabelText(/المشكلة الأولية/), 'نريد لوحة متابعة لإدارة أقسام الطوارئ خلال الحج');
    await userEvent.type(screen.getByLabelText(/النتيجة المرغوبة/), 'تقليل الازدحام');
    await userEvent.click(screen.getByRole('button', { name: 'ابدأ الاكتشاف' }));
    await waitFor(() => expect(push).toHaveBeenCalledTimes(1));
    const target = push.mock.calls[0][0] as string;
    expect(target).toMatch(/^\/projects\/proj_[a-f0-9]+\/interview$/);
    const project = await memoryProjectRepository.get(target.split('/')[2]);
    expect(project?.status).toBe('interviewing');
    expect(project?.stages.interview).toBe('in_progress');
    expect(project?.name).toBe('مشروع الطوارئ');
  });

  it('tags a prefilled project with its demo', async () => {
    renderWithIntl(<NewProjectScreen />);
    await userEvent.click(screen.getByRole('button', { name: 'Demo A · Hajj ER' }));
    await userEvent.click(screen.getByRole('button', { name: 'Begin discovery' }));
    await waitFor(() => expect(push).toHaveBeenCalled());
    const id = (push.mock.calls[0][0] as string).split('/')[2];
    expect((await memoryProjectRepository.get(id))?.demo).toBe('A');
  });
});
