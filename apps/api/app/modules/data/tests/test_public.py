"""public.py: what Member 2 (Discovery) and the dashboard get from the data module."""
import pandas as pd
import pytest

from app.modules.data import public
from app.modules.data.services import cleaning, matching

DS, REF = "ds_er_visits", "ds_hospitals"


@pytest.fixture(autouse=True)
def _fresh():
    cleaning.reset()
    matching.reset()
    yield
    cleaning.reset()
    matching.reset()


def _read(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def test_a_demo_a_project_with_no_cleaning_gets_demo_a(core_db):
    pytest.importorskip("sqlmodel")
    project = core_db("prj_demo_a", demo="A")
    assert public.get_clean_dataset(project).name == "er_visits_model_ready.csv"
    assert public.get_summary(project).origin == "simulated"


def test_a_demo_c_project_with_no_cleaning_gets_none(core_db):
    """Review (Fahad): Demo C got the hospital file, so its feasibility said "needs more data"."""
    pytest.importorskip("sqlmodel")
    project = core_db("prj_demo_c", demo="C")
    assert public.get_clean_dataset(project) is None
    assert public.get_summary(project) is None
    plain = core_db("prj_plain")   # a project with no demo at all
    assert public.get_clean_dataset(plain) is None and public.get_summary(plain) is None


def test_an_unknown_project_gets_none():
    assert public.get_clean_dataset("prj_nobody") is None
    assert public.get_summary("prj_nobody") is None


def test_a_project_gets_its_own_cleaned_table_with_personal_data_masked():
    session = cleaning.session_for(DS, "prj_pub")
    drop = next(s for s in session.steps if s.rule == "drop_aggregate_row")
    cleaning.decide(session, [(drop.id, "approved")])   # mask_pii is NOT approved
    df = _read(public.get_clean_dataset("prj_pub"))
    assert len(df) == len(cleaning.cleaned_frame(session)) < len(session.raw)
    assert set(df["supervisor_mobile"]) <= {"[MASKED]", ""}   # masked anyway on the way out
    other = cleaning.session_for(DS, "prj_other")   # another project: its own, untouched table
    assert len(_read(public.get_clean_dataset("prj_other"))) == len(other.raw)


def test_integration_adds_the_reference_columns_unless_skipped():
    cleaning.session_for(DS, "prj_pub")
    link = matching.session_for("prj_pub", DS, REF)
    df = _read(public.get_clean_dataset("prj_pub"))
    assert "hospital_id" in df.columns and any(c.startswith("ref_") for c in df.columns)
    matching.set_skipped(link, True)
    assert "hospital_id" not in _read(public.get_clean_dataset("prj_pub")).columns


def test_summary_is_computed_for_the_project():
    session = cleaning.session_for(DS, "prj_pub")
    ops = cleaning.to_result(session).operations
    cleaning.decide(session, [(ops[0].id, "approved")])
    matching.session_for("prj_pub", DS, REF)
    summary = public.get_summary("prj_pub")
    assert summary.origin == "computed" and summary.project_id == "prj_pub"
    assert summary.operations_pending == len(ops) - 1 and summary.matched_count > 0
    assert summary.rows == len(cleaning.cleaned_frame(session)) and summary.issues
