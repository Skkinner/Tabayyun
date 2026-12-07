"""Workflow Analysis Agent (WBS 4.4.1; video node completed in 4.4.2, detector in 4.4.4).

Owner: Member 4 (feature/watch-me-work).

LangGraph pipeline over any non-empty combination of inputs (C1–C7):

    gate ─┬─(too thin)──────────────────────────────────────────► finalize (needs_info)
          └─► text ─► screenshots ─► video ─► merge ─► repetition ─► conflicts ─► finalize

* MOCK mode (LLM_MODE=mock, default): returns the fixture for the input combination
  (fixtures/analysis.<combo>.json), origin "simulated". No graph, no LLM.
* Live mode: the graph runs; each LLM call goes through ``llm`` (app.core.llm.complete_structured,
  release 0.2). Prompts are the system instruction; the employee's data goes in ``user``.
  Images come from ``load_image``.

Video (4.4.2): services/video.py finds the keyframes and the repeated loop with OpenCV; only
the first iteration's keyframes go to the vision model, and the loop (repeat count, seconds per
repetition, median step durations) comes from the recording itself.
"""

from __future__ import annotations

import difflib
import re
from collections.abc import Callable
from pathlib import Path
from typing import Literal, TypedDict

from app.core.llm import complete_structured
from app.core.prompts.registry import get_prompt

from .. import stubs
from ..schemas import (
    AnalysisResult,
    Annotation,
    DraftStep,
    InputConflictModel,
    RepetitionSummary,
    TextAnalysis,
    VisionAnalysis,
    WorkflowEvidence,
    WorkflowInput,
    WorkflowStep,
)
from ..services.opportunities import detect_input_conflicts
from ..services.repetition import detect_repetitions

PROMPT_VERSION = "wmw/analysis.v1"
MIN_TEXT_CHARS = 40

COMBOS = {
    frozenset({"text"}): ("C1", "text"),
    frozenset({"screenshots"}): ("C2", "screens"),
    frozenset({"video"}): ("C3", "video"),
    frozenset({"text", "screenshots"}): ("C4", "text-screens"),
    frozenset({"text", "video"}): ("C5", "text-video"),
    frozenset({"screenshots", "video"}): ("C6", "screens-video"),
    frozenset({"text", "screenshots", "video"}): ("C7", "all"),
}

LLM = Callable[..., object]
ImageLoader = Callable[[str], bytes]
VideoLoader = Callable[[], Path | None]  # path of the stored recording, None once deleted
Detector = Callable[[bytes], list]  # vision.ui_detector.detect_ui


# ------------------------------------------------------------------ input checks


def usable_modes(inp: WorkflowInput) -> set[str]:
    """Modes that are enabled AND have valid content."""
    out: set[str] = set()
    if "text" in inp.modes and inp.text and len(inp.text.description.strip()) >= MIN_TEXT_CHARS:
        out.add("text")
    if "screenshots" in inp.modes and inp.screenshots:
        out.add("screenshots")
    if "video" in inp.modes and inp.video:
        out.add("video")
    return out


def combination(inp: WorkflowInput) -> tuple[str, str]:
    modes = usable_modes(inp)
    if not modes:
        raise stubs.AppError("INSUFFICIENT_DATA", "Add a description, screenshots or a recording first.")
    return COMBOS[frozenset(modes)]


def too_thin(inp: WorkflowInput) -> bool:
    """One screenshot and nothing else cannot show a routine."""
    modes = usable_modes(inp)
    if modes == {"screenshots"}:
        has_words = bool((inp.overall_description or "").strip()) or any(
            (s.description or "").strip() for s in inp.screenshots or []
        )
        return len(inp.screenshots or []) < 2 and not has_words
    return False


# ------------------------------------------------------------------ prompt helpers


def spans(description: str) -> str:
    """Prefix each sentence with [span-N] so the model can cite it."""
    import re

    parts = [p.strip() for p in re.split(r"(?<=[.!?؟])\s+|\n+", description) if p.strip()]
    return " ".join(f"[span-{i}] {p}" for i, p in enumerate(parts, start=1))


# ------------------------------------------------------------------ graph


