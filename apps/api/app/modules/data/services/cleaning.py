"""Cleaning engine (WBS 3.4.1 · Member 3).

Turns the issues the profiler found into CleaningOperations, applies only the approved ones to a
COPY of the file, and writes a pandas script that rebuilds the cleaned file exactly.

How it works
------------
1. plan:  the profiler finds the issues. The engine walks the rules in a fixed order (PIPELINE) on a
          working copy and records, for each rule, what it would change.
          - deterministic: the rule is sure (score ≥ 90, a token like "-", a total row). Its changes
            are recomputed from the rule every time, so the script can call the same rule.
          - ambiguous: the rule is not sure (a city in a region column, a hospital code, a 0 that may
            mean "missing"). The suggested cell edits are frozen, and a HumanApprovalRequest is opened.
2. decide: every operation starts "pending". Only "approved" operations are applied.
3. apply:  the same loop as the plan, skipping operations that are not approved.
4. script: the same loop written as Python. Running it on the original file gives the same CSV
           as export_csv (tested in test_cleaning.py).

The original file is never modified: every step works on df.copy() (rules.types.apply_changes).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .. import stubs
from ..rules import hospitals, missing_values, pii, regions, registry
from ..rules.types import Change, apply_changes
from ..schemas import CellChange, CleaningHistoryItem, CleaningOperation, CleaningResult
from . import profiling, session_store

# Order matters: rows that must go (totals, duplicates) first, then values, names, and privacy last.
PIPELINE = ("drop_aggregate_row", "drop_duplicate", "text_to_null", "normalize_digits", "convert_hijri",
            "map_region", "map_hospital", "normalize_arabic", "mask_pii")

# Issue types each rule fixes. normalize_digits also fixes '1,243' (type_mismatch).
ISSUE_TYPES = {"normalize_digits": ("arabic_indic_digits", "type_mismatch")}

MAX_PREVIEW = 200   # cell changes per operation returned to the UI; affectedCells has the full count
DECISIONS = ("approved", "rejected")
UNDO = "pending"   # decision value that undoes an earlier decision
DEFAULT_PROJECT = "default"
APPROVAL_HANDLER = "data.cleaning"   # approvals_bridge.on_cleaning_decided


@dataclass
class Step:
    """One CleaningOperation plus what the engine needs to replay it."""

    id: str
    rule: str
    kind: str                     # deterministic | ambiguous
    issue_id: str
    title: str
    columns: list[str] | None     # None = row rule (whole table)
    edits: list[Change] = field(default_factory=list)   # ambiguous only: frozen cell edits
    question: str | None = None
    decision: str = "pending"
    affected: int = 0
    preview: list[Change] = field(default_factory=list)
    request_id: str | None = None


@dataclass
class Session:
    dataset_id: str
    raw: pd.DataFrame
    steps: list[Step]
    quality_before: float
    source_name: str = "input.csv"
    history: list[CleaningHistoryItem] = field(default_factory=list)
    _after: dict = field(default_factory=dict)   # quality after, cached by the approved set
    project_id: str = DEFAULT_PROJECT
    pii_columns: frozenset[str] = frozenset()     # values in these columns never reach the browser
    core_decisions: dict[str, str] = field(default_factory=dict)   # answers given while not in memory


_SESSIONS: dict[tuple[str, str], Session] = {}   # (project_id, dataset_id)


# ------------------------------------------------------------------ apply (shared by plan, apply, script)

def run_step(step: Step, df: pd.DataFrame) -> list[Change]:
    """The changes one step makes on the current table."""
    if step.kind == "ambiguous":
        return [c for c in step.edits if c.row in df.index]
    rule = registry.get_rule(step.rule)
    columns = None if rule.scope == "row" else [c for c in step.columns or [] if c in df.columns]
    return registry.run_rule(rule, df, columns)


def apply_steps(raw: pd.DataFrame, steps: list[Step], only_approved: bool = True) -> pd.DataFrame:
    """A cleaned COPY of raw. Steps that are not approved are skipped."""
    df = raw.copy()
    for step in steps:
        if only_approved and step.decision != "approved":
            continue
        df = apply_changes(df, run_step(step, df))
    return df


# ------------------------------------------------------------------ plan

def _columns(df: pd.DataFrame, detected: list) -> list[str]:
    used = {c for d in detected for c in d.columns}
    return [c for c in df.columns if c in used]


def _question(kind: str, findings: list[Change], columns: list[str]) -> str:
    pairs = []
    for c in findings:
        pair = f"'{c.before}' → '{c.after}'"
        if pair not in pairs:
            pairs.append(pair)
    sample = ", ".join(pairs[:4]) + (" …" if len(pairs) > 4 else "")
    where = ", ".join(columns)
    if kind == "zero":
        return f"Does 0 in {where} mean 'missing' (empty) or a real zero? Approve = empty."
    return f"{len(findings)} values in {where} match with 70–90% confidence: {sample}. Approve these matches?"


def _ambiguous(rule_id: str, df: pd.DataFrame, columns: list[str]) -> tuple[list[Change], str] | None:
    """Frozen edits + question for what the rule could not decide alone."""
    edits: list[Change] = []
    if rule_id == "text_to_null":
        types = profiling.column_types(df)
        cols = profiling._suspicious_zero_columns(df, types)
        for col in cols:
            edits += [Change(i, col, str(df.at[i, col]), None, rule_id)
                      for i in missing_values.ambiguous_zeros(df, col)]
        return (edits, _question("zero", edits, cols)) if edits else None
    if rule_id == "map_region":
        finder = regions.find_region_questions
    elif rule_id == "map_hospital":
        finder = hospitals.find_hospital_questions
    else:
        return None
    for col in columns:
        edits += [Change(f.row, col, f.value, f.suggestion, rule_id) for f in finder(df, col) if f.suggestion]
    used = [c for c in columns if any(e.column == c for e in edits)]
    return (edits, _question("match", edits, used)) if edits else None


def plan_frame(df: pd.DataFrame, dataset_id: str, directory: pd.DataFrame | None = None,
               source_name: str = "input.csv", project_id: str = DEFAULT_PROJECT) -> Session:
    """Build the operations for a table. `df` is not modified."""
    raw = df.copy()
    types = profiling.column_types(raw)
    detected = profiling.detect_issues(raw, directory, types)
    report = profiling.profile_frame(raw, dataset_id, directory, detected=detected,
                                     project_id=None if project_id == DEFAULT_PROJECT else project_id)
    issue_id = {i.type: i.id for i in report.issues}
    titles = {t: info[2] for t, info in profiling.ISSUE_INFO.items()}

    steps: list[Step] = []
    work = raw.copy()

    def add(rule_id: str, kind: str, issue_type: str, columns, edits=None, question=None) -> None:
        step = Step(f"op_{len(steps) + 1:02d}", rule_id, kind, issue_id[issue_type], titles[issue_type],
                    columns, edits or [], question)
        steps.append(step)

    for rule_id in PIPELINE:
        rule = registry.get_rule(rule_id)
        types_here = ISSUE_TYPES.get(rule_id, (rule.issue_type,))
        present = [d for d in detected if d.type in types_here]
        if not present:
            continue
        first = present[0].type
        columns = None if rule.scope == "row" else _columns(raw, present)
        probe = Step("probe", rule_id, "deterministic", "", "", columns)
        changes = run_step(probe, work)
        if changes:
            add(rule_id, "deterministic", first, columns)
            work = apply_changes(work, changes)
        asked = _ambiguous(rule_id, work, columns or [])
        if asked:
            edits, question = asked
            add(rule_id, "ambiguous", first, sorted({e.column for e in edits}, key=list(raw.columns).index),
                edits, question)
            # The plan assumes yes, so later rules see the table as it would be after approval.
            work = apply_changes(work, [e for e in edits if e.row in work.index])

    session = Session(dataset_id, raw, steps, report.score, source_name, project_id=project_id,
                      pii_columns=frozenset(pii.pii_columns(raw)))
    _fill_previews(session)
    # A plan made again (e.g. after a restart) reuses its open questions and keeps the answers given
    # in the approvals list meanwhile; questions of operations that no longer exist are closed.
    adopted = stubs.adopt_requests(project_id, APPROVAL_HANDLER, "operation_id", dataset_id=dataset_id)
    keep: set[str] = set()
    for step in steps:
        if step.kind != "ambiguous":
            continue
        if step.id in adopted:
            step.request_id, status, _ = adopted[step.id]
            keep.add(step.request_id)
            if status in DECISIONS:
                session.core_decisions[step.id] = status
            continue
        req = stubs.create_request(project_id, step.question or step.title, list(DECISIONS),
                                   on_decide=APPROVAL_HANDLER, operation_id=step.id, rule=step.rule,
                                   dataset_id=dataset_id)
        step.request_id = req.id
        keep.add(req.id)
    stubs.close_open_requests(project_id, APPROVAL_HANDLER, keep=frozenset(keep), dataset_id=dataset_id)
    stubs.emit(project_id, "cleaning", "cleaning plan ready", operations=len(steps),
               ambiguous=sum(s.kind == "ambiguous" for s in steps))
    return session


def _fill_previews(session: Session) -> None:
    """Changes of every step when all are approved (what the UI shows before deciding)."""
    df = session.raw.copy()
    for step in session.steps:
        changes = run_step(step, df)
        step.affected = len(changes)
        step.preview = changes[:MAX_PREVIEW]
        df = apply_changes(df, changes)


# ------------------------------------------------------------------ script

def generate_script(session: Session, input_name: str | None = None, output_name: str = "cleaned.csv") -> str:
    """A runnable pandas script with the approved operations, in the engine's order."""
    src = input_name or session.source_name
    lines = [
        '"""Generated by the Tali\'a cleaning engine (WBS 3.4.1).',
        "",
        f"Dataset: {session.dataset_id}. Approved operations only; rejected and pending ones are listed",
        "as comments. Run from apps/api:  python cleaning_script.py <input> <output>",
        '"""',
        "import sys",
        "",
        "import pandas as pd",
        "",
        "from app.modules.data.rules import registry",
        "from app.modules.data.rules.types import Change, apply_changes",
        "",
        f"IN = sys.argv[1] if len(sys.argv) > 1 else {src!r}",
        f"OUT = sys.argv[2] if len(sys.argv) > 2 else {output_name!r}",
        "",
        "if IN.lower().endswith((\".xlsx\", \".xls\")):",
        "    df = pd.read_excel(IN, dtype=str, keep_default_na=False)",
        "else:",
        "    df = pd.read_csv(IN, dtype=str, keep_default_na=False, encoding=\"utf-8-sig\")",
        "df.index = range(1, len(df) + 1)   # row 1 = first data row",
        "",
        "",
        "def run(rule_id, columns=None):",
        "    global df",
        "    rule = registry.get_rule(rule_id)",
        "    cols = None if rule.scope == \"row\" else [c for c in columns if c in df.columns]",
        "    df = apply_changes(df, registry.run_rule(rule, df, cols))",
        "",
        "",
        "def edit(rule_id, cells):",
        "    global df",
        "    df = apply_changes(df, [Change(r, c, None, after, rule_id) for r, c, after in cells if r in df.index])",
        "",
        "",
    ]
    for step in session.steps:
        head = f"# {step.id} · {step.rule} · {step.kind} · {step.title}"
        if step.decision != "approved":
            lines += [f"{head}  [skipped: {step.decision}]", ""]
            continue
        lines.append(head)
        if step.kind == "deterministic":
            args = "" if step.columns is None else f", {step.columns!r}"
            lines.append(f"run({step.rule!r}{args})")
        else:
            lines.append(f"edit({step.rule!r}, [")
            lines += [f"    ({c.row}, {c.column!r}, {c.after!r})," for c in step.edits]
            lines.append("])")
        lines.append("")
    lines += ["df.to_csv(OUT, index=False, encoding=\"utf-8-sig\")", "print(f\"{len(df)} rows written to {OUT}\")", ""]
    return "\n".join(lines)


