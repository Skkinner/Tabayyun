"""Matching service (WBS 3.5.1 · Member 3).

Links the values of one column of a dataset (left) to the records of a reference table (right) and
returns an IntegrationResult: one DatasetMatch per distinct left value, plus a merged preview.

Two engines, chosen by the size of the reference table:
  reference list (≤ SPLINK_MIN_ROWS rows, e.g. 46 hospitals)
      names normalized with the rules library (normalize_arabic), then
      exact name / id / alias  →  short code + city ("KAH - Makkah")  →  RapidFuzz token ratio.
      This is rules/hospitals.match_hospital, so cleaning and integration agree.
  record linkage (larger tables)
      Splink probabilistic linkage when Splink is installed (`uv sync --extra ml`); without it, the
      same fuzzy scoring on blocked candidates (first letter of the normalized name), so it still
      runs on a laptop. Which one ran is in `engine`.

Confidence bands (plan §3.5.1):  ≥ 0.90 auto · 0.70–0.90 needs_review · < 0.70 unmatched.
Every needs_review match opens an approval request (stubs.create_request until core approvals).
Decisions (accepted / rejected) are kept per project; the merged preview uses auto + accepted only.
Inputs are never modified.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from .. import stubs
from ..rules import fuzzy, hospitals, pii
from ..rules.arabic_normalization import normalize_arabic
from ..rules.types import is_blank
from ..schemas import DatasetMatch, IntegrationResult, JoinKey
from . import cleaning, session_store

AUTO = 0.90
REVIEW = 0.70
SPLINK_MIN_ROWS = 1000
PREVIEW_ROWS = 10
DECISIONS = ("accepted", "rejected")
APPROVAL_HANDLER = "data.matching"   # approvals_bridge.on_match_decided

# Reference tables known to the module (the client's hospital directory for Demo A).
REFERENCE_FILES: dict[str, Path] = {"ds_hospitals": hospitals.DEFAULT_DIRECTORY}
REFERENCE_KEY = {"ds_hospitals": ("hospital", "hospital_id", "name_en")}  # left column, right id, right name


def band(confidence: float) -> str:
    """auto | needs_review | unmatched for a 0–1 confidence."""
    if confidence >= AUTO:
        return "auto"
    if confidence >= REVIEW:
        return "needs_review"
    return "unmatched"


@dataclass
class Link:
    left_value: str
    right_key: str | None
    confidence: float          # 0–1
    method: str                # exact | code | fuzzy
    rows: int = 0              # left rows with this value


# ------------------------------------------------------------------ engines

def link_reference(values: list[str], right: pd.DataFrame) -> list[Link]:
    """Small reference list (hospital directory): the rules library's hospital matcher."""
    index = hospitals._Index(right)
    links = []
    for v in values:
        m = hospitals.match_hospital(v, _index=index)
        method = m.method if m.method != "none" else "fuzzy"
        links.append(Link(v, m.hospital_id, round(m.score / 100, 2), method))
    return links


def _splink_available() -> bool:
    try:
        import splink  # noqa: F401
    except ImportError:
        return False
    return True


def link_records(values: list[str], right: pd.DataFrame, id_col: str, name_col: str) -> tuple[list[Link], str]:
    """Large table: Splink when installed, else blocked fuzzy scoring. Returns (links, engine)."""
    if _splink_available():  # pragma: no cover - needs the ml extra
        return _link_splink(values, right, id_col, name_col), "splink"
    blocks: dict[str, dict[str, str]] = {}
    exact: dict[str, str] = {}
    for _, r in right.iterrows():
        key = normalize_arabic(str(r[name_col]))
        if key:
            exact.setdefault(key, str(r[id_col]))
            blocks.setdefault(key[0], {})[str(r[id_col])] = key
    links = []
    for v in values:
        key = normalize_arabic(v)
        if key in exact:
            links.append(Link(v, exact[key], 1.0, "exact"))
            continue
        best, score = fuzzy.best_match(key, blocks.get(key[:1], {})) if key else (None, 0.0)
        links.append(Link(v, best if score >= REVIEW * 100 else None, round(score / 100, 2), "fuzzy"))
    return links, "blocked-fuzzy"


