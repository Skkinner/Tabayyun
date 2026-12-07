"""Ten synthetic routine recordings with ground-truth labels (WBS 5.4.2). Owner: Member 4.

Each routine is a screen recording of an office task, rendered frame by frame with OpenCV:
every step is a distinct screen (an application window with the field being worked on
highlighted), steps repeat as a loop, and the recording adds the things real recordings have:
an intro before the routine starts, menus that flash for half a second, a blinking caret and a
moving mouse, typing inside a step, sensor-like noise, uneven step durations, an unfinished
last iteration, and one recording with no repetition at all.

The labels (step boundaries, loop length, full repetitions) come from the same specification
that renders the video, so they exist before any analysis runs. They are synthetic: they test
the video pipeline against known truth, not real-world accuracy (see docs/eval-wmw.md).
"""

from __future__ import annotations

import json
import random
from dataclasses import asdict, dataclass, field
from pathlib import Path

W, H, FPS = 640, 360, 2

# Window colours (BGR) per application.
APPS: dict[str, tuple[int, int, int]] = {
    "Outlook": (196, 120, 0),
    "Adobe Reader": (40, 40, 200),
    "Excel": (60, 140, 30),
    "Chrome": (230, 230, 230),
    "Word": (160, 80, 40),
    "SAP": (120, 90, 60),
    "Teams": (150, 80, 100),
    "Notepad": (245, 245, 245),
    "File Explorer": (60, 190, 230),
}


@dataclass
class Step:
    app: str
    action: str
    seconds: float
    region: int  # which part of the window is highlighted (makes steps in one app distinct)


@dataclass
class Routine:
    id: str
    title: str
    steps: list[Step]
    repeats: int
    intro_sec: float = 0.0
    partial_steps: int = 0  # steps of an unfinished extra iteration at the end
    flash_menus: bool = False
    typing: bool = False
    jitter: float = 0.0  # ± seconds of random variation per step
    noise: int = 0  # ± pixel noise (compression-like)
    seed: int = 0


@dataclass
class Label:
    loop: int  # 0 = intro, n = iteration n, -1 = unfinished tail
    step: int
    application: str
    description: str
    start_sec: float
    end_sec: float


@dataclass
class Truth:
    id: str
    title: str
    duration_sec: float
    loop_length: int | None
    full_repeats: int
    seconds_per_repetition: float | None
    labels: list[Label] = field(default_factory=list)


def step(app: str, action: str, seconds: float, region: int) -> Step:
    return Step(app, action, seconds, region)


