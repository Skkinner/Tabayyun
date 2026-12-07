/**
 * WBS 4.3.1 — a recording the browser can't play (e.g. MPEG-4 Part 2 from OpenCV, or HEVC) must
 * not leave "Analyze" disabled forever: the length is read from the MP4 header instead, and if
 * that fails too the duration is left to the server.
 */
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import { VideoInput } from '../components/input/VideoInput';
import { readMp4Duration, type VideoDraft } from '../services/inputDraft';
import en from '../messages/en.json';

function box(type: string, body: Uint8Array): Uint8Array<ArrayBuffer> {
  const out = new Uint8Array(8 + body.length);
  new DataView(out.buffer).setUint32(0, out.length);
  out.set([...type].map((c) => c.charCodeAt(0)), 4);
  out.set(body, 8);
  return out;
}

function mvhd(version: 0 | 1, timescale: number, duration: number): Uint8Array<ArrayBuffer> {
  const body = new Uint8Array(version === 1 ? 108 : 96);
  const v = new DataView(body.buffer);
  v.setUint8(0, version);
  if (version === 1) {
    v.setUint32(20, timescale);
    v.setBigUint64(24, BigInt(duration));
  } else {
    v.setUint32(12, timescale);
    v.setUint32(16, duration);
  }
  return box('mvhd', body);
}

/** ftyp, then a large mdat, then moov at the end — the layout OpenCV writes. */
function mp4(version: 0 | 1, timescale: number, duration: number): File {
  const parts = [box('ftyp', new Uint8Array(12)), box('mdat', new Uint8Array(5000)), box('moov', mvhd(version, timescale, duration))];
  return new File(parts, 'rec.mp4', { type: 'video/mp4' });
}

afterEach(cleanup);

describe('readMp4Duration', () => {
  it('reads a version-0 header placed after the media data', async () => {
    expect(await readMp4Duration(mp4(0, 1000, 42_500))).toBe(42.5);
  });

  it('reads a version-1 (64-bit) header', async () => {
    expect(await readMp4Duration(mp4(1, 600, 600 * 90))).toBe(90);
  });

  it('returns null for files it cannot read', async () => {
    expect(await readMp4Duration(new File([new Uint8Array([0x1a, 0x45, 0xdf, 0xa3, 0, 0, 0, 0])], 'a.webm'))).toBeNull();
    expect(await readMp4Duration(new File([], 'empty.mp4'))).toBeNull();
    expect(await readMp4Duration(new File([box('moov', new Uint8Array(4))], 'b.mp4'))).toBeNull();
  });
});

describe('VideoInput when the browser cannot play the recording', () => {
  const draft = (file: File): VideoDraft => ({
    file,
    fileName: file.name,
    mimeType: 'video/mp4',
    sizeBytes: file.size,
    durationSec: null,
    previewUrl: 'blob:rec',
  });

  const wrap = (value: VideoDraft, onDuration = vi.fn()) => {
    render(
      <NextIntlClientProvider locale="en" messages={{ wmw: en }}>
        <VideoInput value={value} rejected={[]} onFile={() => {}} onDuration={onDuration} onRemove={() => {}} />
      </NextIntlClientProvider>,
    );
    return onDuration;
  };

  it('falls back to the MP4 header and explains there is no preview', async () => {
    const onDuration = wrap(draft(mp4(0, 1000, 61_000)));
    fireEvent.error(screen.getByLabelText(en.input.video.preview));
    await waitFor(() => expect(onDuration).toHaveBeenCalledWith(61));
    expect(screen.getByRole('status').textContent).toContain(en.input.video.noPreview);
    expect(screen.queryByLabelText(en.input.video.preview)).toBeNull();
  });

  it('leaves the duration to the server (0) when the header is unreadable too', async () => {
    const onDuration = wrap(draft(new File([new Uint8Array(16)], 'odd.mp4', { type: 'video/mp4' })));
    fireEvent.error(screen.getByLabelText(en.input.video.preview));
    await waitFor(() => expect(onDuration).toHaveBeenCalledWith(0));
  });

  it('does not block Analyze when a recorded WebM reports an Infinity duration', () => {
    const onDuration = wrap(draft(new File(['x'], 'rec.webm', { type: 'video/webm' })));
    const video = screen.getByLabelText(en.input.video.preview);
    Object.defineProperty(video, 'duration', { value: Infinity });
    fireEvent.loadedMetadata(video);
    expect(onDuration).toHaveBeenCalledWith(0);
  });

  it('shows "read on the server" for an unknown (0) duration', () => {
    wrap({ ...draft(mp4(0, 1, 1)), durationSec: 0 });
    expect(screen.getByText(en.input.video.durationUnknown)).toBeTruthy();
  });
});
