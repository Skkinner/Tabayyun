"""Saudi PII recognizers (WBS 3.2.1 · Member 3).

  National ID / Iqama   10 digits, starts with 1 (citizen) or 2 (resident), Luhn check digit
  Mobile                05XXXXXXXX, 5XXXXXXXX after +966 / 966 / 00966 (spaces and dashes allowed)
  Email                 name@domain.tld

The finders are plain Python (regex + checksum), so they run everywhere and are what pii.py uses.
`build_saudi_recognizers()` wraps the same patterns as Presidio recognizers when presidio-analyzer
is installed (`uv sync --extra modules`), with Arabic and English context words.
Arabic-Indic digits are converted before matching ("١٠١٢٣٤٥٦٧٨").
"""
from __future__ import annotations

import re

from .digits import to_western_digits

ID_PATTERN = r"(?<!\d)[12]\d{9}(?!\d)"
MOBILE_PATTERN = r"(?<![\d+])(?:(?:\+|00)?966[\s-]?|0)5\d(?:[\s-]?\d){7}(?!\d)"
EMAIL_PATTERN = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"

ID_CONTEXT = ["هوية", "الهوية", "رقم الهوية", "السجل المدني", "اقامة", "إقامة", "national id", "iqama", "id number"]
MOBILE_CONTEXT = ["جوال", "الجوال", "هاتف", "رقم الجوال", "mobile", "phone", "tel"]

_ID = re.compile(ID_PATTERN)
_MOBILE = re.compile(MOBILE_PATTERN)
_EMAIL = re.compile(EMAIL_PATTERN)


def luhn_ok(digits: str) -> bool:
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def is_valid_saudi_id(text: str) -> bool:
    t = to_western_digits(str(text)).strip()
    return bool(re.fullmatch(r"[12]\d{9}", t)) and luhn_ok(t)


def find_saudi_ids(text: str) -> list[str]:
    t = to_western_digits(str(text))
    return [m for m in _ID.findall(t) if luhn_ok(m)]


def find_saudi_mobiles(text: str) -> list[str]:
    return _MOBILE.findall(to_western_digits(str(text)))


def find_emails(text: str) -> list[str]:
    return _EMAIL.findall(str(text))


def build_saudi_recognizers() -> list:
    """Presidio PatternRecognizers for SA_NATIONAL_ID and SA_MOBILE. Needs presidio-analyzer."""
    from presidio_analyzer import Pattern, PatternRecognizer

    class SaudiIdRecognizer(PatternRecognizer):
        def validate_result(self, pattern_text: str) -> bool:  # checksum, not just shape
            return is_valid_saudi_id(pattern_text)

    return [
        SaudiIdRecognizer(supported_entity="SA_NATIONAL_ID", patterns=[Pattern("sa_id", ID_PATTERN, 0.5)],
                          context=ID_CONTEXT),
        PatternRecognizer(supported_entity="SA_MOBILE", patterns=[Pattern("sa_mobile", MOBILE_PATTERN, 0.6)],
                          context=MOBILE_CONTEXT),
    ]
