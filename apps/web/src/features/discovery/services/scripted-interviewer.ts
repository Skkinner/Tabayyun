import type { ErrorCode, Locale } from '@/contracts/common';
import type { InterviewMessage, ProblemStatement } from '@/contracts/discovery';
import {
  FIELD_LABELS,
  LIST_FIELDS,
  OPTIONAL_FIELDS,
  PANEL_ORDER,
  REQUIRED_FIELDS,
  emptyFields,
  fieldsOf,
  isFilled,
  missingFields,
  missingForApproval,
  type FieldValues,
} from '../lib/problem-fields';
import { DEMO_PROJECTS, SCRIPT, type ScriptQuestion } from '../mocks';
import type {
  FieldName,
  InterviewProgress,
  InterviewRequest,
  InterviewState,
  InterviewTurnResult,
  ProblemPatch,
  ProblemVersion,
  ProjectContext,
} from '../types';
import { readJson, writeJson } from './storage';

const ARABIC_DIACRITICS = 'ًٌٍَُِّْـ';

export class EngineError extends Error {
  code: ErrorCode;
  details?: Record<string, unknown>;

  constructor(code: ErrorCode, message: string, details?: Record<string, unknown>) {
    super(message);
    this.name = 'EngineError';
    this.code = code;
    this.details = details;
  }
}
const AI_TASK_VALUES = ['forecasting', 'classification', 'regression', 'clustering', 'rule_based', 'automation', 'unknown'];

interface FieldUpdate {
  field: FieldName;
  value: string;
  quote: string;
}

interface Turn {
  reply: string;
  kind: 'question' | 'clarification';
  answerWasVague: boolean;
  updates: FieldUpdate[];
  suggestedAnswers: string[];
  questionKey: string | null;
}

interface Summary {
  reply: string;
  summary: string;
  assumptions: string[];
  initialRecommendation: string;
  potentialAiTask: string;
}

interface StoredRow {
  message: InterviewMessage;
  questionKey: string | null;
}

interface StoredProblem {
  data: ProblemStatement;
  updatedAt: string;
}

export interface MockInterviewRecord {
  rows: StoredRow[];
  problems: StoredProblem[];
  userTurns: number;
  finished: boolean;
  locale: Locale;
  project: ProjectContext;
}

export function normalize(text: string): string {
  let clean = '';
  for (let letter of text.toLowerCase()) {
    if (ARABIC_DIACRITICS.includes(letter)) continue;
    if ('أإآ'.includes(letter)) letter = 'ا';
    if (letter === 'ة') letter = 'ه';
    if (letter === 'ى') letter = 'ي';
    clean += /[\p{L}\p{N}]/u.test(letter) || /\s/.test(letter) ? letter : ' ';
  }
  return clean.split(/\s+/).filter(Boolean).join(' ');
}

export function hasArabic(text: string): boolean {
  return /[؀-ۿ]/.test(text);
}

export function quoteIsFromUser(quote: string, userText: string): boolean {
  const quoteClean = normalize(quote);
  const userClean = normalize(userText);
  if (quoteClean === '') return false;
  if (userClean.includes(quoteClean)) return true;
  const userWords = userClean.split(' ');
  const quoteWords = quoteClean.split(' ');
  const found = quoteWords.filter((word) => userWords.includes(word)).length;
  return found / quoteWords.length >= 0.7;
}

export function maskPersonalData(text: string): string {
  return text
    .replace(/[\w.+-]+@[\w-]+\.[\w.]+/g, '[EMAIL]')
    .replace(/(\+?966|0)5\d{8}/g, '[PHONE]')
    .replace(/\b[12]\d{9}\b/g, '[NATIONAL_ID]');
}

