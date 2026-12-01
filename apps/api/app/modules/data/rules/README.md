# Saudi data rules library (talia_rules)

WBS 3.2.1 · Member 3. Every rule is a pure function `rule(df, column) -> list[Change]`:
it never mutates its input and returns `Change(row, column, before, after, rule_id)` records
(`types.py`). Values a rule cannot fix safely come back as `Finding`s, never guessed.
No LLM is used (plan section 13.3). Rule ids are the `CleaningOperation.rule` values in `contracts/data.ts`,
registered in `registry.py`; `RULES_ENABLED = False` is the "rules off" benchmark baseline.

| Rule id | File | Fixes (IssueType) | Demo A example | Status |
|---|---|---|---|---|
| `normalize_digits` | `digits.py` | `arabic_indic_digits` | `١٣٠٢` → `1302`, `١٬٢٤٠` → `1,240` | Day 1 ✅ |
| `convert_hijri` | `hijri.py` | `mixed_calendar` | `1445/12/09` → `2024-06-15`, `16/6/2024` → `2024-06-16` | Day 1 ✅ |
| `normalize_arabic` | `arabic_normalization.py` | `arabic_normalization` | `مستشفي` → `مستشفى` | Day 2 |
| `map_region` | `regions.py` | `region_name_variant` | `مكه المكرمه`, `Makka` → `Makkah` (02) | Day 2 |
| `map_hospital` | `hospitals.py` | `hospital_name_variant` | `KAH - Makkah` → `H-0117` | Day 2 |
| `drop_aggregate_row` | `aggregate_rows.py` | `aggregate_row` | `المجموع`, `Total` rows | Day 2 |
| `text_to_null` | `missing_values.py` | `missing_as_text` | `-`, `لا يوجد`, `N/A`; ask about `0` | Day 2 |
| `mask_pii` | `pii.py` + `saudi_recognizers.py` | `pii` | `+9665…` → `[MASKED]` | Day 2 |
| `drop_duplicate` | `duplicates.py` | `duplicate` | exact repeated rows | Day 2 |
| — | `fiscal_periods.py` | — | `الربع الثالث ١٤٤٥` → start and end dates | Day 2 |

## Calendar detection (`hijri.py`)

Per value, from the year: 1300–1500 → Hijri (Umm al-Qura via `hijridate`), 1900–2100 → Gregorian.
The ranges do not overlap. Day-first dates (`16/6/2024`, `09/12/1445`) are the Saudi convention.
Invalid dates (`31/2/2024`, `1445/13/01`), out-of-range years and free text are left unchanged and reported.

## Tests

`tests/test_rules_*.py`: target ≥ 40 cases incl. Arabic text. Day 1: 41 (digits, Hijri, registry).
