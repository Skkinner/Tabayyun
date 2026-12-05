/**
 * WBS 4.8.1 — screenshot annotations: draw a box by dragging, add one from the keyboard, write
 * and remove notes, limit of 10, and the boxes reach the upload meta sent for analysis. EN + AR.
 */
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { useState, type ReactNode } from 'react';
import { AnnotationLayer } from '../components/input/AnnotationLayer';
import {
  boxFromPoints,
  cleanAnnotations,
  EMPTY_DRAFT,
  fromWorkflowInput,
  MAX_ANNOTATIONS,
  replaceScreenshot,
  toUploadMeta,
  toWorkflowInput,
  type Annotation,
  type InputDraft,
} from '../services/inputDraft';
import en from '../messages/en.json';
import ar from '../messages/ar.json';

const A = en.input.annotate;

const wrap = (ui: ReactNode, locale: 'en' | 'ar' = 'en') =>
  render(
    <NextIntlClientProvider locale={locale} messages={{ wmw: locale === 'en' ? en : ar }}>
      {ui}
    </NextIntlClientProvider>,
  );

function Harness({ initial = [], onClose = () => {} }: { initial?: Annotation[]; onClose?: () => void }) {
  const [list, setList] = useState<Annotation[]>(initial);
  return (
    <>
      <AnnotationLayer n={2} imageUrl="blob:shot" annotations={list} onChange={setList} onClose={onClose} />
      <output data-testid="state">{JSON.stringify(list)}</output>
    </>
  );
}

const state = () => JSON.parse(screen.getByTestId('state').textContent ?? '[]') as Annotation[];

/** The drawing area is 200 × 100 px at (0, 0). */
function sizeArea() {
  const area = screen.getByTestId('annotation-area');
  area.getBoundingClientRect = () => ({ left: 0, top: 0, width: 200, height: 100, right: 200, bottom: 100, x: 0, y: 0, toJSON: () => ({}) });
  return area;
}

afterEach(cleanup);

describe('annotation helpers', () => {
  it('builds a box from two corners in any direction and keeps it inside the image', () => {
    expect(boxFromPoints({ x: 0.6, y: 0.8 }, { x: 0.2, y: 0.3 })).toEqual({ x: 0.2, y: 0.3, w: 0.4, h: 0.5 });
    expect(boxFromPoints({ x: -0.2, y: 0.5 }, { x: 1.3, y: 0.6 })).toEqual({ x: 0, y: 0.5, w: 1, h: 0.1 });
  });

  it('sends only boxes with a note, trimmed, at most 10', () => {
    const many = Array.from({ length: 12 }, (_, i) => ({ x: 0, y: 0, w: 0.1, h: 0.1, note: ` n${i} ` }));
    const out = cleanAnnotations([{ x: 0, y: 0, w: 0.1, h: 0.1, note: '  ' }, ...many]);
    expect(out).toHaveLength(MAX_ANNOTATIONS);
    expect(out[0].note).toBe('n0');
  });

  it('puts the boxes in the upload meta and the saved input, and restores them', () => {
    const box = { x: 0.1, y: 0.2, w: 0.3, h: 0.1, note: 'رقم الفاتورة' };
    const draft: InputDraft = {
      ...EMPTY_DRAFT,
      modes: ['screenshots'],
      privacyAcknowledged: true,
      screenshots: [
        { key: 'a', fileName: 'a.png', mimeType: 'image/png', sizeBytes: 10, description: '', annotations: [box, { ...box, note: '' }] },
        { key: 'b', fileName: 'b.png', mimeType: 'image/png', sizeBytes: 10, description: '' },
      ],
    };
    const meta = toUploadMeta(draft);
    expect(meta.screenshots[0].annotations).toEqual([box]);
    expect(meta.screenshots[1]).not.toHaveProperty('annotations');
    const saved = toWorkflowInput('wf_x', draft);
    expect(saved.screenshots?.[0].annotations).toEqual([box]);
    expect(fromWorkflowInput(saved).screenshots[0].annotations).toEqual([box]);
  });

  it('drops the boxes when the screenshot is replaced (they belonged to the old image)', () => {
    const urls = { create: () => 'blob:new', revoke: vi.fn() };
    const shots = [{ key: 'a', fileName: 'a.png', mimeType: 'image/png' as const, sizeBytes: 1, description: 'd', annotations: [{ x: 0, y: 0, w: 0.5, h: 0.5, note: 'x' }] }];
    const r = replaceScreenshot(shots, 'a', new File(['x'], 'b.png', { type: 'image/png' }), urls);
    expect(r.screenshots[0].annotations).toBeUndefined();
    expect(r.screenshots[0].description).toBe('d');
  });
});

describe('AnnotationLayer', () => {
  it('draws a box by dragging and focuses its note', async () => {
    wrap(<Harness />);
    const area = sizeArea();
    fireEvent.pointerDown(area, { clientX: 20, clientY: 10, button: 0, pointerId: 1 });
    fireEvent.pointerMove(area, { clientX: 100, clientY: 60, pointerId: 1 });
    fireEvent.pointerUp(area, { clientX: 100, clientY: 60, pointerId: 1 });
    expect(state()).toEqual([{ x: 0.1, y: 0.1, w: 0.4, h: 0.5, note: '' }]);
    const note = screen.getByLabelText(en.input.annotate.noteLabel.replace('{i}', '1'));
    await vi.waitFor(() => expect(document.activeElement).toBe(note));
    fireEvent.change(note, { target: { value: 'Invoice number' } });
    expect(state()[0].note).toBe('Invoice number');
    expect(screen.queryByText(A.emptyNote)).toBeNull();
  });

  it('ignores a click without a drag', () => {
    wrap(<Harness />);
    const area = sizeArea();
    fireEvent.pointerDown(area, { clientX: 50, clientY: 50, button: 0, pointerId: 1 });
    fireEvent.pointerUp(area, { clientX: 50, clientY: 50, pointerId: 1 });
    expect(state()).toEqual([]);
  });

  it('adds a box from the keyboard, removes it, and closes', () => {
    const onClose = vi.fn();
    wrap(<Harness onClose={onClose} />);
    fireEvent.click(screen.getByRole('button', { name: A.add }));
    expect(state()).toHaveLength(1);
    expect(screen.getByText(A.emptyNote)).toBeTruthy();
    fireEvent.click(screen.getByRole('button', { name: A.remove.replace('{i}', '1') }));
    expect(state()).toEqual([]);
    fireEvent.click(screen.getByRole('button', { name: A.done }));
    expect(onClose).toHaveBeenCalledOnce();
  });

  it('stops at 10 boxes', () => {
    const ten = Array.from({ length: MAX_ANNOTATIONS }, (_, i) => ({ x: 0, y: 0, w: 0.1, h: 0.1, note: `n${i}` }));
    wrap(<Harness initial={ten} />);
    expect(screen.getByRole('button', { name: A.add })).toHaveProperty('disabled', true);
    expect(screen.getByText(A.limit.replace('{max}', '10'))).toBeTruthy();
    const area = sizeArea();
    fireEvent.pointerDown(area, { clientX: 0, clientY: 0, button: 0, pointerId: 1 });
    fireEvent.pointerUp(area, { clientX: 100, clientY: 100, pointerId: 1 });
    expect(state()).toHaveLength(MAX_ANNOTATIONS);
  });

  it('renders in Arabic', () => {
    wrap(<Harness />, 'ar');
    expect(screen.getByRole('heading', { name: ar.input.annotate.title.replace('{n}', '2') })).toBeTruthy();
    expect(screen.getByRole('button', { name: ar.input.annotate.add })).toBeTruthy();
  });
});