export function applyUpdates(fields: FieldValues, updates: FieldUpdate[], userText: string): { applied: FieldName[]; rejected: FieldUpdate[] } {
  const applied: FieldName[] = [];
  const rejected: FieldUpdate[] = [];
  for (const update of updates) {
    const name = update.field;
    const value = update.value.trim();
    if (value === '') continue;
    if (name === 'potentialAiTask') {
      if (AI_TASK_VALUES.includes(value)) {
        fields[name] = value;
        applied.push(name);
      } else {
        rejected.push(update);
      }
      continue;
    }
    if (!quoteIsFromUser(update.quote, userText)) {
      rejected.push(update);
      continue;
    }
    if (LIST_FIELDS.includes(name)) {
      const current = Array.isArray(fields[name]) ? [...(fields[name] as string[])] : [];
      if (!current.includes(value)) current.push(value);
      fields[name] = current;
    } else {
      fields[name] = value;
    }
    if (!applied.includes(name)) applied.push(name);
  }
  return { applied, rejected };
}

export function missingLabels(fields: FieldValues, locale: Locale): string[] {
  return missingFields(fields).map((name) => FIELD_LABELS[name][locale]);
}

function hasMarker(text: string, marker: string): boolean {
  return (' ' + normalize(text) + ' ').includes(' ' + marker + ' ');
}

export const VAGUE_WORD_LIMIT = 12;

export function isVague(text: string): boolean {
  const words = normalize(text).split(' ').filter(Boolean).length;
  if (words < 3) return true;
  if (words >= VAGUE_WORD_LIMIT) return false;
  return SCRIPT.vagueMarkers.some((marker) => hasMarker(text, marker));
}

export function detectAiTask(text: string): string {
  for (const rule of SCRIPT.aiTaskKeywords) {
    for (const word of rule.words) {
      if (hasMarker(text, word)) return rule.task;
    }
  }
  return 'unknown';
}

function cleanPiece(text: string): string {
  return text.replace(/^[\s.?!؟؛]+|[\s.?!؟؛]+$/g, '');
}

export function splitSentences(text: string): string[] {
  let marked = text.trim();
  for (const mark of ['. ', '? ', '! ', '؟ ', '؛ ', '\n']) marked = marked.split(mark).join('|');
  return marked.split('|').map(cleanPiece).filter((part) => part !== '');
}

export function splitItems(text: string): string[] {
  let marked = text;
  for (const mark of [', and ', ' and ', '،', ',', '؛', ';']) marked = marked.split(mark).join('|');
  return marked.split('|').map(cleanPiece).filter((item) => item !== '');
}

function updatesForField(name: FieldName, text: string): FieldUpdate[] {
  if (LIST_FIELDS.includes(name)) return splitItems(text).map((item) => ({ field: name, value: item, quote: item }));
  return [{ field: name, value: text, quote: text }];
}

function extract(question: ScriptQuestion, answer: string): FieldUpdate[] {
  const sentences = splitSentences(answer);
  if (sentences.length === 0) return [];
  const names = question.fields.filter((name) => name !== 'potentialAiTask');
  let updates: FieldUpdate[] = [];
  if (names.length === 1) {
    updates = updatesForField(names[0], sentences.join('. '));
  } else if (names.length === 2) {
    const first = sentences[0];
    const rest = sentences.slice(1).join('. ') || first;
    updates = [...updatesForField(names[0], first), ...updatesForField(names[1], rest)];
  }
  if (question.fields.includes('potentialAiTask')) {
    const task = detectAiTask(answer);
    if (task !== 'unknown') updates.push({ field: 'potentialAiTask', value: task, quote: answer });
  }
  return updates;
}

function findQuestion(key: string | null): ScriptQuestion | null {
  return SCRIPT.questions.find((question) => question.key === key) ?? null;
}

export function nextQuestion(askedKeys: string[], fields: FieldValues): ScriptQuestion | null {
  for (const question of SCRIPT.questions) {
    if (askedKeys.includes(question.key)) continue;
    if (question.fields.some((name) => !isFilled(fields, name))) return question;
  }
  return null;
}