ROUTINES: list[Routine] = [
    Routine(
        "r01_invoice_entry",
        "Copy invoice fields from PDF to Excel",
        [
            step("Outlook", "Open the next invoice attachment", 4, 0),
            step("Adobe Reader", "Copy the invoice number", 4.5, 1),
            step("Excel", "Paste the invoice number", 4, 2),
            step("Adobe Reader", "Copy the total", 5, 3),
            step("Excel", "Paste the total", 6, 4),
            step("Adobe Reader", "Close the PDF", 4, 5),
        ],
        repeats=5,
    ),
    Routine(
        "r02_leave_requests",
        "Approve leave requests in SAP",
        [
            step("Outlook", "Open the leave request email", 3, 0),
            step("SAP", "Search the employee", 5, 1),
            step("SAP", "Check the leave balance", 4, 3),
            step("SAP", "Approve the request", 3, 5),
        ],
        repeats=6,
        intro_sec=5,
    ),
    Routine(
        "r03_web_form",
        "Enter customer orders into a web portal",
        [
            step("Excel", "Copy the next order row", 3, 0),
            step("Chrome", "Open the new-order form", 3, 1),
            step("Chrome", "Fill in customer and items", 8, 2),
            step("Chrome", "Submit and copy the order number", 4, 4),
            step("Excel", "Paste the order number", 3, 5),
        ],
        repeats=4,
        typing=True,
    ),
    Routine(
        "r04_two_step",
        "Rename scanned files",
        [
            step("File Explorer", "Select the next scan", 2.5, 0),
            step("Notepad", "Copy the new name from the list", 2.5, 1),
        ],
        repeats=12,
    ),
    Routine(
        "r05_long_loop",
        "Prepare a monthly supplier statement",
        [
            step("Outlook", "Open the supplier email", 4, 0),
            step("Adobe Reader", "Read the statement", 6, 1),
            step("Excel", "Find the supplier", 4, 2),
            step("Excel", "Compare the balance", 5, 3),
            step("SAP", "Open the vendor account", 4, 1),
            step("SAP", "Post the difference", 6, 4),
            step("Word", "Write the reconciliation note", 7, 2),
            step("Outlook", "Reply to the supplier", 5, 5),
        ],
        repeats=3,
    ),
    Routine(
        "r06_menus",
        "Update stock levels with menu navigation",
        [
            step("Excel", "Read the next item", 3, 0),
            step("SAP", "Open stock transaction", 4, 2),
            step("SAP", "Enter the counted quantity", 5, 4),
        ],
        repeats=6,
        flash_menus=True,
    ),
    Routine(
        "r07_uneven",
        "Answer support tickets with a template",
        [
            step("Chrome", "Open the next ticket", 3, 0),
            step("Word", "Copy the template answer", 4, 1),
            step("Chrome", "Paste and send the answer", 5, 3),
            step("Teams", "Post the ticket number to the team", 3, 4),
        ],
        repeats=5,
        jitter=1.2,
        seed=7,
    ),
    Routine(
        "r08_partial_tail",
        "Register incoming contracts",
        [
            step("Outlook", "Save the contract attachment", 4, 0),
            step("File Explorer", "Move it to the contracts folder", 3, 2),
            step("Excel", "Add a register row", 5, 3),
        ],
        repeats=5,
        partial_steps=2,
        intro_sec=4,
    ),
    Routine(
        "r09_noisy",
        "Check delivery notes against orders",
        [
            step("Adobe Reader", "Open the delivery note", 4, 0),
            step("SAP", "Open the purchase order", 4, 2),
            step("SAP", "Confirm the received quantity", 5, 5),
        ],
        repeats=6,
        noise=8,
        typing=True,
        seed=3,
    ),
    Routine(
        "r10_no_loop",
        "One-off: set up a new employee",
        [
            step("Outlook", "Read the HR request", 4, 0),
            step("SAP", "Create the employee record", 8, 1),
            step("Teams", "Add to the team channel", 4, 2),
            step("Word", "Fill in the welcome letter", 6, 3),
            step("Outlook", "Send the welcome email", 4, 4),
            step("Excel", "Log the onboarding", 4, 5),
        ],
        repeats=1,
    ),
]


# ------------------------------------------------------------------ rendering

REGIONS = [
    (40, 70, 300, 150),
    (340, 70, 600, 150),
    (40, 170, 300, 250),
    (340, 170, 600, 250),
    (40, 270, 300, 330),
    (340, 270, 600, 330),
]


