# Saudi data rules library (talia_rules)

WBS 3.2.1 · Member 3. Every rule is a pure function `rule(df, column) -> list[Change]`:
it never mutates its input and returns `Change(row, column, before, after, rule_id)` records
(`types.py`). Values a rule cannot fix safely come back as `Finding`s (with a `suggestion` when
there is a best guess), never guessed. No LLM is used (plan section 13.3).
Rule ids are the `CleaningOperation.rule` values in `contracts/data.ts`, registered in `registry.py`;
`RULES_ENABLED = False` is the "rules off" benchmark baseline.

| Rule id | File | Fixes (IssueType) | Example | Asks the user when |
|---|---|---|---|---|
| `normalize_digits` | `digits.py` | `arabic_indic_digits`, `type_mismatch` | `١٣٠٢` → `1302`, `"8,707"` → `8707` | never |
| `convert_hijri` | `hijri.py` | `mixed_calendar` | `1445/12/09` → `2024-06-15`, `16/6/2024` → `2024-06-16` | invalid date, year only |
| `normalize_arabic` | `arabic_normalization.py` | `arabic_normalization` | `مستشفي` → `مستشفى` (column's most common spelling) | never |
| `map_region` | `regions.py` | `region_name_variant` | `مكه المكرمه`, `Makka`, `The Holy Capital` → `Makkah` | a city or holy site (`Jeddah`, `Mena`), a close spelling |
| `map_hospital` | `hospitals.py` | `hospital_name_variant` | `مستشفي الملك عبدالعزيز` → `H-0117` | a short code (`KAH - Makkah`), a close spelling |
| `drop_aggregate_row` | `aggregate_rows.py` | `aggregate_row` | `المجموع`, `Total` rows removed (row-level) | the total does not equal the sum above it |
| `text_to_null` | `missing_values.py` | `missing_as_text` | `-`, `لا يوجد`, `N/A` → empty | every `0` (zero or missing?) |
| `mask_pii` | `pii.py` + `saudi_recognizers.py` | `pii` | names, IDs, `+9665…` → `[MASKED]` | never |
| `drop_duplicate` | `duplicates.py` | `duplicate` | repeated rows (after normalization) removed | same keys, different counts |
| — | `fiscal_periods.py` | — | `الربع الثالث ١٤٤٥` → 2024-01-13 … 2024-04-09 | — |

Helpers: `fuzzy.py` (RapidFuzz when installed, else difflib), `reference/` (regions and aliases).

## Row-level rules

`drop_aggregate_row` and `drop_duplicate` have `scope = "row"`: call them once per table
(`registry.run_rule`). Their Changes have `column = "*"` and `after = None`, and `apply_changes`
drops those rows from its copy.

## Matching scores (`map_region`, `map_hospital`)

| Score | What happens |
|---|---|
| 100 | exact name or alias (after `normalize_arabic`) → Change |
| 90–99 | close spelling → Change |
| 70–89 | place in a region (80), hospital code (≤ 85), weak spelling → Finding with a suggestion (asked) |
| < 70 | unknown → Finding |

## Calendar detection (`hijri.py`)

Per value, from the year: 1300–1500 → Hijri (Umm al-Qura via `hijridate`), 1900–2100 → Gregorian.
The ranges do not overlap. Day-first dates (`16/6/2024`, `09/12/1445`) are the Saudi convention.
Invalid dates (`31/2/2024`, `1445/13/01`), out-of-range years and free text are left unchanged and reported.
Year labels from real files (`1440H\n(2019G)`, `1445هـ`) are parsed by `parse_year_label`, and
`year_label_consistent` checks that the Gregorian year overlaps the Hijri one.

## PII recall (documented limit)

IDs (with Luhn checksum), mobiles and emails are found by pattern, also inside free text. Person names
are found by column header only (`supervisor_name`, `اسم المريض`); names inside free text need
Presidio's NER model (`build_saudi_recognizers()` plugs our patterns into Presidio when installed).

## Tests

`tests/test_rules_*.py`: 160+ cases incl. Arabic text, the Demo A answer key
(`test_rules_demo_a.py`: every rule checked against `er_visits_errors.csv`, full pipeline → 3,360 rows)
and the real MOH files (`test_rules_real_files.py`, skipped if `data/real/` is empty).