function suggestionsFor(question: ScriptQuestion | null, demo: 'A' | 'C' | undefined, locale: Locale): string[] {
  if (!question || !demo) return [];
  const demoSuggestions = question.suggestions[demo];
  return demoSuggestions ? [...demoSuggestions[locale]] : [];
}

function copyFields(fields: FieldValues): FieldValues {
  const result = { ...fields };
  for (const name of PANEL_ORDER) {
    const value = fields[name];
    if (Array.isArray(value)) result[name] = [...value];
  }
  return result;
}

function scriptedTurn(
  action: 'start' | 'answer',
  text: string,
  fields: FieldValues,
  askedKeys: string[],
  lastQuestionKey: string | null,
  previousWasClarification: boolean,
  locale: Locale,
  demo: 'A' | 'C' | undefined,
): Turn {
  if (action === 'start') {
    const question = nextQuestion(askedKeys, fields);
    return {
      reply: question ? question[locale] : '',
      kind: 'question',
      answerWasVague: false,
      updates: [],
      suggestedAnswers: suggestionsFor(question, demo, locale),
      questionKey: question ? question.key : null,
    };
  }
  const asked = findQuestion(lastQuestionKey);
  if (isVague(text) && !previousWasClarification) {
    return {
      reply: SCRIPT.clarification[locale],
      kind: 'clarification',
      answerWasVague: true,
      updates: [],
      suggestedAnswers: suggestionsFor(asked, demo, locale),
      questionKey: lastQuestionKey,
    };
  }
  const updates = asked && !isVague(text) ? extract(asked, text) : [];
  const preview = copyFields(fields);
  applyUpdates(preview, updates, text);
  const doneKeys = [...askedKeys];
  if (lastQuestionKey && !doneKeys.includes(lastQuestionKey)) doneKeys.push(lastQuestionKey);
  const question = nextQuestion(doneKeys, preview);
  return {
    reply: question ? question[locale] : '',
    kind: 'question',
    answerWasVague: isVague(text),
    updates,
    suggestedAnswers: suggestionsFor(question, demo, locale),
    questionKey: question ? question.key : null,
  };
}

function scriptedSummary(fields: FieldValues, locale: Locale): Summary {
  const parts: string[] = [];
  for (const name of ['businessObjective', 'decisionToImprove', 'targetVariable'] as FieldName[]) {
    const value = fields[name];
    if (typeof value === 'string' && value) parts.push(`${FIELD_LABELS[name][locale]}: ${value}.`);
  }
  const task = (fields.potentialAiTask as string) || 'unknown';
  const text = parts.join(' ');
  let reply = SCRIPT.summaryReply[locale].replace('{summary}', text);
  const missing = missingLabels(fields, locale);
  if (missing.length > 0) {
    reply = reply + ' ' + SCRIPT.missingReply[locale].replace('{missing}', missing.join(locale === 'ar' ? '، ' : ', '));
  }
  return {
    reply,
    summary: text,
    assumptions: [...SCRIPT.assumptions[locale]],
    initialRecommendation: SCRIPT.recommendations[task][locale],
    potentialAiTask: task,
  };
}

function randomId(prefix: string): string {
  return prefix + Math.random().toString(16).slice(2, 12);
}

function nowIso(): string {
  return new Date().toISOString();
}

function storageKey(projectId: string): string {
  return `talia-discovery:interview:${projectId}`;
}

export function loadRecord(projectId: string): MockInterviewRecord {
  return readJson<MockInterviewRecord>(storageKey(projectId), {
    rows: [],
    problems: [],
    userTurns: 0,
    finished: false,
    locale: 'en',
    project: { id: projectId },
  });
}

function saveRecord(projectId: string, record: MockInterviewRecord): void {
  writeJson(storageKey(projectId), record);
}

function latestProblem(record: MockInterviewRecord): ProblemStatement | null {
  return record.problems.length ? record.problems[record.problems.length - 1].data : null;
}

