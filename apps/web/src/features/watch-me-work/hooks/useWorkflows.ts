'use client';
/**
 * useWorkflows — list, filter and create workflows (WBS 4.2.1). Owner: Member 4.
 * Returns { data, status, error, origin, actions } so components stay presentational.
 */
import { useCallback, useEffect, useRef, useState } from 'react';
import type { ErrorCode } from '@/contracts/common';
import type { Workflow } from '@/contracts/watch-me-work';
import { getWmwService, type NewWorkflow, type WorkflowStatus } from '../services/wmw.service';

export type LoadStatus = 'loading' | 'empty' | 'success' | 'error';

export interface UseWorkflows {
  data: Workflow[];
  status: LoadStatus;
  error: { code: ErrorCode; message: string } | null;
  origin: 'simulated' | 'computed' | 'user' | 'ai' | null;
  filter: WorkflowStatus | 'all';
  setFilter(f: WorkflowStatus | 'all'): void;
  refresh(): Promise<void>;
  create(input: NewWorkflow): Promise<{ ok: true; workflow: Workflow } | { ok: false; code: ErrorCode; message: string }>;
}

export function useWorkflows(initialFilter: WorkflowStatus | 'all' = 'all'): UseWorkflows {
  const [data, setData] = useState<Workflow[]>([]);
  const [status, setStatus] = useState<LoadStatus>('loading');
  const [error, setError] = useState<UseWorkflows['error']>(null);
  const [origin, setOrigin] = useState<UseWorkflows['origin']>(null);
  const [filter, setFilter] = useState<WorkflowStatus | 'all'>(initialFilter);
  const seq = useRef(0);

  const refresh = useCallback(async () => {
    const mine = ++seq.current;
    setStatus('loading');
    setError(null);
    const svc = await getWmwService();
    const res = await svc.listWorkflows(filter === 'all' ? undefined : filter);
    if (mine !== seq.current) return; // a newer request superseded this one
    if (res.ok) {
      setData(res.data);
      setOrigin(res.origin);
      setStatus(res.data.length ? 'success' : 'empty');
    } else {
      setError({ code: res.error.code, message: res.error.message });
      setStatus('error');
    }
  }, [filter]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const create = useCallback<UseWorkflows['create']>(async (input) => {
    const svc = await getWmwService();
    const res = await svc.createWorkflow(input);
    if (!res.ok) return { ok: false, code: res.error.code, message: res.error.message };
    setData((d) => [res.data, ...d]);
    return { ok: true, workflow: res.data };
  }, []);

  return { data, status, error, origin, filter, setFilter, refresh, create };
}