def _link_splink(  # pragma: no cover - needs the ml extra
    values: list[str], right: pd.DataFrame, id_col: str, name_col: str
) -> list[Link]:
    """Splink 4 (DuckDB): one comparison on the normalized name, Jaro-Winkler levels, EM-trained."""
    import splink.comparison_library as cl
    from splink import DuckDBAPI, Linker, SettingsCreator, block_on

    left = pd.DataFrame({"unique_id": range(len(values)), "name": [normalize_arabic(v) for v in values]})
    rgt = pd.DataFrame({"unique_id": right[id_col].astype(str), "name": right[name_col].map(normalize_arabic)})
    settings = SettingsCreator(
        link_type="link_only",
        comparisons=[cl.JaroWinklerAtThresholds("name")],
        blocking_rules_to_generate_predictions=[block_on("substr(name, 1, 1)")],
    )
    linker = Linker([left, rgt], settings, db_api=DuckDBAPI())
    linker.training.estimate_u_using_random_sampling(max_pairs=1e5)
    pred = linker.inference.predict(threshold_match_probability=REVIEW).as_pandas_dataframe()
    best = pred.sort_values("match_probability", ascending=False).drop_duplicates("unique_id_l")
    by_left = {int(r.unique_id_l): (str(r.unique_id_r), float(r.match_probability)) for r in best.itertuples()}
    return [Link(v, *by_left.get(i, (None, 0.0)), "fuzzy") for i, v in enumerate(values)]


# ------------------------------------------------------------------ session

@dataclass
class Session:
    project_id: str
    left_dataset_id: str
    right_dataset_id: str
    left: pd.DataFrame
    right: pd.DataFrame
    left_column: str
    right_id: str
    right_name: str
    engine: str
    matches: list[DatasetMatch] = field(default_factory=list)
    requests: dict[str, str] = field(default_factory=dict)   # match id → approval request id
    skipped: bool = False                  # the user chose Skip; kept on rebuilds, undone by set_skipped
    cleaning_key: tuple[str, ...] = ()     # approved cleaning operations the left side was built from
    core_decisions: dict[str, str] = field(default_factory=dict)   # answers given while not in memory


_SESSIONS: dict[tuple[str, str, str], Session] = {}


def integrate_frames(project_id: str, left: pd.DataFrame, right: pd.DataFrame, left_column: str,
                     right_id: str, right_name: str, left_dataset_id: str = "left",
                     right_dataset_id: str = "right") -> Session:
    """Match every distinct value of `left[left_column]` to `right`. Inputs are not modified.

    A run made again reuses the open question of the same pair of values (same file value, same
    reference record) and keeps an answer given in the approvals list meanwhile; every other
    question of an earlier run for these files is closed, so old questions never stay open.
    """
    adopted = stubs.adopt_requests(project_id, APPROVAL_HANDLER, "left_value",
                                   left_dataset_id=left_dataset_id, right_dataset_id=right_dataset_id)
    keep: set[str] = set()
    counts = left[left_column][~left[left_column].map(is_blank)].astype(str).value_counts(sort=False)
    values = list(counts.index)
    if len(right) > SPLINK_MIN_ROWS:
        links, engine = link_records(values, right, right_id, right_name)
    else:
        links, engine = link_reference(values, right), "reference"
    names = dict(zip(right[right_id].astype(str), right[right_name].astype(str)))
    session = Session(project_id, left_dataset_id, right_dataset_id, left.copy(), right.copy(),
                      left_column, right_id, right_name, engine)
    for i, link in enumerate(sorted(links, key=lambda x: (-x.confidence, x.left_value)), start=1):
        status = band(link.confidence) if link.right_key else "unmatched"
        m = DatasetMatch(id=f"m_{i:02d}", left_value=link.left_value,
                         right_value=names.get(link.right_key) if link.right_key else None,
                         right_key=link.right_key if status != "unmatched" else None,
                         confidence=link.confidence, method=link.method, status=status)
        session.matches.append(m)
        if status == "needs_review":
            old = adopted.get(m.left_value)
            if old is not None and old[2].get("right_key") == m.right_key and old[2].get("match_id") == m.id:
                session.requests[m.id] = old[0]
                keep.add(old[0])
                if old[1] in ("approved", "rejected"):
                    session.core_decisions[m.id] = "accepted" if old[1] == "approved" else "rejected"
                continue
            question = f"Is '{m.left_value}' the same as '{m.right_value}' ({m.right_key})?"
            req = stubs.create_request(project_id, question, list(DECISIONS), agent="matching",
                                       on_decide=APPROVAL_HANDLER, match_id=m.id, confidence=m.confidence,
                                       left_value=m.left_value, right_key=m.right_key,
                                       left_dataset_id=left_dataset_id, right_dataset_id=right_dataset_id)
            session.requests[m.id] = req.id
            keep.add(req.id)
    stubs.close_open_requests(project_id, APPROVAL_HANDLER, keep=frozenset(keep),
                              left_dataset_id=left_dataset_id, right_dataset_id=right_dataset_id)
    stubs.emit(project_id, "matching", "integration ready", engine=engine, values=len(values),
               auto=sum(m.status == "auto" for m in session.matches),
               review=sum(m.status == "needs_review" for m in session.matches))
    return session


