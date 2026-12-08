# Reference lists for the rules

| File | Columns | Used by |
|---|---|---|
| `regions.csv` | code, name_en, name_ar | `regions.py`: the 13 official regions, ISO 3166-2:SA codes (01–12, 14) |
| `region_aliases.csv` | alias, code, kind | `regions.py`: spellings of each region (`kind = region`) and cities / holy sites inside it (`kind = place`) |

The hospital directory is not here: it belongs to the client (Demo A: `apps/api/data/demo_a/hospital_directory.csv`).
An optional `aliases` column ("|"-separated) in the directory adds names the client uses.

Adding a spelling: add one row to `region_aliases.csv`. Places (`Jeddah`, `Mena`) are always asked
about, because a city is more precise than its region.
