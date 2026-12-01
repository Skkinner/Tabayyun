# Error inventory · real Saudi files

WBS 3.1.3 · Member 3. Every real file saved in `apps/api/data/real/` gets one row here.
Goal: 10–15 files, each with its source URL, licence note and the error types found in it.
Error types use the same names as `IssueType` in `contracts/data.ts`.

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
| 1 |  |  |  |  |  |  |
| 2 |  |  |  |  |  |  |
| 3 |  |  |  |  |  |  |
| 4 |  |  |  |  |  |  |
| 5 |  |  |  |  |  |  |
| 6 |  |  |  |  |  |  |
| 7 |  |  |  |  |  |  |
| 8 |  |  |  |  |  |  |
| 9 |  |  |  |  |  |  |
| 10 |  |  |  |  |  |  |

## Error types checklist

- [ ] `mixed_calendar` Hijri and Gregorian dates, or day-first dates
- [ ] `arabic_indic_digits` ١٢٣ instead of 123
- [ ] `region_name_variant` the same region written several ways
- [ ] `hospital_name_variant` the same facility written several ways
- [ ] `arabic_normalization` أ/إ/ا, ة/ه, ى/ي differences
- [ ] `aggregate_row` المجموع / Total / الإجمالي inside the data
- [ ] `missing_as_text` "-", "لا يوجد", "N/A", ambiguous 0
- [ ] `duplicate` repeated rows
- [ ] `type_mismatch` numbers stored as text ("1,240")
- [ ] `pii` national IDs, mobiles, emails, names
- [ ] New type not in the list → write it here and tell Member 1 (contracts change)
