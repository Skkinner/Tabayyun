# Error inventory · real Saudi files

WBS 3.1.3 · Member 3. Every real file saved in `apps/api/data/real/` gets one row here.
Goal: 10–15 files, each with its source URL, licence note and the error types found in it.
Error types use the same names as `IssueType` in `contracts/data.ts`.

Status (Wed 2 Dec): 6 files from 3 publishers + 1 edge case (tiny file). Every row has a test in
`apps/api/app/modules/data/tests/test_rules_real_files.py`. Target 10–15: the rest by Thu.

## Where to download

| # | Source | Link | What to look for |
|---|---|---|---|
| 1 | Saudi Open Data Platform | https://open.data.gov.sa/ar/home | CSV/XLSX from health, municipal, education and transport entities |
| 2 | GASTAT · Hajj statistics | https://www.stats.gov.sa/en/w/hajj-statistics | Pilgrims by year and origin (also used to check `hajj_stats.csv`) |
| 3 | MOH Statistical Yearbook | https://www.moh.gov.sa/en/Ministry/Statistics/book/Pages/default.aspx | PDF and Excel tables with total rows and region names |
| 4 | Saudi regions, cities, districts | https://github.com/homaily/Saudi-Arabia-Regions-Cities-and-Districts | Reference list for place-name matching (not a messy file) |

Tip: prefer files that mix Arabic and English, Hijri years, or have total rows. Keep the original file untouched; never edit it by hand.

## Inventory

| # | File (in `data/real/`) | Source URL | Licence note | Rows × cols | Error types found | Notes |
|---|---|---|---|---|---|---|
| 1 | `moh_hospitals_beds_by_branch.csv` | https://open.data.gov.sa/ar/datasets/view/217b14c5-6c34-4e32-b4f3-9f4791fb18f3 | Saudi Open Data Licence · publisher: Ministry of Health | 2 header rows + 20 data rows + 1 total × 11 | `aggregate_row`, `region_name_variant`, `type_mismatch` | Total row sums correctly (safe to drop). "The Holy Capital" = Makkah. Jeddah, Taif, Qunfudah, Bishah, Al Ahsa, Hafr Al Batin, Qurayyat are health branches inside regions, not regions. Years as columns (`2020G`…`2024G`), two-level header. 2020–2022 values identical in most rows (possible copy-forward). |
| 2 | `hajj_admissions_by_region.csv` | https://open.data.gov.sa/ar/datasets/view/38d86e57-c75f-4426-ace9-851fe0942a58 | Saudi Open Data Licence · publisher: Ministry of Health | 1 header + 4 data rows + 1 total × 6 | `mixed_calendar`, `aggregate_row`, `region_name_variant`, `missing_as_text`, `type_mismatch` | Hajj seasons 1440H–1444H. Header cells hold both calendars on two lines (`"1440H\n(2019G)"`). Mena and Arafat/Muzdalifah are holy sites inside Makkah region; spellings "Mena", "Mozdalifah". 1441H is all `0` (COVID season): real zero or not recorded? Ambiguous → must go to the human, same as the `text_to_null` question in Demo A. |
| 3 | `hajj_heat_exhaustion_by_region.csv` | https://open.data.gov.sa/ar/datasets/view/ddac414c-2ea1-4825-9790-c26260e45ec0 | Saudi Open Data Licence · publisher: Ministry of Health | 1 header + 4 data rows + 1 total × 6 | `mixed_calendar`, `aggregate_row`, `region_name_variant`, `missing_as_text`, `type_mismatch` | Same layout as file 2 but seasons 1441H–1445H (window shifted by one year → join on season, not on column position). 1441H all `0` again. The portal lists this dataset 3 times with title variants "الارهاق" / "الإرهاق" (`arabic_normalization` in metadata). |
| 4 | `srca_ambulance_points_by_region.csv` | https://open.data.gov.sa/ar/datasets/view/31a82e47-e423-4691-98d7-02d42d928598 | Saudi Open Data Licence · publisher: Saudi Red Crescent Authority | title row + header + 13 regions + 1 total × 7 | `aggregate_row`, `region_name_variant` | First Arabic file. Title row above the header (read with header=1). Region names in Arabic, all 13 recognised; "عسير " and "الإجمالي " carry a trailing space. Serial-number column "م". Total row label sits in the region column; sums 505–520 are correct. |
| 5 | `srca_medical_evacuation_centers_2025.csv` | https://open.data.gov.sa/ar/datasets/view/4aa93ed0-3ebe-4e4c-a3b8-e5d838b77ca1 | Saudi Open Data Licence · publisher: Saudi Red Crescent Authority | title row + header + 5 sectors + 1 total × 5 | `aggregate_row`, `type_mismatch` | Percentages stored as text ("98.37%"), calls with separators ("1,286,809"). Header typo "الحاالت" and trailing space "المنطقة ". Uses 5 SECTORS (الوسطى، الشرقية …), not the 13 regions: "الشرقية" here must not become Eastern Province. **Data error:** the accuracy total 98.59% is neither the mean (96.99%) nor the call-weighted mean (97.26%); calls total is correct. |
| 6 | `mewa_dams_by_governorate_2025_2026.csv` | open.data.gov.sa (MEWA, "Number of Operated Dams by City and Purpose") | Saudi Open Data Licence · publisher: Ministry of Environment, Water and Agriculture | 331 rows × 6 | `arabic_normalization`, `region_name_variant` | Same governorates spelled differently in 2025 and 2026: "احد رفيده" / "أحد رفيدة", "رجال المع" / "رجال ألمع", "خميس  مشيط" (double space), " يدمة" (leading space), ه/ة, ى/ي (23 fixed by normalize_arabic). Not fixable by rules: "ضرما" / "ضرماء" (missing letter), "ابها (مقر الإمارة)" / "أبها" (extra words). 2026 puts governorates in the region column ("الطائف", "جدة", "الأفلاج"). **Data error:** "حفر الباطن" is under "الرياض" in 2026 but under "الشرقية" in 2025 (it is in the Eastern Province), caught by `region_conflicts`. Multi-value category "شرب - ري - حماية". |
| + | `trainees_q3_2025_tiny.csv` | open.data.gov.sa ("Number of trainees Q3 2025") | Saudi Open Data Licence | 1 row × 3 | `arabic_normalization` (not fixable) | Edge case, not counted in the 10–15. One data row → profiling warns INSUFFICIENT_DATA. Typo "اماة عسير" for "أمانة عسير" (missing letter). The quarter is only in the file name, not in the data. |
| 7 |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |
| 9 |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |

No file contains personal data (names, IDs, phones): all are aggregated counts.

## Error types checklist

- [x] `mixed_calendar` Hijri and Gregorian dates, or day-first dates (files 2, 3)
- [ ] `arabic_indic_digits` ١٢٣ instead of 123 (not seen yet: all three files use Western digits)
- [x] `region_name_variant` the same region written several ways (files 1, 2, 3)
- [ ] `hospital_name_variant` the same facility written several ways (not seen yet; governorate spellings in file 6 are the same problem)
- [x] `arabic_normalization` أ/إ/ا, ة/ه, ى/ي differences (portal titles of file 3, governorates in file 6)
- [x] `aggregate_row` المجموع / Total / الإجمالي inside the data (files 1–5)
- [x] `missing_as_text` "-", "لا يوجد", "N/A", ambiguous 0 (files 2, 3: 1441H zeros)
- [ ] `duplicate` repeated rows (not seen as rows; file 1 has repeated values across years)
- [x] `type_mismatch` numbers stored as text ("1,240", "98.37%") (files 1, 2, 3, 5)
- [ ] `pii` national IDs, mobiles, emails, names (none: aggregated files)
- [x] New type not in the list → see below

## Findings the rules do not cover yet

These shapes appear in all three real files. They are table-layout problems, not cell problems, so they do not need a new `IssueType`. Discuss with Member 1 before any contracts change.

| # | Finding | Example | Proposed handling |
|---|---|---|---|
| 1 | Year suffix `H` / `G` | `1440H`, `2020G` | Extend `rules/hijri.py` to accept a trailing `H`/`G` (Wed) |
| 2 | One header cell holds both calendars on two lines | `"1440H\n(2019G)"` | Parse the Hijri part, keep the Gregorian part as a check |
| 3 | Thousands separator in numbers | `"8,707"` | Add to `type_mismatch` detection; strip `,` before casting |
| 4 | Wide layout: years as columns | `2020G … 2024G` | Reshape to long (`season`, `value`) before integration |
| 5 | Two-level header | row 1 = year, row 2 = Hospitals/Beds | Flatten to `2020_hospitals`, `2020_beds` |
| 6 | Sub-region place names | Jeddah, Taif, Mena, Arafat | Map to parent region in `rules/reference` (Makkah) |
| 7 | Different season windows across files | 1440–1444 vs 1441–1445 | Integration joins on season value, flags non-overlap |
| 8 | Title row above the header | "نقاط الانطلاق الإسعافية في المملكة …" | Read with `header=1`; detect a first row with one filled cell |
| 9 | Sectors instead of regions | الوسطى، الشرقية، الغربية، الشمالية، الجنوبية | `regions.uses_sectors` → ask, never map "الشرقية" to Eastern Province |
| 10 | Percentages as text, total is not their mean | "98.37%", total 98.59% | `parse_percent`; `verify_total` checks plain and weighted means |
| 11 | A place filed under the wrong region | حفر الباطن under الرياض | `regions.region_conflicts(df, region_col, place_col)` |
| 12 | Spelling differs between years of one file | "احد رفيده" (2025) / "أحد رفيدة" (2026) | `normalize_column` prefers the hamza / taa marbuta spelling |
| 13 | Missing letter or extra words | "ضرما" / "ضرماء", "اماة" / "أمانة", "ابها (مقر الإمارة)" | Not a rule: listed for the user (a human decides) |