# ------------------------------------------------------------------ result, decisions, export

def _quality_after(session: Session) -> float:
    key = tuple(s.id for s in session.steps if s.decision == "approved")
    if not key:
        return session.quality_before
    if key not in session._after:
        cleaned = apply_steps(session.raw, session.steps)
        try:
            session._after[key] = profiling.profile_frame(cleaned, session.dataset_id).score or 0.0
        except ValueError:   # EMPTY_DATASET
            session._after[key] = 0.0
    return session._after[key]


def to_result(session: Session, origin: str = "computed") -> CleaningResult:
    ops = [CleaningOperation(id=s.id, issue_id=s.issue_id, title=s.title, rule=s.rule, kind=s.kind,
                             affected_cells=s.affected, decision=s.decision, question=s.question,
                             code=_code(s))
           for s in session.steps]
    changes = [CellChange(row=c.row, column=c.column, before=_shown_before(s, c, session.pii_columns),
                          after=_shown_after(s, c, session.pii_columns), operation_id=s.id)
               for s in session.steps for c in s.preview]
    return CleaningResult(dataset_id=session.dataset_id, operations=ops, changes=changes,
                          quality_before=session.quality_before, quality_after=_quality_after(session),
                          script=generate_script(session), history=list(session.history), origin=origin)