def _screen(app: str, region: int, iteration: int, typed: int = 0):
    import cv2
    import numpy as np

    img = np.full((H, W, 3), 250, np.uint8)
    color = APPS[app]
    cv2.rectangle(img, (0, 0), (W, 40), color, -1)
    cv2.putText(
        img,
        app,
        (12, 28),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255) if sum(color) < 500 else (0, 0, 0),
        2,
    )
    for i, (x1, y1, x2, y2) in enumerate(REGIONS):
        cv2.rectangle(img, (x1, y1), (x2, y2), (200, 200, 200), 1)
        if i == region:
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 200, 255), -1)
            cv2.putText(
                img, f"#{1000 + iteration}", (x1 + 10, y1 + 35), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1
            )
            if typed:
                cv2.putText(img, "x" * typed, (x1 + 10, y2 - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    return img


def _desktop():
    import numpy as np

    img = np.full((H, W, 3), (90, 60, 30), np.uint8)
    img[H - 30 :, :] = (40, 40, 40)
    return img


def _menu(base):
    import cv2

    img = base.copy()
    cv2.rectangle(img, (60, 40), (260, 220), (255, 255, 255), -1)
    cv2.rectangle(img, (60, 40), (260, 220), (90, 90, 90), 1)
    return img


def _plan(r: Routine) -> tuple[list[tuple[str, int, int, float, int, int]], Truth]:
    """(kind, step index, iteration, seconds, loop no., region) segments + the labels."""
    rng = random.Random(r.seed)
    segs: list[tuple[str, int, int, float, int, int]] = []
    labels: list[Label] = []
    t = 0.0
    if r.intro_sec:
        segs.append(("desktop", -1, 0, r.intro_sec, 0, -1))
        labels.append(Label(0, 0, "Desktop", "Before the routine starts", 0.0, r.intro_sec))
        t = r.intro_sec
    iterations = [(n, len(r.steps)) for n in range(1, r.repeats + 1)]
    if r.partial_steps:
        iterations.append((-1, r.partial_steps))
    loop_starts: list[float] = []
    for loop_no, count in iterations:
        if loop_no > 0:
            loop_starts.append(t)
        for i, st in enumerate(r.steps[:count]):
            secs = max(1.5, st.seconds + (rng.uniform(-r.jitter, r.jitter) if r.jitter else 0))
            secs = round(secs * FPS) / FPS
            segs.append(("step", i, loop_no if loop_no > 0 else r.repeats + 1, secs, loop_no, st.region))
            labels.append(Label(loop_no, i + 1, st.app, st.action, round(t, 2), round(t + secs, 2)))
            t += secs
    per_rep = None
    if r.repeats > 1:
        spans = [b - a for a, b in zip(loop_starts, loop_starts[1:], strict=False)]
        per_rep = round(sum(spans) / len(spans), 2) if spans else None
    truth = Truth(
        id=r.id,
        title=r.title,
        duration_sec=round(t, 2),
        loop_length=len(r.steps) if r.repeats > 1 else None,
        full_repeats=r.repeats if r.repeats > 1 else 0,
        seconds_per_repetition=per_rep,
        labels=labels,
    )
    return segs, truth


def render(r: Routine, out_dir: Path) -> tuple[Path, Truth]:
    """Write <id>.mp4 and <id>.labels.json into out_dir; labels are written first."""
    import cv2
    import numpy as np

    segs, truth = _plan(r)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{r.id}.labels.json").write_text(json.dumps(asdict(truth), indent=2), encoding="utf-8")

    rng = np.random.default_rng(r.seed)
    path = out_dir / f"{r.id}.mp4"
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    try:
        frame_no = 0
        for kind, idx, iteration, secs, _loop, region in segs:
            n = int(round(secs * FPS))
            for k in range(n):
                if kind == "desktop":
                    img = _desktop()
                else:
                    st = r.steps[idx]
                    typed = min(12, k) if r.typing and k > 0 else 0
                    img = _screen(st.app, region, iteration, typed)
                    # A menu flashes for one frame (0.5 s) at the start of each step after the first.
                    if r.flash_menus and k == 0 and frame_no > 0:
                        img = _menu(img)
                # Blinking caret and a moving mouse pointer: small, should never split a step.
                if (frame_no // 1) % 2 == 0:
                    cv2.line(img, (W - 40, H - 20), (W - 40, H - 8), (0, 0, 0), 1)
                mx, my = 100 + (frame_no * 7) % 400, 200 + (frame_no * 3) % 100
                cv2.fillConvexPoly(img, np.array([[mx, my], [mx + 8, my + 10], [mx + 3, my + 10]]), (0, 0, 0))
                if r.noise:
                    img = np.clip(
                        img.astype(np.int16) + rng.integers(-r.noise, r.noise + 1, img.shape), 0, 255
                    ).astype(np.uint8)
                vw.write(img)
                frame_no += 1
    finally:
        vw.release()
    return path, truth


def render_all(out_dir: Path) -> list[tuple[Path, Truth]]:
    return [render(r, out_dir) for r in ROUTINES]
