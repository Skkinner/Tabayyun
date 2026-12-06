"""Rule mask_pii (WBS 3.2.1 · Member 3).

Personal data is found and masked BEFORE any LLM call (PDPL, risk R06).

A column is personal when:
  - its header names a person: name / اسم / supervisor / patient / مريض ... ("hospital_name" is not), or
  - most of its values are a Saudi ID, a Saudi mobile or an email (saudi_recognizers.py).
Inside other text columns, IDs, mobiles and emails are found one by one and masked in place:
  "اتصل على 0501234567" → "اتصل على [MASKED]"

Masking styles:  "token" (default)  "+966574223512" → "[MASKED]"      (what Demo A expects)
                 "partial"           "1012345678"    → "10******78"    (keeps a hint for checking)
Recall note: person names are found by column header only; a name inside free text is not
detected without Presidio's NER model. That limit is documented, not hidden.
"""
from __future__ import annotations

import re

import pandas as pd

from .arabic_normalization import normalize_arabic
from .saudi_recognizers import _EMAIL, _ID, _MOBILE, find_emails, find_saudi_ids, find_saudi_mobiles, luhn_ok
from .digits import to_western_digits
from .types import Change, Finding, is_blank

RULE_ID = "mask_pii"
MASK = "[MASKED]"

_NAME_HINTS = ("name", "اسم", "supervisor", "مشرف", "patient", "مريض", "employee", "موظف", "doctor", "طبيب")
_NOT_PERSON = ("hospital", "مستشفى", "مستشفي", "facility", "region", "منطقه", "city", "مدينه", "company", "شركه",
               "file", "dataset", "column", "branch", "فرع", "name_en", "name_ar")


def _person_header(column: str) -> bool:
    h = normalize_arabic(str(column))
    return any(k in h for k in _NAME_HINTS) and not any(normalize_arabic(k) in h for k in _NOT_PERSON)


def _kind_of_value(value: str) -> str | None:
    t = to_western_digits(value).strip()
    if find_saudi_ids(t) and len(t) <= 12:
        return "national_id"
    if find_saudi_mobiles(t) and len(re.sub(r"[\s-]", "", t)) <= 14:
        return "phone"
    if find_emails(t) and " " not in t:
        return "email"
    return None


def pii_columns(df: pd.DataFrame, share: float = 0.5) -> dict[str, str]:
    """{column: kind} for columns that hold personal data. kind = name | national_id | phone | email (PiiKind in contracts)."""
    out: dict[str, str] = {}
    for col in df.columns:
        values = [str(v) for v in df[col] if not is_blank(v)]
        kinds = [_kind_of_value(v) for v in values]
        for kind in ("national_id", "phone", "email"):
            if values and kinds.count(kind) / len(values) >= share:
                out[col] = kind
                break
        else:
            if _person_header(col):
                out[col] = "name"
    return out


def _mask_digits(match: str, style: str) -> str:
    if style != "partial":
        return MASK
    digits = re.sub(r"\D", "", to_western_digits(match))
    return digits[:2] + "*" * (len(digits) - 4) + digits[-2:] if len(digits) > 4 else MASK


def _mask_inline(text: str, style: str) -> str:
    t = to_western_digits(text)
    t = _EMAIL.sub(MASK, t)
    t = _MOBILE.sub(lambda m: _mask_digits(m.group(0), style), t)
    t = _ID.sub(lambda m: _mask_digits(m.group(0), style) if luhn_ok(m.group(0)) else m.group(0), t)
    return t if t != to_western_digits(text) else text


def detect_pii(df: pd.DataFrame) -> list[Finding]:
    """Cells with personal data. reason = the PiiKind (name, national_id, phone, email)."""
    cols = pii_columns(df)
    findings: list[Finding] = []
    for col in df.columns:
        for i, v in df[col].items():
            if is_blank(v):
                continue
            text = str(v)
            if col in cols:
                findings.append(Finding(int(i), col, text, cols[col]))
            elif isinstance(v, str) and _mask_inline(text, "token") != text:
                findings.append(Finding(int(i), col, text, _kind_of_value(text) or "inline_pii"))
    return findings


def mask_pii(df: pd.DataFrame, columns: list[str] | None = None, style: str = "token") -> list[Change]:
    """Changes that mask personal data. `columns` limits the columns checked. `df` is not modified."""
    cols = pii_columns(df)
    targets = columns if columns is not None else list(df.columns)
    changes: list[Change] = []
    for col in targets:
        for i, v in df[col].items():
            if is_blank(v):
                continue
            text = str(v)
            if col in cols:
                kind = cols[col]
                after = MASK if kind in ("name", "email") else _mask_digits(text, style)
            elif isinstance(v, str):
                after = _mask_inline(text, style)
            else:
                continue
            if after != text:
                changes.append(Change(int(i), col, text, after, RULE_ID))
    return changes


def pii_status(df: pd.DataFrame) -> str:
    """Dataset.piiStatus before masking: "found" or "none_found"."""
    return "found" if detect_pii(df) else "none_found"