class State(TypedDict, total=False):
    workflow_id: str
    name: str
    input: WorkflowInput
    combo: str
    insufficient: bool
    text_steps: list[DraftStep]
    screen_steps: list[DraftStep]
    video_steps: list[DraftStep]
    video_loop: object  # services.video.VideoLoop | None
    questions: list[str]
    steps: list[dict]
    repetitions: list[RepetitionSummary]
    conflicts: list[InputConflictModel]


def _event(state: State, action: str, status: str = "succeeded", progress: float | None = None) -> None:
    e = {
        "agent": "workflow_analysis",
        "scope": {"workflowId": state["workflow_id"]},
        "action": action,
        "status": status,
    }
    if progress is not None:
        e["progress"] = progress
    stubs.emit(e)


def build_graph(
    llm: LLM,
    load_image: ImageLoader | None,
    load_video: VideoLoader | None = None,
    detect: Detector | None = None,
):
    # Imported lazily: langgraph is in the "modules" extra, so the router (and mock mode)
    # must load with the core dependencies only.
    from langgraph.graph import END, StateGraph

    def gate(state: State) -> State:
        inp = state["input"]
        combo, _ = combination(inp)
        _event(state, f"Started analysis ({combo})", "running", 0.05)
        return {"combo": combo, "insufficient": too_thin(inp), "questions": []}

    def text_node(state: State) -> State:
        inp = state["input"]
        if "text" not in usable_modes(inp):
            return {"text_steps": []}
        t = inp.text
        assert t is not None
        freq = f"{inp.frequency_per_day:g}/day" if inp.frequency_per_day else "not given"
        user = "\n".join(
            [
                f"Task name: {state.get('name') or '—'}",
                f"Applications: {', '.join(t.tools) or '—'}",
                f"Inputs used: {t.inputs or '—'}",
                f"Expected output: {t.expected_output or '—'}",
                f"Frequency: {freq}",
                "",
                "Description:",
                spans(t.description),
            ]
        )
        out = llm(
            TextAnalysis,
            get_prompt("wmw", "analysis", version=1),
            module="wmw",
            route="analysis_text",
            effort="medium",
            user=user,
        ).output
        assert isinstance(out, TextAnalysis)
        _event(state, f"Read the description: {len(out.steps)} steps", progress=0.3)
        return {
            "text_steps": out.steps,
            "questions": state.get("questions", []) + out.clarification_questions,
            "insufficient": state.get("insufficient", False)
            or (out.insufficient and len(usable_modes(inp)) == 1),
        }

    def screens_node(state: State) -> State:
        inp = state["input"]
        if "screenshots" not in usable_modes(inp):
            return {"screen_steps": []}
        steps: list[DraftStep] = []
        shots = sorted(inp.screenshots or [], key=lambda s: s.order)
        for k, shot in enumerate(shots):
            images, boxes = _marked([load_image(shot.id)] if load_image else [], detect)
            user = "\n".join(
                [
                    f"Image ref: {shot.id}",
                    f"Employee's note for this image: {shot.description or '—'}",
                    f"User annotations: {annotation_text(shot.annotations)}",
                    f"Detector boxes (OmniParser): {boxes}",
                ]
            )
            v = llm(
                VisionAnalysis,
                get_prompt("wmw", "vision", version=1),
                images,
                module="wmw",
                route="analysis_vision",
                effort="medium",
                user=user,
            ).output
            assert isinstance(v, VisionAnalysis)
            steps.append(
                DraftStep(
                    description=v.likely_action,
                    application=v.application,
                    certainty="observed",
                    confidence=v.confidence,
                    evidence=[WorkflowEvidence(source="screenshots", ref=shot.id)],
                )
            )
            _event(
                state, f"Read screenshot {k + 1} of {len(shots)}", progress=0.3 + 0.3 * (k + 1) / len(shots)
            )
        return {"screen_steps": steps}

    def video_node(state: State) -> State:
        inp = state["input"]
        path = load_video() if load_video and "video" in usable_modes(inp) else None
        if path is None:
            return {"video_steps": [], "video_loop": None}
        from ..services.video import fmt_time, scan_video

        scan = scan_video(path)
        loop = scan.loop
        found = f", a {loop.length}-step loop repeated {loop.repeats} times" if loop else ""
        _event(state, f"Found {len(scan.keyframes)} key moments in the recording{found}", progress=0.62)
        steps: list[DraftStep] = []
        for k, kf in enumerate(scan.keyframes):
            ref = f"t={fmt_time(kf.start_sec)}"
            images, boxes = _marked([kf.image], detect)
            user = "\n".join(
                [
                    f"Image ref: {ref}",
                    f"Keyframe from the screen recording, {fmt_time(kf.start_sec)}–{fmt_time(kf.end_sec)}"
                    + (f" (screen {k + 1} of the {loop.length}-screen routine)" if loop else ""),
                    "Employee's note for this image: —",
                    "User annotations: —",
                    f"Detector boxes (OmniParser): {boxes}",
                ]
            )
            v = llm(
                VisionAnalysis,
                get_prompt("wmw", "vision", version=1),
                images,
                module="wmw",
                route="analysis_vision",
                effort="medium",
                user=user,
            ).output
            assert isinstance(v, VisionAnalysis)
            seconds = (
                loop.step_seconds[k]
                if loop and k < len(loop.step_seconds)
                else round(kf.end_sec - kf.start_sec, 1)
            )
            steps.append(
                DraftStep(
                    description=v.likely_action,
                    application=v.application,
                    certainty="observed",
                    confidence=v.confidence,
                    evidence=[
                        WorkflowEvidence(source="video", ref=ref, start_sec=kf.start_sec, end_sec=kf.end_sec)
                    ],
                    estimated_seconds=seconds,
                )
            )
            _event(
                state,
                f"Read key moment {k + 1} of {len(scan.keyframes)}",
                progress=0.62 + 0.15 * (k + 1) / len(scan.keyframes),
            )
        return {"video_steps": steps, "video_loop": loop}

    def merge(state: State) -> State:
        steps = merge_sources(
            state.get("video_steps", []), state.get("screen_steps", []), state.get("text_steps", [])
        )
        _event(state, f"Combined evidence into {len(steps)} steps", progress=0.8)
        return {"steps": steps}

    def repetition(state: State) -> State:
        loop = state.get("video_loop")
        if loop is not None:
            return _video_repetition(state.get("steps", []), loop)
        marked, groups = detect_repetitions(state.get("steps", []))
        reps = [
            RepetitionSummary(
                id=g.id,
                loop_length=g.loopLength,
                repeat_count=g.repeatCount,
                step_ids=g.stepIds,
                seconds_per_repetition=g.secondsPerRepetition,
            )
            for g in groups
        ]
        return {"steps": marked, "repetitions": reps}

    def conflicts(state: State) -> State:
        inp = state["input"]
        reps = state.get("repetitions", [])
        found = detect_input_conflicts(
            text_seconds_per_run=inp.manual_seconds_per_run if "text" in usable_modes(inp) else None,
            observed_seconds_per_repetition=reps[0].seconds_per_repetition if reps else None,
            text_frequency_per_day=inp.frequency_per_day if "text" in usable_modes(inp) else None,
            observed_repeats=reps[0].repeat_count if reps else None,
            recording_minutes=round(inp.video.duration_sec / 60) if inp.video and reps else None,
        )
        return {
            "conflicts": [
                InputConflictModel(
                    field=c.field, text_value=c.textValue, observed_value=c.observedValue, message=c.message
                )
                for c in found
            ]
        }

    def finalize(state: State) -> State:
        _event(state, "Analysis finished", "succeeded" if state.get("steps") else "warning", 1.0)
        return {}

    g = StateGraph(State)
    for name, fn in [
        ("gate", gate),
        ("text", text_node),
        ("screenshots", screens_node),
        ("video", video_node),
        ("merge", merge),
        ("repetition", repetition),
        ("conflicts", conflicts),
        ("finalize", finalize),
    ]:
        g.add_node(name, fn)
    g.set_entry_point("gate")
    g.add_conditional_edges("gate", lambda s: "finalize" if s.get("insufficient") else "text")
    g.add_conditional_edges("text", lambda s: "finalize" if s.get("insufficient") else "screenshots")
    g.add_edge("screenshots", "video")
    g.add_edge("video", "merge")
    g.add_edge("merge", "repetition")
    g.add_edge("repetition", "conflicts")
    g.add_edge("conflicts", "finalize")
    g.add_edge("finalize", END)
    return g.compile()


