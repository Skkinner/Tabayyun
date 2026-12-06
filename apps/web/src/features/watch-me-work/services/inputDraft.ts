/**
 * Input studio draft model and rules (WBS 4.3.1). Owner: Member 4.
 *
 * Pure functions only (no React): the studio keeps an InputDraft in state and these helpers
 * add / remove / reorder files, decide whether Analyze is allowed and turn the draft into the
 * multipart `meta` field expected by POST /api/workflows/{id}/inputs (services/inputs.py
 * UploadMeta). Object URLs are created and revoked through the `UrlApi` passed in, so every
 * preview URL is revoked when its file is removed or replaced (acceptance criterion).
 */
import type { ID } from '@/contracts/common';
import type { InputMode, Screenshot, WorkflowInput } from '@/contracts/watch-me-work';
import { MIN_TEXT_CHARS } from './savings';

export const MAX_SCREENSHOTS = 20;
export const MAX_IMAGE_BYTES = 10 * 1024 * 1024;
export const MAX_VIDEO_BYTES = 200 * 1024 * 1024;
export const MAX_SUPPORTING_FILES = 5;
export const MAX_SUPPORTING_BYTES = 10 * 1024 * 1024;
export const IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/webp'] as const;
export const VIDEO_TYPES = ['video/mp4', 'video/webm'] as const;
export const SUPPORTING_KINDS = ['pdf', 'xlsx', 'xls', 'csv', 'docx', 'txt'] as const;
export const MODES: InputMode[] = ['text', 'screenshots', 'video'];
/** Screenshot annotations (WBS 4.8.1): boxes with a note, as fractions of the image. */
export const MAX_ANNOTATIONS = 10;
export const MAX_NOTE_CHARS = 300;
export type Annotation = NonNullable<Screenshot['annotations']>[number];

export type ImageType = (typeof IMAGE_TYPES)[number];
export type VideoType = (typeof VIDEO_TYPES)[number];
export type RejectReason = 'notImage' | 'notVideo' | 'notSupporting' | 'tooLarge' | 'tooMany';
export interface Rejected {
  name: string;
  reason: RejectReason;
}

export interface UrlApi {
  create(file: Blob): string;
  revoke(url: string): void;
}

export const browserUrls: UrlApi = {
  create: (f) => URL.createObjectURL(f),
  revoke: (u) => URL.revokeObjectURL(u),
};

export interface ShotDraft {
  /** Stable React key. */
  key: string;
  /** Set for a screenshot already stored on the server (kept on save). */
  id?: ID;
  file?: File;
  fileName: string;
  mimeType: ImageType;
  sizeBytes: number;
  /** Object URL for a new file; server-side screenshots have no preview yet. */
  previewUrl?: string;
  description: string;
  /** Boxes drawn on the image; a box without a note is not sent. */
  annotations?: Annotation[];
}

export interface VideoDraft {
  file?: File;
  fileName: string;
  mimeType: VideoType;
  sizeBytes: number;
  durationSec: number | null;
  previewUrl?: string;
}

export interface SupportingDraft {
  key: string;
  file?: File;
  name: string;
  sizeBytes: number;
  kind: string;
}

export interface TextDraft {
  description: string;
  tools: string[];
  inputs: string;
  expectedOutput: string;
}

export interface InputDraft {
  modes: InputMode[];
  text: TextDraft;
  screenshots: ShotDraft[];
  overallDescription: string;
  video: VideoDraft | null;
  supporting: SupportingDraft[];
  frequencyPerDay: string;
  manualSecondsPerRun: string;
  privacyAcknowledged: boolean;
}

export const EMPTY_DRAFT: InputDraft = {
  modes: ['text'],
  text: { description: '', tools: [], inputs: '', expectedOutput: '' },
  screenshots: [],
  overallDescription: '',
  video: null,
  supporting: [],
  frequencyPerDay: '',
  manualSecondsPerRun: '',
  privacyAcknowledged: false,
};

let seq = 0;
const nextKey = (p: string) => `${p}-${Date.now().toString(36)}-${(seq++).toString(36)}`;

/** Accepts Western and Arabic-Indic digits; '' or invalid → null. */
export function parsePositive(raw: string): number | null {
  const western = raw.trim().replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660)).replace(/[,٬]/g, '');
  if (!/^\d+(\.\d+)?$/.test(western)) return null;
  const n = Number(western);
  return n > 0 ? n : null;
}

// ------------------------------------------------------------------ file checks

