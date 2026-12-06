"""WBS 5.3.3 · final end-to-end test of the data module on Demo A, through the services the router calls.

quality → cleaning (approve all) → export → schema checks → integration on the cleaned table
(decide all) → merged table → public API for Member 2. One project id throughout (sessions are
per project). Runs without FastAPI or a database, so it runs on every machine.
"""
from __future__ import annotations

import io

import pandas as pd
import pytest

from app.modules.data import public
from app.modules.data.services import cleaning, matching, profiling, validation

DS = "ds_er_visits"
REF = "ds_hospitals"
PROJECT = "prj_flow"


@pytest.fixture()
def fresh():
    cleaning.reset()
    matching.reset()
    yield
    cleaning.reset()
    matching.reset()


def test_the_whole_flow_on_demo_a(fresh):
    raw_bytes = profiling.DATASET_FILES[DS].read_bytes()

    # 1. quality: the profiler finds the Saudi issues and scores the raw file below 100
    report = profiling.profile(DS, PROJECT)
    assert 0 < report.score < 100 and report.issues

    # 2. cleaning: nothing is applied until approved
    session = cleaning.session_for(DS, PROJECT)
    assert all(op.decision == "pending" for op in cleaning.to_result(session).operations)
    cleaning.decide(session, [(op.id, "approved") for op in cleaning.to_result(session).operations])
    result = cleaning.to_result(session)
    assert result.quality_after > result.quality_before

    # 3. export: a CSV with fewer rows (totals and duplicates gone), personal data masked
    cleaned = pd.read_csv(io.BytesIO(cleaning.export_csv(session)), dtype=str, keep_default_na=False,
                          encoding="utf-8-sig")
    assert len(cleaned) < len(profiling.read_table(profiling.DATASET_FILES[DS]))
    for col in ("supervisor_name", "supervisor_mobile"):
        assert set(cleaned[col]) <= {"[MASKED]", ""}   # no name or phone number left

    # 4. schema checks: the raw file fails, the cleaned copy passes
    assert not validation.dataset_schema_report(DS).passed
    assert validation.dataset_schema_report(DS, cleaned=True, project_id=PROJECT).passed

    # 5. integration runs on the CLEANED table: the approved hospital fixes already link every row
    link = matching.session_for(PROJECT, DS, REF)
    assert len(link.left) == len(cleaned)
    review = [m.id for m in link.matches if m.status == "needs_review"]
    matching.decide(link, [(mid, "accepted") for mid in review])
    merged = matching.to_result(link)
    assert merged.matched_count == len(link.matches) and merged.unmatched_count == 0
    assert all(row.get("supervisor_mobile") in (None, matching.MASK) for row in merged.merged_preview)

    # 6. hand-over to Member 2: the public API answers
    assert public.get_clean_dataset(PROJECT) is not None
    assert public.get_summary(PROJECT).project_id == PROJECT

    # the original file never changed
    assert profiling.DATASET_FILES[DS].read_bytes() == raw_bytes