# ------------------------------------------------------------------ UI detector


def annotation_text(annotations: list[Annotation] | None) -> str:
    """Boxes drawn by the user (WBS 4.8.1) as hints: where on the image and what the note says."""
    if not annotations:
        return "—"
    parts = []
    for i, a in enumerate(annotations, 1):
        where = (
            f"box from {a.x:.0%} to {min(a.x + a.w, 1):.0%} across and "
            f"{a.y:.0%} to {min(a.y + a.h, 1):.0%} down the image"
        )
        parts.append(f'[{i}] {where}: "{a.note.strip()}"')
    return "; ".join(parts)


def _marked(images: list[bytes], detect: Detector | None) -> tuple[list[bytes], str]:
    """Number the detected elements on the image (set-of-marks) and describe them for the prompt."""
    from ..vision import ui_detector

    if not images or detect is None:
        return images, "none (detector not available)"
    boxes = detect(images[0])
    if not boxes:
        return images, "none found"
    return [ui_detector.draw_marks(images[0], boxes), *images[1:]], ui_detector.prompt_lines(boxes)


# ------------------------------------------------------------------ video loop


def _video_repetition(steps: list[dict], loop) -> State:
    """The recording already showed the loop: the steps seen in it are one iteration."""
    marked = [dict(s) for s in steps]
    ids: list[str] = []
    for s in marked:
        s.setdefault("repeated", False)
        if any(e.get("source") == "video" for e in s.get("evidence") or []):
            s["repeated"], s["repetitionGroup"] = True, "rep-1"
            ids.append(s["id"])
    if not ids:
        return {"steps": marked, "repetitions": []}
    rep = RepetitionSummary(
        id="rep-1",
        loop_length=len(ids),
        repeat_count=loop.repeats,
        step_ids=ids,
        seconds_per_repetition=loop.seconds_per_repetition,
    )
    return {"steps": marked, "repetitions": [rep]}