function extOf(name: string): string {
  const i = name.lastIndexOf('.');
  return i >= 0 ? name.slice(i + 1).toLowerCase() : '';
}

/** The browser's type is a hint only; the server sniffs the bytes again. */
export function imageTypeOf(file: File): ImageType | null {
  if ((IMAGE_TYPES as readonly string[]).includes(file.type)) return file.type as ImageType;
  const ext = extOf(file.name);
  if (!file.type && (ext === 'png' || ext === 'webp')) return `image/${ext}` as ImageType;
  if (!file.type && (ext === 'jpg' || ext === 'jpeg')) return 'image/jpeg';
  return null;
}

export function videoTypeOf(file: File): VideoType | null {
  if ((VIDEO_TYPES as readonly string[]).includes(file.type)) return file.type as VideoType;
  const ext = extOf(file.name);
  if (!file.type && (ext === 'mp4' || ext === 'webm')) return `video/${ext}` as VideoType;
  return null;
}

// ------------------------------------------------------------------ screenshots

export function addScreenshots(
  current: ShotDraft[],
  files: File[],
  urls: UrlApi,
): { screenshots: ShotDraft[]; rejected: Rejected[] } {
  const next = [...current];
  const rejected: Rejected[] = [];
  for (const file of files) {
    const type = imageTypeOf(file);
    if (!type) rejected.push({ name: file.name, reason: 'notImage' });
    else if (file.size > MAX_IMAGE_BYTES) rejected.push({ name: file.name, reason: 'tooLarge' });
    else if (next.length >= MAX_SCREENSHOTS) rejected.push({ name: file.name, reason: 'tooMany' });
    else
      next.push({
        key: nextKey('shot'),
        file,
        fileName: file.name,
        mimeType: type,
        sizeBytes: file.size,
        previewUrl: urls.create(file),
        description: '',
      });
  }
  return { screenshots: next, rejected };
}

export function removeScreenshot(current: ShotDraft[], key: string, urls: UrlApi): ShotDraft[] {
  const gone = current.find((s) => s.key === key);
  if (gone?.previewUrl) urls.revoke(gone.previewUrl);
  return current.filter((s) => s.key !== key);
}

export function replaceScreenshot(
  current: ShotDraft[],
  key: string,
  file: File,
  urls: UrlApi,
): { screenshots: ShotDraft[]; rejected: Rejected | null } {
  const type = imageTypeOf(file);
  if (!type) return { screenshots: current, rejected: { name: file.name, reason: 'notImage' } };
  if (file.size > MAX_IMAGE_BYTES) return { screenshots: current, rejected: { name: file.name, reason: 'tooLarge' } };
  return {
    rejected: null,
    screenshots: current.map((s) => {
      if (s.key !== key) return s;
      if (s.previewUrl) urls.revoke(s.previewUrl);
      // A replaced screenshot is a new upload: drop the server id, keep the description. Boxes
      // were drawn on the old image, so they are dropped too.
      return {
        key: s.key,
        file,
        fileName: file.name,
        mimeType: type,
        sizeBytes: file.size,
        previewUrl: urls.create(file),
        description: s.description,
      };
    }),
  };
}

export function moveScreenshot(current: ShotDraft[], key: string, delta: -1 | 1): ShotDraft[] {
  const i = current.findIndex((s) => s.key === key);
  const j = i + delta;
  if (i < 0 || j < 0 || j >= current.length) return current;
  const next = [...current];
  [next[i], next[j]] = [next[j], next[i]];
  return next;
}

// ------------------------------------------------------------------ video and supporting files

export function setVideo(
  current: VideoDraft | null,
  file: File,
  urls: UrlApi,
): { video: VideoDraft | null; rejected: Rejected | null } {
  const type = videoTypeOf(file);
  if (!type) return { video: current, rejected: { name: file.name, reason: 'notVideo' } };
  if (file.size > MAX_VIDEO_BYTES) return { video: current, rejected: { name: file.name, reason: 'tooLarge' } };
  if (current?.previewUrl) urls.revoke(current.previewUrl);
  return {
    rejected: null,
    video: { file, fileName: file.name, mimeType: type, sizeBytes: file.size, durationSec: null, previewUrl: urls.create(file) },
  };
}

export function clearVideo(current: VideoDraft | null, urls: UrlApi): null {
  if (current?.previewUrl) urls.revoke(current.previewUrl);
  return null;
}

