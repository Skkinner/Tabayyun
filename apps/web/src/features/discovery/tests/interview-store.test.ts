import './reset-storage';
import { beforeEach, describe, expect, it } from 'vitest';
import type { InterviewMessage, ProblemStatement } from '@/contracts/discovery';
import { PROBLEMS } from '../mocks';
import { useInterviewStore } from '../store/interview.store';

function message(id: string, role: 'agent' | 'user', fieldsUpdated?: InterviewMessage['fieldsUpdated']): InterviewMessage {
  return { id, projectId: 'p1', role, kind: role === 'user' ? 'answer' : 'question', text: id, createdAt: '', origin: 'simulated', fieldsUpdated };
}

const progress = { filled: 1, required: 10, missing: [], userTurns: 1, maxTurns: 8 };

describe('interview store', () => {
  beforeEach(() => useInterviewStore.getState().reset('p1'));

  it('replaces the pending answer with the saved one and highlights updated fields', () => {
    const store = useInterviewStore.getState();
    store.addPending(message('pending_1', 'user'));
    store.applyTurn('pending_1', [message('m1', 'user'), message('m2', 'agent', ['decisionMaker'])], PROBLEMS.A as ProblemStatement, progress, false);
    const state = useInterviewStore.getState();
    expect(state.messages.map((item) => item.id)).toEqual(['m1', 'm2']);
    expect(state.highlighted).toEqual(['decisionMaker']);
    expect(state.problem?.id).toBe(PROBLEMS.A.id);
  });

  it('removes a pending answer after a failure', () => {
    const store = useInterviewStore.getState();
    store.addPending(message('pending_2', 'user'));
    store.removePending('pending_2');
    expect(useInterviewStore.getState().messages).toEqual([]);
  });

  it('resets everything when the project changes', () => {
    const store = useInterviewStore.getState();
    store.addPending(message('x', 'user'));
    store.reset('p2');
    expect(useInterviewStore.getState()).toMatchObject({ projectId: 'p2', messages: [], problem: null, finished: false });
  });
});
