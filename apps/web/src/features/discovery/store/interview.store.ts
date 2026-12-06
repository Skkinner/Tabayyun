import { create } from 'zustand';
import type { InterviewMessage, ProblemStatement } from '@/contracts/discovery';
import type { FieldName, InterviewProgress } from '../types';

interface InterviewSession {
  projectId: string | null;
  messages: InterviewMessage[];
  problem: ProblemStatement | null;
  progress: InterviewProgress | null;
  finished: boolean;
  highlighted: FieldName[];
}

interface InterviewActions {
  reset: (projectId: string) => void;
  load: (session: Pick<InterviewSession, 'messages' | 'problem' | 'progress' | 'finished'>) => void;
  addPending: (message: InterviewMessage) => void;
  removePending: (messageId: string) => void;
  applyTurn: (pendingId: string | null, added: InterviewMessage[], problem: ProblemStatement, progress: InterviewProgress, finished: boolean) => void;
  clearHighlight: () => void;
}

const EMPTY: Omit<InterviewSession, 'projectId'> = {
  messages: [],
  problem: null,
  progress: null,
  finished: false,
  highlighted: [],
};

export const useInterviewStore = create<InterviewSession & InterviewActions>()((set) => ({
  projectId: null,
  ...EMPTY,
  reset: (projectId) => set({ projectId, ...EMPTY }),
  load: (session) => set({ ...session, highlighted: [] }),
  addPending: (message) => set((state) => ({ messages: [...state.messages, message] })),
  removePending: (messageId) => set((state) => ({ messages: state.messages.filter((message) => message.id !== messageId) })),
  applyTurn: (pendingId, added, problem, progress, finished) =>
    set((state) => {
      const addedIds = added.map((message) => message.id);
      const kept = state.messages.filter((message) => message.id !== pendingId && !addedIds.includes(message.id));
      const reply = added[added.length - 1];
      return { messages: [...kept, ...added], problem, progress, finished, highlighted: reply?.fieldsUpdated ?? [] };
    }),
  clearHighlight: () => set({ highlighted: [] }),
}));
