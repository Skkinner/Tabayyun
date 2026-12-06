'use client';

import { useLocale } from 'next-intl';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { Locale } from '@/contracts/common';
import type { DiagnosticReport } from '@/contracts/feasibility';
import type { Project } from '@/contracts/project';
import { afterReportApproved, afterReportWritten } from '../lib/project-stages';
import { discoveryDataSource, getDiscoveryService } from '../services/discovery.service';
import { getProjectRepository } from '../services/project-repository';
import type { ReportEvidence } from '../types';
import type { DiscoveryFailure } from './errors';

export type ReportStatus = 'loading' | 'ready' | 'needsReport' | 'needsApproval' | 'needsFeasibility' | 'error';
export type ReportAction = 'generate' | 'approve';

async function updateStage(projectId: string, change: (project: Project) => Partial<Project>) {
  try {
    const repository = getProjectRepository();
    const project = await repository.get(projectId);
    if (!project) return;
    await repository.update(projectId, change(project));
  } catch {
    return;
  }
}

function statusFor(error: DiscoveryFailure): ReportStatus {
  const details = error.details ?? {};
  if (details.needsApproval) return 'needsApproval';
  if (details.needsFeasibility) return 'needsFeasibility';
  if (details.needsReport) return 'needsReport';
  return 'error';
}

export function useReport(projectId: string) {
  const service = useMemo(() => getDiscoveryService(), []);
  const mode = useMemo(() => discoveryDataSource(), []);
  const uiLocale = useLocale() as Locale;
  const [language, setLanguage] = useState<Locale>(uiLocale);
  const [data, setData] = useState<DiagnosticReport | null>(null);
  const [evidence, setEvidence] = useState<ReportEvidence | null>(null);
  const [status, setStatus] = useState<ReportStatus>('loading');
  const [error, setError] = useState<DiscoveryFailure | null>(null);
  const [pending, setPending] = useState<ReportAction | null>(null);
  const [actionError, setActionError] = useState<DiscoveryFailure | null>(null);
  const [lastAction, setLastAction] = useState<ReportAction | null>(null);
  const active = useRef(true);
  const latest = useRef(0);

  useEffect(() => {
    active.current = true;
    return () => {
      active.current = false;
    };
  }, []);

  const load = useCallback(async () => {
    const call = latest.current + 1;
    latest.current = call;
    setStatus('loading');
    const [report, proof] = await Promise.all([
      service.getReport(projectId, language),
      service.getReportEvidence(projectId, language),
    ]);
    if (!active.current || latest.current !== call) return;
    if (!report.ok) {
      setError(report.error);
      setStatus(statusFor(report.error));
      return;
    }
    if (!proof.ok) {
      setError(proof.error);
      setStatus('error');
      return;
    }
    setError(null);
    setData(report.data);
    setEvidence(proof.data);
    setStatus('ready');
  }, [service, projectId, language]);

  useEffect(() => {
    load();
  }, [load]);

  const run = useCallback(
    async (action: ReportAction) => {
      setPending(action);
      setLastAction(action);
      setActionError(null);
      const response =
        action === 'generate'
          ? await service.generateReport(projectId, language)
          : await service.approveReport(projectId, language);
      if (!active.current) return;
      setPending(null);
      if (!response.ok) {
        const next = statusFor(response.error);
        if (next === 'error' || next === 'needsReport') setActionError(response.error);
        else {
          setError(response.error);
          setStatus(next);
        }
        return;
      }
      await updateStage(projectId, action === 'generate' ? afterReportWritten : afterReportApproved);
      await load();
    },
    [service, projectId, language, load],
  );

  return {
    data,
    evidence,
    status,
    error,
    mode,
    language,
    pending,
    actionError,
    lastAction,
    actions: {
      reload: load,
      setLanguage,
      generate: () => run('generate'),
      approve: () => run('approve'),
      retry: () => (lastAction ? run(lastAction) : load()),
    },
  };
}