def decide(session: Session, decisions: list[tuple[str, str]], notify: bool = True) -> Session:
    """accepted / rejected for needs_review matches. ValueError (nothing changed) on a bad id or value.
    notify=False: the approval request already has this answer (replayed after a restart)."""
    by_id = {m.id: m for m in session.matches}
    for mid, decision in decisions:
        if mid not in by_id:
            raise ValueError(f"unknown match {mid!r}")
        if decision not in DECISIONS:
            raise ValueError(f"decision must be one of {DECISIONS}")
        if by_id[mid].status not in ("needs_review", "accepted", "rejected"):
            raise ValueError(f"match {mid!r} is {by_id[mid].status}, nothing to decide")
    for mid, decision in decisions:
        by_id[mid].status = decision
        if notify and mid in session.requests:
            stubs.decide(session.requests[mid], decision)
    stubs.emit(session.project_id, "matching", "match decisions saved", count=len(decisions))
    save_state(session)
    return session


def _key(session: Session) -> tuple[str, str, str]:
    return (session.project_id, session.left_dataset_id, session.right_dataset_id)


def save_state(session: Session) -> None:
    """Columns, skip and decisions (by the file's spelling) on disk, to survive a restart."""
    session_store.save("matching", _key(session), {
        "left_column": session.left_column, "right_column": session.right_name,
        "project_id": session.project_id, "left_dataset_id": session.left_dataset_id,
        "right_dataset_id": session.right_dataset_id, "at": datetime.now(UTC).isoformat(),
        "skipped": session.skipped, "cleaning_key": list(session.cleaning_key),
        "decisions": {m.left_value: m.status for m in session.matches if m.status in DECISIONS}})


def _restore(session: Session, state: dict) -> None:
    """Replay saved decisions after a restart (only when the cleaning they were made on is the same)."""
    if list(session.cleaning_key) == state.get("cleaning_key"):
        saved = state.get("decisions") or {}
        pairs = [(m.id, saved[m.left_value]) for m in session.matches
                 if m.status == "needs_review" and saved.get(m.left_value) in DECISIONS]
        if pairs:
            decide(session, pairs, notify=False)   # core already has them
    session.skipped = bool(state.get("skipped"))


MASK = "[MASKED]"


def merged_frame(session: Session) -> pd.DataFrame:
    """Left rows with the right record's columns added, for auto and accepted matches only.

    Personal-data columns are masked: the merged table can be shown and handed to Member 2.
    """
    keep = {m.left_value: m.right_key for m in session.matches if m.status in ("auto", "accepted")}
    left = session.left.copy()
    for col in pii.pii_columns(left):
        left[col] = left[col].map(lambda v: v if is_blank(v) else MASK)
    left["_key"] = left[session.left_column].map(lambda v: keep.get(str(v)))
    right = session.right.add_prefix("ref_").rename(columns={f"ref_{session.right_id}": "_key"})
    return left.merge(right, on="_key", how="left").rename(columns={"_key": session.right_id})


