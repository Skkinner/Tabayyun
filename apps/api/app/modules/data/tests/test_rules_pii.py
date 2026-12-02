"""WBS 3.2.1 · rule mask_pii: Saudi national ID / Iqama, +9665 mobiles, emails, names."""
import pandas as pd
import pytest

from app.modules.data.rules import pii
from app.modules.data.rules.saudi_recognizers import (
    find_emails,
    find_saudi_ids,
    find_saudi_mobiles,
    is_valid_saudi_id,
    luhn_ok,
)


def make_id(first_nine: str) -> str:
    """A valid 10-digit ID: the 10th digit is the Luhn check digit (test data, not a real person)."""
    return next(first_nine + str(d) for d in range(10) if luhn_ok(first_nine + str(d)))


CITIZEN = make_id("100000000")   # starts with 1
RESIDENT = make_id("212345678")  # starts with 2 (Iqama)


def test_valid_ids_pass_and_bad_checksums_fail():
    assert is_valid_saudi_id(CITIZEN) and is_valid_saudi_id(RESIDENT)
    wrong = CITIZEN[:-1] + str((int(CITIZEN[-1]) + 1) % 10)
    assert not is_valid_saudi_id(wrong)
    assert not is_valid_saudi_id("3" + CITIZEN[1:])           # must start with 1 or 2
    assert not is_valid_saudi_id(CITIZEN[:9])                 # 9 digits


def test_id_with_arabic_digits():
    arabic = CITIZEN.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    assert find_saudi_ids(f"رقم الهوية {arabic}") == [CITIZEN]


@pytest.mark.parametrize("text", ["+966574223512", "0501234567", "00966 50 123 4567", "966-55-123-4567"])
def test_saudi_mobiles(text):
    assert len(find_saudi_mobiles(text)) == 1


def test_not_mobiles():
    assert find_saudi_mobiles("1302") == [] and find_saudi_mobiles("0112345678") == []   # landline


def test_emails():
    assert find_emails("contact: razan@example.com") == ["razan@example.com"]


def test_pii_columns_by_header_and_values():
    df = pd.DataFrame({"supervisor_name": ["سارة الشهري"], "supervisor_mobile": ["+966574223512"],
                       "hospital_name": ["مستشفى النور"], "id_no": [CITIZEN], "visits": ["13"]})
    assert pii.pii_columns(df) == {"supervisor_name": "name", "supervisor_mobile": "phone", "id_no": "national_id"}


def test_mask_whole_cells_with_token():
    df = pd.DataFrame({"supervisor_name": ["سارة الشهري"], "supervisor_mobile": ["+966574223512"], "visits": ["13"]})
    changes = pii.mask_pii(df)
    assert [(c.column, c.after, c.rule_id) for c in changes] == [
        ("supervisor_name", "[MASKED]", "mask_pii"), ("supervisor_mobile", "[MASKED]", "mask_pii")]
    assert df.iloc[0, 0] == "سارة الشهري"   # input not modified


def test_mask_partial_keeps_first_and_last_two_digits():
    df = pd.DataFrame({"id_no": [CITIZEN]})
    assert pii.mask_pii(df, style="partial")[0].after == CITIZEN[:2] + "******" + CITIZEN[-2:]


def test_mask_inside_free_text():
    df = pd.DataFrame({"note": ["اتصل على 0501234567 للمتابعة", "لا شيء"]})
    changes = pii.mask_pii(df)
    assert [(c.row, c.after) for c in changes] == [(0, "اتصل على [MASKED] للمتابعة")]


def test_pii_status_uses_contract_values():
    assert pii.pii_status(pd.DataFrame({"mobile": ["0501234567"]})) == "found"
    assert pii.pii_status(pd.DataFrame({"visits": ["13"]})) == "none_found"