# ------------------------------------------------------------------ merge


_STOP = {"the", "a", "an", "it", "in", "into", "to", "and", "of", "on", "from", "then", "this", "that"}
MATCH_THRESHOLD = 0.8


def _keywords(text: str) -> set[str]:
    import re

    return {w for w in re.findall(r"\w+", text.casefold()) if w not in _STOP and len(w) > 1}


def _similar(a: DraftStep, b: DraftStep) -> float:
    """0–1. Same application required; then overlap of key words (|A∩B| / min(|A|,|B|)).

    Word overlap separates "copy invoice date" from "copy invoice number" (0.67) while
    accepting rewordings such as "copy the total, paste it in column D" (1.0).
    """
    if a.application.casefold() != b.application.casefold():
        return 0.0
    ka, kb = _keywords(a.description), _keywords(b.description)
    if not ka or not kb:
        return difflib.SequenceMatcher(None, a.description.casefold(), b.description.casefold()).ratio()
    return len(ka & kb) / min(len(ka), len(kb))


def merge_sources(*sources: list[DraftStep]) -> list[dict]:
    """Merge step lists from several sources into one ordered list.

    The first non-empty source (video > screenshots > text) gives the order; steps from the
    other sources that match a backbone step add their evidence, and unmatched ones are
    inserted after the closest preceding match. A step is observed if any screenshot or video
    evidence supports it.
    """
    lists = [s for s in sources if s]
    if not lists:
        return []
    backbone = [s.model_copy(deep=True) for s in lists[0]]
    for other in lists[1:]:
        last = -1
        used: set[int] = set()  # each backbone step absorbs at most one step per source
        for step in other:
            best_i, best = None, 0.0
            for i, b in enumerate(backbone):
                if i in used:
                    continue
                score = _similar(step, b)
                if score > best:
                    best_i, best = i, score
            if best_i is not None and best >= MATCH_THRESHOLD:
                used.add(best_i)
                b = backbone[best_i]
                b.evidence.extend(step.evidence)
                if step.certainty == "observed" and step.evidence[0].source != "text":
                    b.certainty = "observed"
                b.confidence = max(b.confidence, step.confidence)
                last = best_i
            else:
                backbone.insert(last + 1, step.model_copy(deep=True))
                used = {i + 1 if i > last else i for i in used}
                last += 1
    out = []
    for i, s in enumerate(backbone, start=1):
        d = WorkflowStep(
            id=f"step-{i}",
            order=i,
            description=s.description,
            application=s.application,
            input=s.input,
            output=s.output,
            evidence=s.evidence,
            confidence=s.confidence,
            certainty=s.certainty,
            estimated_seconds=s.estimated_seconds,
        ).dump()
        out.append(d)
    return out


