# Sample PDFs for tests (WBS 3.7.1)

| File | What it is | Expected |
|---|---|---|
| `moh_style_table.pdf` | MOH-style ruled table over 2 pages, header repeated on page 2. Values from the real file `data/real/moh_hospitals_beds_by_branch.csv` (2023–2024 columns, incl. the Total row and "9,107" numbers) | 1 merged table, 21 rows × 5 columns |
| `scanned_page.pdf` | A page with shapes and no text layer, like a scan | no tables; `ocrStatus = "pending"` (OCR is the next part of 3.7.1) |

Both were generated (reportlab), so they hold no personal data.