HIDDEN = "•••"


def _shown_before(step: Step, change: Change, pii_columns: frozenset[str] = frozenset()) -> str:
    """Value shown in the UI before the change: personal data is never sent to the browser,
    whatever the step (digits or missing-value fixes also touch personal columns)."""
    if change.before is None:
        return ""
    return HIDDEN if step.rule == "mask_pii" or change.column in pii_columns else str(change.before)


def _shown_after(step: Step, change: Change, pii_columns: frozenset[str] = frozenset()):
    """Value shown after the change; the masked token is safe, any other personal value is hidden."""
    if change.after is None or step.rule == "mask_pii" or change.column not in pii_columns:
        return change.after
    return HIDDEN


def _code(step: Step) -> str:
    if step.kind == "ambiguous":
        return f"edit({step.rule!r}, [...{len(step.edits)} cells])"
    return f"run({step.rule!r})" if step.columns is None else f"run({step.rule!r}, {step.columns!r})"


def session_for(dataset_id: str, project_id: str = DEFAULT_PROJECT) -> Session:
    """The cleaning session of a dataset with a file in one project; planned on first use.

    Keyed by project too: the same demo dataset in two projects has two independent sessions.
    KeyError if the dataset has no file.
    """
    key = (project_id, dataset_id)
    if key not in _SESSIONS:
        path = profiling.DATASET_FILES[dataset_id]
        session = plan_frame(profiling.read_table(path), dataset_id, source_name=Path(path).name,
                             project_id=project_id)
        state = session_store.load("cleaning", key)
        _restore(session, state)   # decisions made on the page before a restart
        # Answers given in the approvals list while the session was not in memory: applied unless the
        # page decided (or undid) that operation itself.
        touched = {h.get("operationId") for h in (state or {}).get("history") or []}
        by_id = {s.id: s for s in session.steps}
        late = [(op, d) for op, d in session.core_decisions.items()
                if op not in touched and by_id[op].decision == UNDO]
        if late:
            decide(session, late, notify=False)
        _SESSIONS[key] = session
    return _SESSIONS[key]