# ------------------------------------------------------------------ entry point


_FIXTURE_SHOT = re.compile(r"shot-(\d+)")


def _bind_fixture_screenshots(data: dict, inp: WorkflowInput) -> None:
    """Point the mock fixture's screenshot evidence (``shot-01``…) at the user's real uploads.

    The fixtures were written against the demo's screenshot ids; uploaded screenshots get their
    own ids, so without this the evidence panel asks for images that don't exist (404). The Nth
    fixture shot maps to the Nth uploaded screenshot; evidence with no matching upload is dropped.
    """
    ids = [s.id for s in inp.screenshots or []]
    for step in data.get("steps") or []:
        kept = []
        for ev in step.get("evidence") or []:
            m = _FIXTURE_SHOT.fullmatch(str(ev.get("ref", ""))) if ev.get("source") == "screenshots" else None
            if m:
                n = int(m.group(1))
                if not 1 <= n <= len(ids):
                    continue
                ev = {**ev, "ref": ids[n - 1]}
            kept.append(ev)
        step["evidence"] = kept


def analyze(
    workflow_id: str,
    inp: WorkflowInput,
    *,
    name: str = "",
    llm: LLM | None = None,
    load_image: ImageLoader | None = None,
    load_video: VideoLoader | None = None,
    detect: Detector | None | Literal["auto"] = "auto",
    mode: str | None = None,
) -> AnalysisResult:
    """Analyse one workflow's inputs. Raises AppError(INSUFFICIENT_DATA) when nothing usable."""
    if not inp.privacy_acknowledged:
        raise stubs.AppError("VALIDATION", "Acknowledge the privacy notice before analysis.")
    combo, key = combination(inp)
    mode = mode or stubs.llm_mode()

    if mode == "mock":
        fixture = "analysis.insufficient.json" if too_thin(inp) else f"analysis.{key}.json"
        data = stubs.load_fixture(fixture)
        data.update(workflowId=workflow_id, combination=combo)
        _bind_fixture_screenshots(data, inp)
        stubs.emit(
            {
                "agent": "workflow_analysis",
                "scope": {"workflowId": workflow_id},
                "action": f"Analysis finished ({combo})",
                "status": "succeeded",
            }
        )
        return AnalysisResult.model_validate(data)

    if detect == "auto":
        from ..vision import ui_detector

        detect = ui_detector.detect_ui if ui_detector.available() else None
    graph = build_graph(llm or complete_structured, load_image, load_video, detect)
    state = graph.invoke({"workflow_id": workflow_id, "name": name, "input": inp})
    steps = state.get("steps", [])
    needs_info = state.get("insufficient", False) or not steps
    return AnalysisResult(
        workflow_id=workflow_id,
        combination=state.get("combo", combo),  # type: ignore[arg-type]
        status="needs_info" if needs_info else "analyzed",
        steps=[] if needs_info else [WorkflowStep.model_validate(s) for s in steps],
        clarification_questions=state.get("questions", [])
        or (["Describe the steps you take, or add more screenshots."] if needs_info else []),
        conflicts=state.get("conflicts", []),
        repetitions=state.get("repetitions", []),
        prompt_version=PROMPT_VERSION,
        origin="ai",
    )
