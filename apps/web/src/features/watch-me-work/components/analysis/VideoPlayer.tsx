'use client';
/**
 * VideoPlayer — the recording on the analysis page (16:9, native controls, always LTR). It plays
 * the file kept in this tab's memory (services/recordingCache) and seeks when a step or a key
 * moment is chosen. The server deletes its copy once the steps are extracted, so after a reload
 * (or when the browser can't play the format) the page explains that and the key moments below
 * stand in for it. WBS 4.4.3. Owner: Member 4.
 */
import { Info } from 'lucide-react';
import { useTranslations } from 'next-intl';
import { useEffect, useRef, useState } from 'react';

export interface Seek {
  sec: number;
  /** Changes on every request, so choosing the same moment twice seeks again. */
  n: number;
}

export interface VideoPlayerProps {
  file: File | null;
  seek: Seek | null;
}

export function VideoPlayer({ file, seek }: VideoPlayerProps) {
  const t = useTranslations('wmw.analysis.recording');
  const ref = useRef<HTMLVideoElement>(null);
  const [url, setUrl] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (!file) return setUrl(null);
    const u = URL.createObjectURL(file);
    setUrl(u);
    setFailed(false);
    return () => URL.revokeObjectURL(u);
  }, [file]);

  useEffect(() => {
    const v = ref.current;
    if (v && seek) v.currentTime = seek.sec;
  }, [seek]);

  if (!url || failed) {
    return (
      <p role="note" className="flex items-start gap-2 rounded-lg bg-muted/15 px-3 py-3 text-sm text-muted">
        <Info aria-hidden className="mt-0.5 size-4 shrink-0" />
        {failed ? t('cantPlay') : t('deleted')}
      </p>
    );
  }
  return (
    <video
      ref={ref}
      dir="ltr"
      controls
      preload="metadata"
      src={url}
      aria-label={t('player')}
      className="aspect-video w-full rounded-lg bg-black"
      onError={() => setFailed(true)}
    />
  );
}
