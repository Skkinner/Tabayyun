"""Video pipeline: keyframes, screen states and the repeated loop (WBS 4.4.2).

Owner: Member 4 (feature/watch-me-work). Computer vision only (OpenCV), no LLM.

    decode → sample at 1 fps → screen-change segments → screen-state clusters → loop
           → ≤ 30 keyframes (one loop when found) → vision analysis (agents/analysis.py)

* **Screen changes.** Each sample is compared with the first frame of the current segment
  (not the previous sample), so slow typing still adds up to a change, while a moving cursor
  (a few pixels) never does. A change is "more than 0.3 % of the pixels moved by more than
  10 % in any colour channel" on a 320 px wide copy.
* **Screen states.** Every segment gets a tiny colour thumbnail (32 × 18). Segments whose
  thumbnails are close belong to the same screen state (same application and layout), even if
  the document inside changes from one iteration to the next.
* **Loop.** The sequence of states (Demo B: Outlook, PDF, Excel, PDF, Excel, PDF, …) goes
  through the same back-to-back block search as step repetition (services/repetition.py).
  With a loop, only the first iteration's keyframes go to the vision model, and each step's
  duration is the median over all iterations. So a 5-minute recording costs 6 vision calls.
* **Speed.** Only sampled frames are converted; a 5-minute recording takes a few seconds.

PySceneDetect's content detector is tuned for camera cuts (whole-frame HSV change). Screen
recordings change in small regions (a highlighted field), so the pixel-fraction test above is
used instead; PySceneDetect stays available for long camera-style videos if needed.

Personal data: keyframes are blurred by the LLM gateway when ``ImageInput.redact`` boxes are
given (detector boxes arrive with 4.4.4); the recording itself is deleted after analysis.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from statistics import median

from .. import stubs
from .repetition import _best_loop

SAMPLE_FPS = 1.0
MAX_KEYFRAMES = 30
MAX_SEGMENTS = 1000  # memory bound: one PNG per segment
SCAN_WIDTH = 320
PIXEL_DELTA = 26  # of 255: a pixel "moved" when a colour channel changes by more than ~10 %
CHANGED_FRACTION = 0.003  # share of moved pixels between two samples that makes a new screen
DRIFT_FRACTION = 0.05  # gradual change (typing, slow scrolling) splits only when this large
MIN_SEGMENT_SEC = 1.0  # screens seen this long or less are transitions (menus flashing, redraws)
STATE_SIZE = (32, 18)
STATE_DISTANCE = 0.02  # mean colour difference (0–1): Demo B same screen ≤ 0.008, other app ≥ 0.028


@dataclass
class Segment:
    start_sec: float
    end_sec: float
    image: bytes  # PNG of the last stable frame (the screen just before it changed)
    thumb: list[float] = field(repr=False, default_factory=list)
    state: int = -1

    @property
    def seconds(self) -> float:
        return round(self.end_sec - self.start_sec, 2)


@dataclass
class Keyframe:
    index: int  # position in the segment list
    start_sec: float
    end_sec: float
    image: bytes
    state: int


@dataclass
class VideoLoop:
    start_index: int  # first segment of the first iteration
    length: int  # screens per iteration
    repeats: int
    partial_tail: int
    seconds_per_repetition: float | None
    step_seconds: list[float]  # median duration of each screen over all iterations
    iteration_start_sec: list[float]


@dataclass
class VideoScan:
    duration_sec: float
    samples: int
    segments: list[Segment]
    keyframes: list[Keyframe]
    loop: VideoLoop | None
    runtime_sec: float


def fmt_time(sec: float) -> str:
    sec = int(sec)
    return (
        f"{sec // 60:02d}:{sec % 60:02d}"
        if sec < 3600
        else f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"
    )


# ------------------------------------------------------------------ decoding + segments


def _segments(path: Path, sample_fps: float) -> tuple[list[Segment], float, int]:
    import cv2
    import numpy as np

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise stubs.AppError("UNSUPPORTED_FILE", "The recording could not be opened.")
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = 1.0 / sample_fps
    next_t = 0.0
    frame_no = 0
    samples = 0
    last_t = 0.0

    segments: list[Segment] = []
    ref_small = None  # small copy of the first frame of the current segment
    prev_small = None  # small copy of the previous sample
    seg_start = 0.0
    last_frame = None
    last_frame_t = 0.0

    def close(end_t: float) -> None:
        if last_frame is None:
            return
        ok, png = cv2.imencode(".png", last_frame)
        thumb = cv2.resize(last_frame, STATE_SIZE, interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        segments.append(Segment(seg_start, end_t, png.tobytes() if ok else b"", thumb.ravel().tolist()))

    try:
        while True:
            if not cap.grab():
                break
            pos_ms = cap.get(cv2.CAP_PROP_POS_MSEC)
            t = pos_ms / 1000.0 if pos_ms and pos_ms > 0 else frame_no / fps  # variable frame rate safe
            frame_no += 1
            last_t = max(last_t, t)
            if t + 1e-6 < next_t:
                continue
            next_t = t + step
            ok, frame = cap.retrieve()
            if not ok:
                continue
            samples += 1
            h, w = frame.shape[:2]
            small = cv2.resize(
                frame, (SCAN_WIDTH, max(1, round(h * SCAN_WIDTH / w))), interpolation=cv2.INTER_AREA
            )
            if ref_small is None:
                ref_small, prev_small, seg_start = small, small, t
            else:
                # Any colour channel counts, so a change of colour alone is still a change.
                def moved(a, b) -> float:
                    return float(np.mean(cv2.absdiff(a, b).max(axis=2) > PIXEL_DELTA))

                # A new screen is a jump between two samples (a click, a highlight, a window).
                # Typing or slow scrolling changes a little per sample; it splits only when the
                # screen has drifted far from where the segment started.
                if moved(small, prev_small) > CHANGED_FRACTION or moved(small, ref_small) > DRIFT_FRACTION:
                    close(t)
                    if len(segments) >= MAX_SEGMENTS:
                        break
                    ref_small, seg_start = small, t
                prev_small = small
            last_frame, last_frame_t = frame, t
    finally:
        cap.release()

    duration = max(last_t + 1.0 / fps, last_frame_t)
    if last_frame is not None and len(segments) < MAX_SEGMENTS:
        close(duration)
    return segments, round(duration, 2), samples


def _drop_transitions(segments: list[Segment], min_sec: float) -> list[Segment]:
    """Fold transitions into the next screen so a flashing menu is not a step.

    A transition is a screen seen for at most ``min_sec`` (one sample at 1 fps): a menu or a
    dialog that flashes while the user moves to the next screen. It joins the segment after it
    (the screen it leads to); at the very end it joins the one before.
    """
    out: list[Segment] = []
    carry: float | None = None  # start of transitions waiting for the next real screen
    for s in segments:
        if s.seconds <= min_sec + 1e-6:
            carry = s.start_sec if carry is None else carry
            continue
        if carry is not None:
            s.start_sec = carry
            carry = None
        out.append(s)
    if carry is not None:
        if out:
            out[-1].end_sec = segments[-1].end_sec
        else:  # nothing but transitions: keep the longest as the only screen
            out = [max(segments, key=lambda x: x.seconds)]
            out[0].start_sec, out[0].end_sec = segments[0].start_sec, segments[-1].end_sec
    return out


def _assign_states(segments: list[Segment], max_distance: float) -> None:
    import numpy as np

    centroids: list[np.ndarray] = []
    for s in segments:
        v = np.asarray(s.thumb, dtype=np.float32)
        best, best_d = -1, max_distance
        for i, c in enumerate(centroids):
            d = float(np.mean(np.abs(v - c)))
            if d < best_d:
                best, best_d = i, d
        if best < 0:
            centroids.append(v)
            best = len(centroids) - 1
        s.state = best


# ------------------------------------------------------------------ loop + keyframes


def find_loop(segments: list[Segment]) -> VideoLoop | None:
    sigs = [f"s{s.state}" for s in segments]
    found = _best_loop(sigs, 2, 2)
    if not found:
        return None
    start, length, repeats, tail = found
    if length * repeats < max(4, len(segments) // 3):  # a short coincidence, not the routine
        return None
    starts = [segments[start + k * length].start_sec for k in range(repeats)]
    gaps = [b - a for a, b in zip(starts, starts[1:], strict=False) if b > a]
    step_secs = [
        round(median(segments[start + k * length + j].seconds for k in range(repeats)), 1)
        for j in range(length)
    ]
    return VideoLoop(
        start_index=start,
        length=length,
        repeats=repeats,
        partial_tail=tail,
        seconds_per_repetition=round(median(gaps), 1) if gaps else None,
        step_seconds=step_secs,
        iteration_start_sec=[round(t, 1) for t in starts],
    )


def _pick(segments: list[Segment], loop: VideoLoop | None, cap: int) -> list[Keyframe]:
    if loop:
        idx = list(range(loop.start_index, loop.start_index + loop.length))[:cap]
    elif len(segments) <= cap:
        idx = list(range(len(segments)))
    else:  # spread evenly over the recording
        idx = sorted({round(i * (len(segments) - 1) / (cap - 1)) for i in range(cap)})
    return [
        Keyframe(
            i,
            round(segments[i].start_sec, 1),
            round(segments[i].end_sec, 1),
            segments[i].image,
            segments[i].state,
        )
        for i in idx
    ]


# Last scans by (file, size, mtime, settings): the analysis graph and the keyframe store read the
# same recording during one analysis, so the second read is free.
_SCAN_CACHE: dict[tuple, VideoScan] = {}
_SCAN_CACHE_SIZE = 2


def clear_scan_cache() -> None:
    """Forget cached scans (they hold frames of the recording); called when a recording is deleted."""
    _SCAN_CACHE.clear()


def scan_video(
    path: str | Path,
    *,
    sample_fps: float = SAMPLE_FPS,
    max_keyframes: int = MAX_KEYFRAMES,
    min_segment_sec: float = MIN_SEGMENT_SEC,
) -> VideoScan:
    """Keyframes with timestamps, screen states and the repeated loop of one recording."""
    p = Path(path)
    st = p.stat()
    key = (str(p.resolve()), st.st_size, st.st_mtime_ns, sample_fps, max_keyframes, min_segment_sec)
    if key in _SCAN_CACHE:
        return _SCAN_CACHE[key]
    scan = _scan(p, sample_fps, max_keyframes, min_segment_sec)
    _SCAN_CACHE[key] = scan
    while len(_SCAN_CACHE) > _SCAN_CACHE_SIZE:
        _SCAN_CACHE.pop(next(iter(_SCAN_CACHE)))
    return scan


def _scan(path: Path, sample_fps: float, max_keyframes: int, min_segment_sec: float) -> VideoScan:
    started = time.monotonic()
    raw, duration, samples = _segments(path, sample_fps)
    if not raw:
        raise stubs.AppError("UNSUPPORTED_FILE", "No frames could be read from the recording.")
    segments = _drop_transitions(raw, min_segment_sec)
    _assign_states(segments, STATE_DISTANCE)
    loop = find_loop(segments)
    return VideoScan(
        duration_sec=duration,
        samples=samples,
        segments=segments,
        keyframes=_pick(segments, loop, max_keyframes),
        loop=loop,
        runtime_sec=round(time.monotonic() - started, 2),
    )


def extract_keyframes(path: str | Path) -> list[tuple[float, bytes]]:
    """Interface from the WBS brief: (timestamp, PNG bytes) for the vision step."""
    return [(k.start_sec, k.image) for k in scan_video(path).keyframes]
