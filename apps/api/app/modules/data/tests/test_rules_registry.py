"""WBS 3.2.1 · rule registry."""
import pandas as pd
import pytest

from app.modules.data.rules import registry
from app.modules.data.rules.types import apply_changes


def test_registered_ids_are_contract_values():
    assert {r.id for r in registry.all_rules()} <= registry.CONTRACT_RULE_IDS
    assert registry.get_rule("convert_hijri").issue_type == "mixed_calendar"


def test_unknown_rule_id_is_rejected():
    with pytest.raises(ValueError):
        registry.register(registry.Rule("standardize_date", "mixed_calendar", lambda df, c: [], ""))
    with pytest.raises(KeyError):
        registry.get_rule("no_such_rule")


def test_rules_off_switch(monkeypatch):
    monkeypatch.setattr(registry, "RULES_ENABLED", False)
    assert registry.all_rules() == []


def test_all_nine_contract_rules_are_registered():
    assert {r.id for r in registry.all_rules()} == registry.CONTRACT_RULE_IDS
    assert {r.id for r in registry.all_rules() if r.scope == "row"} == {"drop_aggregate_row", "drop_duplicate"}


def test_run_rule_calls_row_rules_once():
    df = pd.DataFrame({"region": ["Makkah", "Makkah", "Total"], "visits": ["5", "5", "10"]})
    rule = registry.get_rule("drop_duplicate")
    assert [c.row for c in registry.run_rule(rule, df)] == [1]


def test_apply_changes_returns_a_copy():
    df = pd.DataFrame({"d": ["1445/12/09"], "n": ["١٣"]})
    changes = [c for r in registry.all_rules() for c in registry.run_rule(r, df)]
    out = apply_changes(df, changes)
    assert out.iloc[0].tolist() == ["2024-06-15", "13"]
    assert df.iloc[0].tolist() == ["1445/12/09", "١٣"]