function currentFields(record: MockInterviewRecord): FieldValues {
  const latest = latestProblem(record);
  return latest ? fieldsOf(latest) : emptyFields();
}

function progressFor(fields: FieldValues, userTurns: number): InterviewProgress {
  const missing = missingFields(fields);
  return {
    filled: REQUIRED_FIELDS.length - missing.length,
    required: REQUIRED_FIELDS.length,
    missing,
    userTurns,
    maxTurns: SCRIPT.maxTurns,
  };
}

function storeProblem(record: MockInterviewRecord, problem: ProblemStatement): ProblemStatement {
  const index = record.problems.findIndex((item) => item.data.version === problem.version);
  const stored = { data: problem, updatedAt: nowIso() };
  if (index >= 0) record.problems[index] = stored;
  else record.problems.push(stored);
  return problem;
}

function saveFromInterview(record: MockInterviewRecord, projectId: string, fields: FieldValues, summary: Summary | null, locale: Locale): ProblemStatement {
  const latest = latestProblem(record);
  const content: Record<string, unknown> = {};
  for (const name of PANEL_ORDER) content[name] = fields[name] ?? null;
  content.missingInformation = missingLabels(fields, locale);
  if (summary) {
    content.summary = summary.summary;
    content.assumptions = summary.assumptions;
    content.initialRecommendation = summary.initialRecommendation;
  }
  if (!latest) {
    const created = {
      id: randomId('prob_'),
      projectId,
      version: 1,
      summary: '',
      assumptions: [],
      initialRecommendation: '',
      status: 'draft',
      approvedAt: null,
      origin: 'simulated',
      ...content,
    } as unknown as ProblemStatement;
    return storeProblem(record, created);
  }
  const before = latest as unknown as Record<string, unknown>;
  const changed = Object.keys(content).some((key) => JSON.stringify(before[key] ?? null) !== JSON.stringify(content[key] ?? null));
  if (!changed) return latest;
  const next = { ...latest, ...content, origin: 'simulated' } as unknown as ProblemStatement;
  if (latest.status === 'approved') {
    next.version = latest.version + 1;
    next.status = 'needs_review';
    next.approvedAt = undefined;
  }
  return storeProblem(record, next);
}

function newMessage(
  projectId: string,
  role: InterviewMessage['role'],
  kind: InterviewMessage['kind'],
  text: string,
  origin: InterviewMessage['origin'],
  suggestions?: string[],
  fieldsUpdated?: FieldName[],
): InterviewMessage {
  return {
    id: randomId('msg_'),
    projectId,
    role,
    kind,
    text,
    suggestedAnswers: suggestions,
    fieldsUpdated,
    createdAt: nowIso(),
    origin,
  };
}

function detectLanguage(text: string, fallback: Locale): Locale {
  if (hasArabic(text)) return 'ar';
  if (/[a-zA-Z]/.test(text)) return 'en';
  return fallback;
}

function projectText(project: ProjectContext): string {
  return [project.initialProblem, project.desiredOutcome, project.notes].filter(Boolean).join(' ');
}

export function mockGetInterview(projectId: string): InterviewState {
  const record = loadRecord(projectId);
  return {
    messages: record.rows.map((row) => row.message),
    problem: latestProblem(record),
    progress: progressFor(currentFields(record), record.userTurns),
    finished: record.finished,
  };
}

