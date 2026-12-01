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


def test_apply_changes_returns_a_copy():
    df = pd.DataFrame({"d": ["1445/12/09"], "n": ["١٣"]})
    changes = [c for r in registry.all_rules() for col in df.columns for c in r.fn(df, col)]
    out = apply_changes(df, changes)
    assert out.iloc[0].tolist() == ["2024-06-15", "13"]
    assert df.iloc[0].tolist() == ["1445/12/09", "١٣"]