export function addSupporting(
  current: SupportingDraft[],
  files: File[],
): { supporting: SupportingDraft[]; rejected: Rejected[] } {
  const next = [...current];
  const rejected: Rejected[] = [];
  for (const file of files) {
    const kind = extOf(file.name);
    if (!(SUPPORTING_KINDS as readonly string[]).includes(kind)) rejected.push({ name: file.name, reason: 'notSupporting' });
    else if (file.size > MAX_SUPPORTING_BYTES) rejected.push({ name: file.name, reason: 'tooLarge' });
    else if (next.length >= MAX_SUPPORTING_FILES) rejected.push({ name: file.name, reason: 'tooMany' });
    else next.push({ key: nextKey('sup'), file, name: file.name, sizeBytes: file.size, kind });
  }
  return { supporting: next, rejected };
}

/** Revoke every preview URL of a draft (studio unmount / after a successful save). */
export function revokeAll(d: InputDraft, urls: UrlApi): void {
  for (const s of d.screenshots) if (s.previewUrl) urls.revoke(s.previewUrl);
  if (d.video?.previewUrl) urls.revoke(d.video.previewUrl);
}

// ------------------------------------------------------------------ rules and summary

export type ModeState = 'off' | 'empty' | 'tooShort' | 'ready';

export function modeState(d: InputDraft, mode: InputMode): ModeState {
  if (!d.modes.includes(mode)) return 'off';
  if (mode === 'text') {
    const n = d.text.description.trim().length;
    if (n === 0) return 'empty';
    return n >= MIN_TEXT_CHARS ? 'ready' : 'tooShort';
  }
  if (mode === 'screenshots') return d.screenshots.length ? 'ready' : 'empty';
  return d.video ? 'ready' : 'empty';
}

export type BlockReason = 'noMode' | 'modeEmpty' | 'textTooShort' | 'videoDuration' | 'privacy' | 'frequency' | 'duration';

/**
 * Analyze rule (P14): at least one chosen mode with valid content, every chosen mode filled,
 * frequency and manual duration valid when given, and the privacy notice acknowledged.
 */
export function analyzeBlockers(d: InputDraft): BlockReason[] {
  const reasons: BlockReason[] = [];
  const states = MODES.map((m) => modeState(d, m)).filter((s) => s !== 'off');
  if (states.length === 0) reasons.push('noMode');
  if (states.includes('empty')) reasons.push('modeEmpty');
  if (states.includes('tooShort')) reasons.push('textTooShort');
  if (d.modes.includes('video') && d.video && d.video.durationSec === null) reasons.push('videoDuration');
  if (d.frequencyPerDay.trim() && parsePositive(d.frequencyPerDay) === null) reasons.push('frequency');
  if (d.manualSecondsPerRun.trim() && parsePositive(d.manualSecondsPerRun) === null) reasons.push('duration');
  if (!d.privacyAcknowledged) reasons.push('privacy');
  return reasons;
}

export type Combination = 'C1' | 'C2' | 'C3' | 'C4' | 'C5' | 'C6' | 'C7';

/** Plan section 8 numbering: C1 text, C2 screenshots, C3 video, C4 text+shots, C5 text+video, C6 shots+video, C7 all. */
export function combinationOf(modes: InputMode[]): Combination | null {
  const t = modes.includes('text');
  const s = modes.includes('screenshots');
  const v = modes.includes('video');
  if (t && s && v) return 'C7';
  if (s && v) return 'C6';
  if (t && v) return 'C5';
  if (t && s) return 'C4';
  if (v) return 'C3';
  if (s) return 'C2';
  if (t) return 'C1';
  return null;
}

// ------------------------------------------------------------------ annotations

const r4 = (n: number) => Math.round(n * 10_000) / 10_000;
const clamp01 = (n: number) => Math.min(1, Math.max(0, n));

/** Box from two corner points (fractions), in any drag direction, kept inside the image. */
export function boxFromPoints(a: { x: number; y: number }, b: { x: number; y: number }): Omit<Annotation, 'note'> {
  const x1 = clamp01(Math.min(a.x, b.x));
  const y1 = clamp01(Math.min(a.y, b.y));
  const x2 = clamp01(Math.max(a.x, b.x));
  const y2 = clamp01(Math.max(a.y, b.y));
  return { x: r4(x1), y: r4(y1), w: r4(x2 - x1), h: r4(y2 - y1) };
}

/** What is sent: boxes with a note and a real size, at most MAX_ANNOTATIONS. */
export function cleanAnnotations(list: Annotation[] | undefined): Annotation[] {
  return (list ?? [])
    .filter((a) => a.note.trim() && a.w > 0 && a.h > 0)
    .slice(0, MAX_ANNOTATIONS)
    .map((a) => ({ x: r4(a.x), y: r4(a.y), w: r4(a.w), h: r4(a.h), note: a.note.trim().slice(0, MAX_NOTE_CHARS) }));
}