def _restore(session: Session, state: dict | None) -> None:
    if not state:
        return
    known = {s.id for s in session.steps}
    pairs = [(op, d) for op, d in (state.get("decisions") or {}).items() if op in known and d in DECISIONS]
    if pairs:
        decide(session, pairs, notify=False)   # core already has them
    session.history = [CleaningHistoryItem.model_validate(h) for h in state.get("history") or []]
    _save(session)


def _save(session: Session) -> None:
    session_store.save("cleaning", (session.project_id, session.dataset_id), {
        "project_id": session.project_id, "dataset_id": session.dataset_id,
        "at": datetime.now(timezone.utc).isoformat(),
        "decisions": {s.id: s.decision for s in session.steps if s.decision != UNDO},
        "history": [h.model_dump(mode="json", by_alias=True) for h in session.history]})


def decide(session: Session, decisions: list[tuple[str, str]], notify: bool = True) -> Session:
    """Record decisions. ValueError for an unknown operation or decision (nothing is changed then).

    notify=False: the approval request already has this answer (replayed after a restart), so core
    is not told again.

    "pending" is the undo (cleaning studio, 3.4.2): the operation goes back to pending and the
    history records "undone".
    """
    by_id = {s.id: s for s in session.steps}
    for op_id, decision in decisions:
        if op_id not in by_id:
            raise ValueError(f"unknown operation {op_id!r}")
        if decision not in (*DECISIONS, UNDO):
            raise ValueError(f"decision must be one of {(*DECISIONS, UNDO)}")
    now = datetime.now(timezone.utc).isoformat()
    for op_id, decision in decisions:
        step = by_id[op_id]
        step.decision = decision
        logged = "undone" if decision == UNDO else decision
        session.history.append(CleaningHistoryItem(at=now, operation_id=op_id, decision=logged))
        if notify and step.request_id and decision != UNDO:
            stubs.decide(step.request_id, decision)
    stubs.emit(session.project_id, "cleaning", "decisions saved", count=len(decisions))
    _save(session)
    return session


def cleaned_frame(session: Session) -> pd.DataFrame:
    return apply_steps(session.raw, session.steps)


def export_csv(session: Session) -> bytes:
    """Cleaned CSV, UTF-8 with BOM (Excel opens Arabic correctly)."""
    return cleaned_frame(session).to_csv(index=False).encode("utf-8-sig")


def reset(dataset_id: str | None = None) -> None:
    """Forget sessions (tests)."""
    if dataset_id is None:
        _SESSIONS.clear()
    else:
        for key in [k for k in _SESSIONS if k[1] == dataset_id]:
            del _SESSIONS[key]

