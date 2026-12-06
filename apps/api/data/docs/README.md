# Governance documents for RAG (owned by Member 2)

The PDFs in this folder are indexed by the discovery RAG (WBS 2.6.0) and quoted by the report writer (WBS 2.6.1). After adding or replacing a file, run from `apps/api`:

```
uv run python -m app.modules.discovery.rag.index --rebuild
uv run python -m app.modules.discovery.rag.evaluate --write
```

The index itself is written outside the repository (see `app/modules/discovery/rag/README.md`). The evaluation results are written to that README.

| File name | Document | Where to get it | In git |
|---|---|---|---|
| `ndmo_dm_pdp_standards_en.pdf` | NDMO Data Management and Personal Data Protection Standards, version 1.5 (January 2021) | SDAIA website → National Data Management Office → regulations. The site blocks scripts, so download it in a browser. | Yes |
| `ndmo_policies_ar.pdf` | National data governance policies (Arabic) | https://sdaia.gov.sa/ndmo/Files/PoliciesAr.pdf | Yes |
| `moh_data_governance_policy.pdf` | Ministry of Health Data Governance Policy | https://www.moh.gov.sa/Ministry/OpenData/Documents/Data-Governance-Policy.pdf | Yes |
| `deloitte_ndmo_summary.pdf` | Deloitte, "Adopting NDMO: an opportunity to unlock business value" | https://www.deloitte.com/middle-east/en/services/consulting/perspectives/adopting-ndmo-opportunity-unlock-business-value.html (saved as PDF from the browser) | No, see below |

| File | Downloaded on | Licence note |
|---|---|---|
| `ndmo_dm_pdp_standards_en.pdf` | 2026-12-06 | Public document published by SDAIA / NDMO. Kept in this private repository for the project only. |
| `ndmo_policies_ar.pdf` | 2026-12-06 | Public document published by SDAIA / NDMO. Kept in this private repository for the project only. |
| `moh_data_governance_policy.pdf` | 2026-12-06 | Published on the Ministry of Health open-data page. Kept in this private repository for the project only. |
| `deloitte_ndmo_summary.pdf` | 2026-12-06 | Company article under Deloitte's copyright. Indexed locally but not committed (listed in `.gitignore` here); anyone who needs it downloads it from the link above. |