// ------------------------------------------------------------------ conversion

/** The `meta` form field (UploadMeta in apps/api/app/modules/wmw/services/inputs.py). */
export interface UploadMeta {
  modes: InputMode[];
  privacyAcknowledged: boolean;
  text?: { description: string; tools: string[]; inputs?: string; expectedOutput?: string };
  overallDescription?: string;
  screenshots: { id?: ID; description?: string; annotations?: Annotation[] }[];
  video?: { durationSec: number };
  keepSupportingFiles: string[];
  frequencyPerDay?: number;
  manualSecondsPerRun?: number;
}

const opt = (s: string) => (s.trim() ? s.trim() : undefined);

/** Only the chosen modes are sent; content of switched-off modes stays in the draft only. */
export function toUploadMeta(d: InputDraft): UploadMeta {
  const on = (m: InputMode) => d.modes.includes(m);
  const freq = parsePositive(d.frequencyPerDay);
  const secs = parsePositive(d.manualSecondsPerRun);
  return {
    modes: MODES.filter(on),
    privacyAcknowledged: d.privacyAcknowledged,
    ...(on('text')
      ? {
          text: {
            description: d.text.description.trim(),
            tools: d.text.tools,
            inputs: opt(d.text.inputs),
            expectedOutput: opt(d.text.expectedOutput),
          },
        }
      : {}),
    overallDescription: on('screenshots') ? opt(d.overallDescription) : undefined,
    screenshots: on('screenshots')
      ? d.screenshots.map((s) => {
          const notes = cleanAnnotations(s.annotations);
          return { id: s.id, description: opt(s.description), ...(notes.length ? { annotations: notes } : {}) };
        })
      : [],
    ...(on('video') && d.video ? { video: { durationSec: Math.round((d.video.durationSec ?? 0) * 10) / 10 } } : {}),
    keepSupportingFiles: d.supporting.filter((f) => !f.file).map((f) => f.name),
    ...(freq !== null ? { frequencyPerDay: freq } : {}),
    ...(secs !== null ? { manualSecondsPerRun: secs } : {}),
  };
}

/** New files to send with the meta (in the same order as the meta lists). */
export function filesToUpload(d: InputDraft): { screenshots: File[]; video: File | null; supporting: File[] } {
  const on = (m: InputMode) => d.modes.includes(m);
  return {
    screenshots: on('screenshots') ? d.screenshots.filter((s) => !s.id && s.file).map((s) => s.file as File) : [],
    video: on('video') && d.video?.file ? d.video.file : null,
    supporting: d.supporting.filter((f) => f.file).map((f) => f.file as File),
  };
}

/** What the server would build from the draft (used by the mock service). */
export function toWorkflowInput(workflowId: ID, d: InputDraft): WorkflowInput {
  const m = toUploadMeta(d);
  const shots: Screenshot[] = d.modes.includes('screenshots')
    ? d.screenshots.map((s, i) => ({
        id: s.id ?? `shot-${i + 1}-${s.key}`,
        fileName: s.fileName,
        mimeType: s.mimeType,
        sizeBytes: s.sizeBytes,
        order: i + 1,
        ...(s.previewUrl ? { objectUrl: s.previewUrl } : {}),
        ...(opt(s.description) ? { description: s.description.trim() } : {}),
        ...(cleanAnnotations(s.annotations).length ? { annotations: cleanAnnotations(s.annotations) } : {}),
      }))
    : [];
  const v = d.modes.includes('video') ? d.video : null;
  return {
    workflowId,
    modes: m.modes,
    privacyAcknowledged: m.privacyAcknowledged,
    ...(m.text ? { text: m.text } : {}),
    ...(shots.length ? { screenshots: shots } : {}),
    ...(m.overallDescription ? { overallDescription: m.overallDescription } : {}),
    ...(v
      ? { video: { fileName: v.fileName, mimeType: v.mimeType, sizeBytes: v.sizeBytes, durationSec: v.durationSec ?? 0 } }
      : {}),
    ...(d.supporting.length ? { supportingFiles: d.supporting.map((f) => ({ name: f.name, sizeBytes: f.sizeBytes, kind: f.kind })) } : {}),
    ...(m.frequencyPerDay !== undefined ? { frequencyPerDay: m.frequencyPerDay } : {}),
    ...(m.manualSecondsPerRun !== undefined ? { manualSecondsPerRun: m.manualSecondsPerRun } : {}),
  };
}

