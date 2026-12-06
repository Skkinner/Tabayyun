# Error inventory · real Saudi files

WBS 3.1.3 · Member 3. Every real file saved in `apps/api/data/real/` gets one row here.
Goal: 10–15 files, each with its source URL, licence note and the error types found in it.
Error types use the same names as `IssueType` in `contracts/data.ts`.

Status (Wed 2 Dec): **10 files from 6 publishers** + 1 edge case + 1 rejected file. Every row has a
test in `apps/api/app/modules/data/tests/test_rules_real_files.py` (target 10–15 met).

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
| 6 | `mewa_dams_by_governorate_2025_2026.csv` | https://open.data.gov.sa/ar/datasets/view/385adadf-2d7c-45b1-9554-6319761bd02e | Saudi Open Data Licence · publisher: Ministry of Environment, Water and Agriculture | 331 rows × 6 | `arabic_normalization`, `region_name_variant` | Same governorates spelled differently in 2025 and 2026: "احد رفيده" / "أحد رفيدة", "رجال المع" / "رجال ألمع", "خميس  مشيط" (double space), " يدمة" (leading space), ه/ة, ى/ي (23 fixed by normalize_arabic). Not fixable by rules: "ضرما" / "ضرماء" (missing letter), "ابها (مقر الإمارة)" / "أبها" (extra words). 2026 puts governorates in the region column ("الطائف", "جدة", "الأفلاج"). **Data error:** "حفر الباطن" is under "الرياض" in 2026 but under "الشرقية" in 2025 (it is in the Eastern Province), caught by `region_conflicts`. Multi-value category "شرب - ري - حماية". |
| 7 | `moh_road_traffic_injuries_deaths_2014_2023.csv` | https://open.data.gov.sa/ar/datasets/view/de295285-ea19-4fae-9b1f-419f5822ee27 | Saudi Open Data Licence · publisher: Ministry of Health | title row + header + 10 years × 5 | `type_mismatch` | First file already in long format (one row per year). Title row with a double space; leading space in a header (" Injuries per 100,000 Population"). Only 10 rows → INSUFFICIENT_DATA. **Data question:** injury and death rates imply the same population each year (to 0.05%), but that population is not smooth: 30.98M (2017) → 30.06M (2019) → 31.55M (2020) → 30.79M (2021); rates across years may use different population estimates. |
| 8 | `prisons_visits_fiscal_1441_1443.csv` | https://open.data.gov.sa/ar/datasets/view/2c81e262-89f6-47fa-a932-b16f8bcad3e2 | Saudi Open Data Licence · publisher: government authority (prisons monitoring) | 19 × 15 sheet, 5 places + total, 2 fiscal years | `aggregate_row`, `mixed_calendar` | Excel sheet saved with pandas: headers "Unnamed: 0" … "Unnamed: 14", an empty row, a title row. Hijri fiscal years written backwards ("1442/1441ه"). Two-level header (year / share, count). Shares as fractions (0.3927). **The same table is pasted twice** (columns A–E and K–O). Shares add up to 1.0001 because of rounding (the rule now allows half a unit per row for decimals; whole numbers must match exactly). |
| 9 | `complaints_by_region_fiscal_1441_1443.csv` | https://open.data.gov.sa/ar/datasets/view/9377f792-2575-4ce3-84f7-5359bcca04d9 | Saudi Open Data Licence · publisher: same authority as file 8 | 9 × 14 sheet, regions as columns | `region_name_variant` | Same "Unnamed" headers. Table turned on its side (regions are columns), header split over two rows. "النسبة (%)" holds fractions, not percentages. **Only 12 of the 13 regions: Al Baha is missing.** Trap: "الإجمالي لعام 1443/1442ه" is the year's data row, not a total to drop (is_total_label correctly says no). Counts add up (7,703 and 4,593). |
| 10 | `cbahi_private_hospitals_WRONG_CONTENT.csv` | https://open.data.gov.sa/ar/datasets/view/5116340d-cf36-4dd8-9c29-3d7cbcf7bfc5 | Saudi Open Data Licence · publisher: Ministry of Health | 4 rows × 9 | (whole file) | **The wrong file is published:** (the CSV; the same page also offers an XLSX named "CBAHI Accredited Private Hospitals", not checked yet) the dataset is titled "CBAHI-accredited private hospitals" but the CSV holds infectious disease rates (Typhoid, Salmonella …, 2020G–2024G). Also 3 empty trailing columns and a footnote mark "Salmonella*" with no footnote. Shows why the data page shows every file's columns before analysis. |
| ✗ | (not kept) "Newborn Postnatal Care Within Two Days" | open.data.gov.sa | — | 20 rows | — | **Rejected:** published on the Saudi portal but has no Saudi row (UNICEF data for Guatemala, Angola, Mexico …). Also duplicate header names ("value,value"), two header rows, an empty last row. Not Saudi data, so not used. |
| + | `trainees_q3_2025_tiny.csv` | https://open.data.gov.sa/ar/datasets/view/b0bc4901-3c1c-4991-8dbc-4a1a78a8401b | Saudi Open Data Licence | 1 row × 3 | `arabic_normalization` (not fixable) | Edge case, not counted in the 10–15. One data row → profiling warns INSUFFICIENT_DATA. Typo "اماة عسير" for "أمانة عسير" (missing letter). The quarter is only in the file name, not in the data. |

No file contains personal data (names, IDs, phones): all are aggregated counts.

## Error types checklist

- [x] `mixed_calendar` Hijri and Gregorian dates, or day-first dates (files 2, 3, 8, 9; full Hijri dates only in Demo A)
- [ ] `arabic_indic_digits` ١٢٣ instead of 123 (not seen in the 10 files; covered by Demo A, 455 rows)
- [x] `region_name_variant` the same region written several ways (files 1, 2, 3)
- [ ] `hospital_name_variant` the same facility written several ways (not seen yet; governorate spellings in file 6 are the same problem)
- [x] `arabic_normalization` أ/إ/ا, ة/ه, ى/ي differences (portal titles of file 3, governorates in file 6)
- [x] `aggregate_row` المجموع / Total / الإجمالي inside the data (files 1–5)
- [x] `missing_as_text` "-", "لا يوجد", "N/A", ambiguous 0 (files 2, 3: 1441H zeros)
- [ ] `duplicate` repeated rows (not seen as rows; file 1 has repeated values across years)
- [x] `type_mismatch` numbers stored as text ("1,240", "98.37%") (files 1, 2, 3, 5)
- [ ] `pii` national IDs, mobiles, emails, names (none: open data is aggregated; covered by Demo A)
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
| 14 | Excel exported with pandas | headers "Unnamed: 0" … | Detect and skip; find the real header row |
| 15 | Same table pasted twice in one sheet | columns A–E = K–O | Compare blocks; keep one |
| 16 | Table turned on its side | regions as columns | Transpose before the rules |
| 17 | A region missing from a "by region" table | 12 of 13, no Al Baha | Compare with reference/regions.csv |
| 18 | Wrong file behind a dataset title | "private hospitals" → disease rates | Show columns before analysis; ask the client |
| 19 | Portal search misses "فى" / "في" | title "… فى الأعوام العشرة …" not found with "في" | Same problem normalize_arabic solves |

## What the real files show (summary)

The 10 real files show the **shape** problems of Saudi open data (title rows, two-level headers,
totals inside tables, years as columns, sectors vs regions, wrong files), and 5 real data errors.
They hold no personal data and few cell-level errors, because portals publish aggregates. The
**cell** problems (Hijri dates, Arabic-Indic digits, hospital name variants, PII) come from Demo A,
built to match what raw agency exports contain.