export function mockSendInterview(projectId: string, request: InterviewRequest): InterviewTurnResult {
  const record = loadRecord(projectId);
  const demoProject = DEMO_PROJECTS.find((project) => project.id === projectId);
  const project: ProjectContext = request.project
    ? { ...request.project, id: projectId }
    : record.project?.demo || record.project?.initialProblem
      ? record.project
      : demoProject
        ? { ...demoProject }
        : { id: projectId };
  record.project = project;

  const history: { role: string; text: string }[] = [];
  const askedKeys: string[] = [];
  let lastAgent: StoredRow | null = null;
  for (const row of record.rows) {
    history.push({ role: row.message.role, text: row.message.text });
    if (row.message.role === 'agent') {
      lastAgent = row;
    } else if (lastAgent && lastAgent.questionKey && !askedKeys.includes(lastAgent.questionKey)) {
      askedKeys.push(lastAgent.questionKey);
    }
  }
  const storedLocale = record.rows.length ? record.locale : request.locale;
  let fields = currentFields(record);
  const text = (request.text ?? '').trim();

  if (request.action === 'start' && lastAgent) {
    return {
      reply: lastAgent.message,
      problem: latestProblem(record) as ProblemStatement,
      userMessage: null,
      progress: progressFor(fields, record.userTurns),
      finished: record.finished,
    };
  }
  if (request.action === 'answer' && text === '') throw new EngineError('VALIDATION', 'The answer is empty.');
  if (request.action === 'finish' && !lastAgent) throw new EngineError('VALIDATION', 'The interview has not started yet.');

  let userTurns = record.userTurns;
  let locale: Locale = request.locale;
  if (request.action === 'answer') {
    userTurns += 1;
    locale = detectLanguage(text, storedLocale);
  } else if (request.action === 'finish') {
    locale = storedLocale;
  }

  const requiredCompleteBefore = missingFields(fields).length === 0;
  const lastQuestionKey = lastAgent ? lastAgent.questionKey : null;
  const previousWasClarification = Boolean(lastAgent && lastAgent.message.kind === 'clarification');
  let applied: FieldName[] = [];
  let reply: { kind: InterviewMessage['kind']; text: string; suggestedAnswers: string[]; questionKey: string | null };
  let summary: Summary | null = null;

  const summarize = () => {
    summary = scriptedSummary(fields, locale);
    if ((!fields.potentialAiTask || fields.potentialAiTask === 'unknown') && summary.potentialAiTask !== 'unknown') {
      fields.potentialAiTask = summary.potentialAiTask;
      applied.push('potentialAiTask');
    }
    return { kind: 'summary' as const, text: summary.reply, suggestedAnswers: [], questionKey: null };
  };

  if (request.action === 'finish') {
    reply = summarize();
  } else {
    const turn = scriptedTurn(request.action, text, fields, askedKeys, lastQuestionKey, previousWasClarification, locale, project.demo);
    const userText = maskPersonalData([projectText(project), ...history.filter((item) => item.role === 'user').map((item) => item.text), request.action === 'answer' ? text : ''].join(' '));
    fields = copyFields(fields);
    applied = applyUpdates(fields, turn.updates, userText).applied;
    const missing = missingFields(fields);
    const fallbackQuestion = nextQuestion(lastQuestionKey ? [...askedKeys, lastQuestionKey] : askedKeys, fields);
    const vague = turn.answerWasVague || (request.action === 'answer' && isVague(text));
    const hasQuestion = turn.kind === 'question' && turn.reply.trim() !== '';
    const optionalMissing = OPTIONAL_FIELDS.some((name) => !isFilled(fields, name));
    let route: 'ask' | 'clarify' | 'summarize' = 'ask';
    if (request.action === 'answer' && vague && !previousWasClarification) route = 'clarify';
    else if (userTurns >= SCRIPT.maxTurns) route = 'summarize';
    else if (!hasQuestion && !fallbackQuestion) route = 'summarize';
    else if (missing.length === 0 && (requiredCompleteBefore || !optionalMissing)) route = 'summarize';

    if (route === 'clarify') {
      reply = {
        kind: 'clarification',
        text: turn.kind === 'clarification' && turn.reply.trim() ? turn.reply : SCRIPT.clarification[locale],
        suggestedAnswers: turn.suggestedAnswers.slice(0, 3),
        questionKey: lastQuestionKey,
      };
    } else if (route === 'summarize') {
      reply = summarize();
    } else if (hasQuestion) {
      reply = { kind: 'question', text: turn.reply.trim(), suggestedAnswers: turn.suggestedAnswers.slice(0, 3), questionKey: turn.questionKey };
    } else {
      const fallback = fallbackQuestion as ScriptQuestion;
      reply = { kind: 'question', text: fallback[locale], suggestedAnswers: suggestionsFor(fallback, project.demo, locale).slice(0, 3), questionKey: fallback.key };
    }
  }

  let userMessage: InterviewMessage | null = null;
  if (request.action === 'answer') {
    userMessage = newMessage(projectId, 'user', 'answer', text, 'user');
    record.rows.push({ message: userMessage, questionKey: null });
  }
  const replyMessage = newMessage(projectId, 'agent', reply.kind, reply.text, 'simulated', reply.suggestedAnswers, applied);
  record.rows.push({ message: replyMessage, questionKey: reply.questionKey });
  let finished = reply.kind === 'summary';
  if (!finished && record.finished && request.action !== 'answer') finished = true;
  const problem = saveFromInterview(record, projectId, fields, summary, locale);
  record.userTurns = userTurns;
  record.finished = finished;
  record.locale = locale;
  saveRecord(projectId, record);
  return { reply: replyMessage, problem, userMessage, progress: progressFor(fields, userTurns), finished };
}