def set_skipped(session: Session, skipped: bool) -> Session:
    """Skip, or undo a skip (3.5.2). Matches and decisions are kept, so undoing shows them again."""
    if session.skipped != skipped:
        session.skipped = skipped
        action = "integration skipped" if skipped else "integration resumed"
        stubs.emit(session.project_id, "matching", action)
        save_state(session)
    return session


def to_result(session: Session, skipped: bool | None = None) -> IntegrationResult:
    skipped = session.skipped if skipped is None else skipped
    used = {m.left_value for m in session.matches if m.status in ("auto", "accepted")}
    matched_rows = session.left[session.left_column].astype(str).isin(used)
    preview = merged_frame(session)[matched_rows.values].head(PREVIEW_ROWS)
    preview = preview.astype(object).where(preview.notna(), None)
    return IntegrationResult(
        left_dataset_id=session.left_dataset_id, right_dataset_id=session.right_dataset_id,
        join_keys=[JoinKey(left=session.left_column, right=session.right_name)],
        matches=[] if skipped else session.matches,
        matched_count=0 if skipped else sum(m.status in ("auto", "accepted") for m in session.matches),
        unmatched_count=0 if skipped else sum(m.status in ("unmatched", "rejected") for m in session.matches),
        skipped=skipped, merged_preview=[] if skipped else preview.to_dict(orient="records"),
        origin="computed")


def check_columns(left: pd.DataFrame, right: pd.DataFrame, left_column: str, right_column: str) -> None:
    """Column mapping (3.5.2): both columns must exist, and personal data is never a join key."""
    if left_column not in left.columns:
        raise ValueError(f"unknown left column {left_column!r}")
    if right_column not in right.columns:
        raise ValueError(f"unknown reference column {right_column!r}")
    if left_column in pii.pii_columns(left[[left_column]]):
        raise ValueError(f"{left_column!r} holds personal data and cannot be a join key")


def session_for(project_id: str, left_dataset_id: str, right_dataset_id: str,
                left_column: str | None = None, right_column: str | None = None) -> Session:
    """Session for two datasets with files; built on first use. KeyError when one is unknown.

    The left side is the project's CLEANED table (approved operations only), so the merged data
    handed on carries the cleaning.
    left_column / right_column (column mapping): None keeps the current pair, or the suggested one
    for a new session. A different pair, or a change in the approved cleaning, runs the matching
    again and drops the earlier decisions (a Skip is kept).
    ValueError on a column that does not exist or holds personal data.
    """
    key = (project_id, left_dataset_id, right_dataset_id)
    current = _SESSIONS.get(key)
    column, rid, rname = REFERENCE_KEY[right_dataset_id]
    saved = session_store.load("matching", key) if current is None else None   # after a restart
    if saved and not (left_column or right_column):
        column, rname = saved.get("left_column") or column, saved.get("right_column") or rname
    want_left = left_column or (current.left_column if current else column)
    want_right = right_column or (current.right_name if current else rname)
    clean = cleaning.session_for(left_dataset_id, project_id)
    cleaning_key = tuple(s.id for s in clean.steps if s.decision == "approved")
    if (current and (current.left_column, current.right_name) == (want_left, want_right)
            and current.cleaning_key == cleaning_key):
        return current
    left = cleaning.cleaned_frame(clean)
    right = current.right if current else hospitals.load_directory(REFERENCE_FILES[right_dataset_id])
    check_columns(left, right, want_left, want_right)
    session = integrate_frames(project_id, left, right, want_left, rid, want_right,
                               left_dataset_id, right_dataset_id)
    session.cleaning_key = cleaning_key
    session.skipped = current.skipped if current is not None else False
    state = saved or {}
    columns = (state.get("left_column"), state.get("right_column"))
    same_columns = (session.left_column, session.right_name) == columns
    if saved and same_columns:
        _restore(session, saved)
    if current is None:   # first build in this process: answers given in the approvals list meanwhile
        late = [(mid, d) for mid, d in session.core_decisions.items()
                if any(m.id == mid and m.status == "needs_review" for m in session.matches)]
        if late:
            decide(session, late, notify=False)
    _SESSIONS[key] = session
    save_state(session)
    return _SESSIONS[key]


def reset() -> None:
    _SESSIONS.clear()