/** Rebuild a draft from saved inputs (kept files have no File object, only their id). */
export function fromWorkflowInput(inp: WorkflowInput, defaults?: { perDay?: number }): InputDraft {
  return {
    modes: inp.modes.length ? [...inp.modes] : ['text'],
    text: {
      description: inp.text?.description ?? '',
      tools: inp.text?.tools ?? [],
      inputs: inp.text?.inputs ?? '',
      expectedOutput: inp.text?.expectedOutput ?? '',
    },
    screenshots: (inp.screenshots ?? [])
      .slice()
      .sort((a, b) => a.order - b.order)
      .map((s) => ({
        key: nextKey('shot'),
        id: s.id,
        fileName: s.fileName,
        mimeType: s.mimeType,
        sizeBytes: s.sizeBytes,
        description: s.description ?? '',
        annotations: s.annotations ?? [],
      })),
    overallDescription: inp.overallDescription ?? '',
    video: inp.video
      ? {
          fileName: inp.video.fileName,
          mimeType: inp.video.mimeType,
          sizeBytes: inp.video.sizeBytes,
          durationSec: inp.video.durationSec,
        }
      : null,
    supporting: (inp.supportingFiles ?? []).map((f) => ({ key: nextKey('sup'), name: f.name, sizeBytes: f.sizeBytes, kind: f.kind })),
    frequencyPerDay: String(inp.frequencyPerDay ?? defaults?.perDay ?? ''),
    manualSecondsPerRun: inp.manualSecondsPerRun ? String(inp.manualSecondsPerRun) : '',
    privacyAcknowledged: inp.privacyAcknowledged,
  };
}

/** Demo B (invoice routine) text, used by the "Use the invoice example" button. */
export const DEMO_B_TEXT: TextDraft = {
  description:
    'Every working day I receive invoices as PDF attachments in Outlook. For each invoice I open the PDF, copy the invoice number, the invoice date and the total amount, and paste them into the next empty row of the invoice register in Excel, then save the file.',
  tools: ['Outlook', 'Adobe Reader', 'Excel'],
  inputs: 'PDF invoices from email',
  expectedOutput: 'One row per invoice in the Excel register (number, date, total).',
};

export function formatBytes(n: number): string {
  if (n >= 1024 * 1024) return `${(n / (1024 * 1024)).toFixed(1)} MB`;
  if (n >= 1024) return `${Math.round(n / 1024)} KB`;
  return `${n} B`;
}

/**
 * Reads an MP4/MOV recording's length from its `moov/mvhd` header, without decoding the video.
 * Used when the browser can't play the codec (e.g. MPEG-4 Part 2 or HEVC), so `loadedmetadata`
 * never fires. Walks the top-level boxes by reading only their headers; `moov` may be at the end.
 * Returns null for anything it can't read (including WebM).
 */
export async function readMp4Duration(file: Blob): Promise<number | null> {
  const bytes = async (from: number, to: number) => new DataView(await file.slice(from, to).arrayBuffer());
  const kind = (v: DataView, at: number) => String.fromCharCode(v.getUint8(at), v.getUint8(at + 1), v.getUint8(at + 2), v.getUint8(at + 3));
  try {
    let off = 0;
    for (let guard = 0; off + 8 <= file.size && guard < 1000; guard++) {
      const h = await bytes(off, off + 16);
      let size = h.getUint32(0);
      let header = 8;
      if (size === 1 && h.byteLength >= 16) {
        size = Number(h.getBigUint64(8));
        header = 16;
      } else if (size === 0) size = file.size - off;
      if (size < header) return null;
      if (kind(h, 4) === 'moov') {
        const moov = await bytes(off + header, Math.min(off + size, file.size));
        for (let p = 0; p + 8 <= moov.byteLength; ) {
          const s = moov.getUint32(p);
          if (kind(moov, p + 4) === 'mvhd') {
            const v1 = moov.getUint8(p + 8) === 1;
            const scale = moov.getUint32(p + (v1 ? 28 : 20));
            const dur = v1 ? Number(moov.getBigUint64(p + 32)) : moov.getUint32(p + 24);
            return scale > 0 && dur > 0 ? dur / scale : null;
          }
          if (s < 8) return null;
          p += s;
        }
        return null;
      }
      off += size;
    }
  } catch {
    return null;
  }
  return null;
}

export function formatDuration(sec: number): string {
  const s = Math.round(sec);
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}