export function mockGetProblem(projectId: string): ProblemStatement {
  const latest = latestProblem(loadRecord(projectId));
  if (!latest) throw new EngineError('NOT_FOUND', 'No problem statement exists for this project yet.');
  return latest;
}

export function mockUpdateProblem(projectId: string, patch: ProblemPatch): ProblemStatement {
  const record = loadRecord(projectId);
  const latest = latestProblem(record);
  if (!latest) throw new EngineError('NOT_FOUND', 'No problem statement exists for this project yet.');
  if (patch.version !== undefined && patch.version !== latest.version) {
    throw new EngineError('VALIDATION', `This problem statement changed since you opened it. Reload to see version ${latest.version}.`, {
      conflict: true,
      latestVersion: latest.version,
    });
  }
  const changes: Record<string, unknown> = { ...patch };
  delete changes.version;
  const merged = { ...latest, ...changes } as ProblemStatement;
  const keys = [...PANEL_ORDER, 'summary', 'assumptions', 'missingInformation', 'initialRecommendation'] as (keyof ProblemStatement)[];
  const changed = keys.some((key) => JSON.stringify(latest[key] ?? null) !== JSON.stringify(merged[key] ?? null));
  if (!changed) return latest;
  const next = { ...merged, origin: 'user' } as ProblemStatement;
  if (latest.status === 'approved') {
    next.version = latest.version + 1;
    next.status = 'needs_review';
    next.approvedAt = undefined;
  }
  storeProblem(record, next);
  saveRecord(projectId, record);
  return next;
}

export function mockApproveProblem(projectId: string): ProblemStatement {
  const record = loadRecord(projectId);
  const latest = latestProblem(record);
  if (!latest) throw new EngineError('NOT_FOUND', 'No problem statement exists for this project yet.');
  if (latest.status === 'approved') return latest;
  const missing = missingForApproval(latest);
  if (missing.length > 0) {
    throw new EngineError('VALIDATION', `Fill the mandatory fields before approving: ${missing.join(', ')}.`, { missing });
  }
  const approved = { ...latest, status: 'approved', approvedAt: nowIso() } as ProblemStatement;
  storeProblem(record, approved);
  saveRecord(projectId, record);
  return approved;
}

export function mockProblemVersions(projectId: string): ProblemVersion[] {
  return loadRecord(projectId).problems.map((item) => ({
    version: item.data.version,
    status: item.data.status,
    approvedAt: item.data.approvedAt ?? null,
    updatedAt: item.updatedAt,
    origin: item.data.origin,
  }));
}
