"""Generate Demo A fixtures (Hajj emergency departments) for Tali'a.

WBS 3.1.1 · Member 3 (Data Intelligence). Synthetic data only.

Outputs, all written next to this file:
  er_visits_raw.csv       messy file with Saudi-style errors (3,412 rows, 9 columns)
  er_visits_clean.csv     ground truth, aligned row by row with the raw file
  er_visits_errors.csv    one line per injected error (row, column, type, raw, clean)
  er_visits_model_ready.csv  clean rows only (keep), ready for modeling (Member 2 / public.py)
  hospital_directory.csv  46 hospitals (id, Arabic/English name, region code, beds)
  hajj_stats.csv          5 Hajj seasons (1441-1445), pilgrims by origin
  staff_shifts.csv        clean staff records per hospital, date and shift

Run:  python generate_demo_a.py        (fixed seed, same output every time)

All data is synthetic. Pilgrim totals are rounded approximations of published
GASTAT figures and must be checked against stats.gov.sa before being quoted.
"""
from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

SEED = 1445
OUT = Path(__file__).resolve().parent
TARGET_ROWS = 3412

# 1 Dhu al-Hijjah in the Umm al-Qura calendar, per Hijri year.
# Check: 1445/12/09 (Arafah) = 2024-06-15.
DHUL_HIJJAH_1 = {
    1441: date(2020, 7, 22),
    1442: date(2021, 7, 11),
    1443: date(2022, 6, 30),
    1444: date(2023, 6, 19),
    1445: date(2024, 6, 7),
}
WINDOW_DAYS = range(1, 15)  # 1-14 Dhu al-Hijjah
SHIFTS = ["morning", "evening", "night"]

# Approximate pilgrim totals (domestic, foreign). Synthetic stand-in; verify with GASTAT.
HAJJ_STATS = {
    1441: (10_000, 0),
    1442: (58_745, 0),
    1443: (147_000, 779_000),
    1444: (184_000, 1_661_000),
    1445: (222_000, 1_611_000),
}

REGIONS = {
    "02": {"en": "Makkah", "ar": "مكة المكرمة",
           "variants": ["Makkah", "Makka", "Mecca", "مكة", "مكة المكرمة", "مكه المكرمه"]},
    "03": {"en": "Madinah", "ar": "المدينة المنورة",
           "variants": ["Madinah", "Al-Madinah", "Medina", "المدينة المنورة", "المدينه المنوره"]},
}


@dataclass
class Hospital:
    hid: str
    en: str
    ar: str
    region: str
    beds: int
    short: str  # code-style name used in messy files, e.g. "KAH - Makkah"


def build_directory(rng: random.Random) -> list[Hospital]:
    makkah = [
        ("King Abdulaziz Hospital", "مستشفى الملك عبدالعزيز", "KAH"),
        ("King Faisal Hospital", "مستشفى الملك فيصل", "KFH"),
        ("Al Noor Specialist Hospital", "مستشفى النور التخصصي", "NSH"),
        ("Ajyad Emergency Hospital", "مستشفى أجياد للطوارئ", "AEH"),
        ("Hera General Hospital", "مستشفى حراء العام", "HGH"),
        ("Maternity and Children Hospital Makkah", "مستشفى الولادة والأطفال بمكة", "MCH"),
        ("King Abdullah Medical City", "مدينة الملك عبدالله الطبية", "KAMC"),
        ("East Arafat Hospital", "مستشفى شرق عرفات", "EAH"),
        ("Jabal Al Rahma Hospital", "مستشفى جبل الرحمة", "JRH"),
        ("Mina Al Wadi Hospital", "مستشفى منى الوادي", "MWH"),
        ("Mina Emergency Hospital Al Jisr", "مستشفى طوارئ منى الجسر", "MEJ"),
        ("Mina Al Shamali Hospital", "مستشفى منى الشمالي", "MSH"),
        ("Muzdalifah General Hospital", "مستشفى مزدلفة العام", "MZH"),
        ("Arafat General Hospital", "مستشفى عرفات العام", "AGH"),
        ("Al Zahir Hospital", "مستشفى الزاهر", "ZHH"),
        ("Al Shara'i Hospital", "مستشفى الشرائع", "SHH"),
    ]
    madinah = [
        ("King Fahd Hospital", "مستشفى الملك فهد", "KFHM"),
        ("Ohud Hospital", "مستشفى أحد", "OHD"),
        ("Al Ansar Hospital", "مستشفى الأنصار", "ANS"),
        ("Miqat Hospital", "مستشفى الميقات", "MQT"),
        ("King Salman Medical City", "مدينة الملك سلمان الطبية", "KSMC"),
        ("Maternity and Children Hospital Madinah", "مستشفى الولادة والأطفال بالمدينة", "MCHM"),
    ]
    hospitals: list[Hospital] = []
    n = 100
    for region, items in (("02", makkah), ("03", madinah)):
        for en, ar, short in items:
            n += 17
            city = REGIONS[region]["en"]
            hospitals.append(Hospital(f"H-{n:04d}", en, ar, region, rng.randrange(120, 900, 10), f"{short} - {city}"))
    # Fill to 46 with smaller health centres that appear only in the directory.
    i = 0
    while len(hospitals) < 46:
        i += 1
        region = "02" if i % 3 else "03"
        city = REGIONS[region]["en"]
        n += 17
        hospitals.append(Hospital(
            f"H-{n:04d}", f"{city} Health Centre {i}", f"مركز صحي {REGIONS[region]['ar']} {i}",
            region, rng.randrange(20, 80, 5), f"HC{i} - {city}"))
    return hospitals


def to_arabic_digits(s: str) -> str:
    return s.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def arabic_variant(s: str, rng: random.Random) -> str:
    """Spelling variants that Arabic normalization should undo."""
    choices = [
        lambda t: t.replace("ى", "ي"),
        lambda t: t.replace("ة", "ه"),
        lambda t: t.replace("أ", "ا").replace("إ", "ا"),
        lambda t: t.replace("مستشفى", "مستشفي"),
    ]
    out = rng.choice(choices)(s)
    return out if out != s else s.replace("ة", "ه") if "ة" in s else s + " "


def main(seed: int = SEED, out: Path = OUT) -> None:
    """Write the Demo A files to `out`. The benchmark (3.6.1) calls this with other seeds."""
    rng = random.Random(seed)
    out.mkdir(parents=True, exist_ok=True)
    directory = build_directory(rng)
    er_hospitals = directory[:12] + directory[16:20]  # 12 Makkah + 4 Madinah hospitals report ER visits

    # ---------- clean base rows ----------
    day_factor = {d: 1.0 for d in WINDOW_DAYS}
    day_factor.update({7: 1.3, 8: 1.8, 9: 2.6, 10: 2.9, 11: 2.4, 12: 2.0, 13: 1.6, 14: 1.2})
    shift_factor = {"morning": 1.15, "evening": 1.0, "night": 0.75}
    names = ["عبدالله القحطاني", "سارة الشهري", "محمد العتيبي", "نورة الحربي", "فيصل الغامدي",
             "ريم الزهراني", "خالد المطيري", "هند الدوسري", "سلطان العنزي", "منى الشمري"]
    supervisor = {h.hid: (rng.choice(names), "+9665" + "".join(rng.choice("0123456789") for _ in range(8)))
                  for h in er_hospitals}

    base: list[dict] = []
    for year, start in DHUL_HIJJAH_1.items():
        dom, frn = HAJJ_STATS[year]
        pilgrims = (dom + frn) / 1_000_000
        for d in WINDOW_DAYS:
            g = start + timedelta(days=d - 1)
            for h in er_hospitals:
                size = h.beds / 400
                for s in SHIFTS:
                    mean = (40 + 260 * pilgrims) * size * day_factor[d] * shift_factor[s]
                    visits = max(3, int(rng.gauss(mean, mean * 0.12)))
                    staff = max(4, int(visits / rng.uniform(22, 30)) + rng.randint(2, 6))
                    admitted = int(visits * rng.uniform(0.08, 0.16))
                    sup_name, sup_mobile = supervisor[h.hid]
                    base.append({
                        "hijri_year": year, "hijri_day": d, "greg": g, "hospital": h, "shift": s,
                        "er_visits": visits, "admitted": admitted, "staff_on_shift": staff,
                        "supervisor_name": sup_name, "supervisor_mobile": sup_mobile,
                    })

    # ---------- staff_shifts.csv (clean, from base) ----------
    with open(out / "staff_shifts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hospital_id", "date", "shift", "staff_count"])
        for r in base:
            w.writerow([r["hospital"].hid, r["greg"].isoformat(), r["shift"], r["staff_on_shift"]])

    # ---------- assemble raw rows with aggregate rows and duplicates ----------
    n_agg = len(DHUL_HIJJAH_1) * len(REGIONS)  # one total row per season and region
    n_dup = TARGET_ROWS - len(base) - n_agg
    assert n_dup > 0, (len(base), n_agg)
    rows: list[dict] = [dict(r, kind="keep") for r in base]

    # Insert one aggregate row at the end of each (season, region) block.
    out_rows: list[dict] = []
    for year in DHUL_HIJJAH_1:
        for region in REGIONS:
            block = [r for r in rows if r["hijri_year"] == year and r["hospital"].region == region]
            out_rows.extend(block)
            out_rows.append({"kind": "aggregate", "hijri_year": year, "region": region,
                             "er_visits": sum(r["er_visits"] for r in block),
                             "admitted": sum(r["admitted"] for r in block),
                             "staff_on_shift": sum(r["staff_on_shift"] for r in block)})
    # Exact duplicates placed right after their original.
    dup_src = sorted(rng.sample([i for i, r in enumerate(out_rows) if r["kind"] == "keep"], n_dup), reverse=True)
    for i in dup_src:
        out_rows.insert(i + 1, dict(out_rows[i], kind="duplicate"))
    assert len(out_rows) == TARGET_ROWS

    # ---------- write raw, clean and error log ----------
    raw_cols = ["visit_date", "region", "hospital", "shift", "er_visits", "admitted",
                "staff_on_shift", "supervisor_name", "supervisor_mobile"]
    clean_cols = ["row_id", "expected_action", "visit_date", "region_code", "region", "hospital_id",
                  "shift", "er_visits", "admitted", "staff_on_shift", "supervisor_name", "supervisor_mobile"]
    errors: list[list] = []
    raw_out: list[list] = []
    clean_out: list[list] = []
    raw_cache: dict[int, list] = {}

    def log(row_id, col, etype, raw_v, clean_v):
        errors.append([row_id, col, etype, raw_v, clean_v])

    for row_id, r in enumerate(out_rows, start=1):
        if r["kind"] == "aggregate":
            label = rng.choice(["المجموع", "Total", "الإجمالي"])
            raw = ["", label, "", "", f"{r['er_visits']:,}", str(r["admitted"]), str(r["staff_on_shift"]), "", ""]
            raw_out.append(raw)
            clean_out.append([row_id, "drop_aggregate"] + [""] * (len(clean_cols) - 2))
            log(row_id, "*", "aggregate_row", label, "")
            continue

        h: Hospital = r["hospital"]
        g: date = r["greg"]
        clean = [row_id, "keep" if r["kind"] == "keep" else "drop_duplicate", g.isoformat(), h.region,
                 REGIONS[h.region]["en"], h.hid, r["shift"], r["er_visits"], r["admitted"],
                 r["staff_on_shift"], "[MASKED]", "[MASKED]"]

        if r["kind"] == "duplicate":
            raw = list(raw_cache[id_of(r)])  # identical to the original raw row
            raw_out.append(raw)
            clean_out.append(clean)
            log(row_id, "*", "duplicate", "", "")
            continue

        # visit_date: ISO / Hijri / day-first / Arabic-Indic
        p = rng.random()
        if p < 0.22:
            v = f"{r['hijri_year']}/12/{r['hijri_day']:02d}"
            log(row_id, "visit_date", "mixed_calendar", v, g.isoformat())
        elif p < 0.32:
            v = f"{g.day}/{g.month}/{g.year}"
            log(row_id, "visit_date", "mixed_calendar", v, g.isoformat())
        elif p < 0.36:
            v = to_arabic_digits(g.isoformat())
            log(row_id, "visit_date", "arabic_indic_digits", v, g.isoformat())
        else:
            v = g.isoformat()
        date_v = v

        # region: canonical or variant
        variant = rng.choice(REGIONS[h.region]["variants"]) if rng.random() < 0.45 else REGIONS[h.region]["en"]
        if variant != REGIONS[h.region]["en"]:
            log(row_id, "region", "region_name_variant", variant, REGIONS[h.region]["en"])

        # hospital: English / code style / Arabic / Arabic misspelt
        p = rng.random()
        if p < 0.55:
            hosp = h.en
        elif p < 0.72:
            hosp = h.short
            log(row_id, "hospital", "hospital_name_variant", hosp, h.hid)
        elif p < 0.90:
            hosp = h.ar
            log(row_id, "hospital", "hospital_name_variant", hosp, h.hid)
        else:
            hosp = arabic_variant(h.ar, rng)
            log(row_id, "hospital", "arabic_normalization", hosp, h.hid)

        # er_visits: thousands separator or Arabic-Indic digits
        ev = str(r["er_visits"])
        p = rng.random()
        if p < 0.10:
            ev_raw = to_arabic_digits(ev)
            log(row_id, "er_visits", "arabic_indic_digits", ev_raw, ev)
        elif p < 0.25 and r["er_visits"] >= 1000:
            ev_raw = f"{r['er_visits']:,}"
            log(row_id, "er_visits", "type_mismatch", ev_raw, ev)
        else:
            ev_raw = ev

        # admitted: sometimes missing-as-text (truth stays the real value is unknown -> null)
        ad_raw = str(r["admitted"])
        if rng.random() < 0.04:
            ad_raw = rng.choice(["-", "لا يوجد", "N/A"])
            clean[8] = ""
            log(row_id, "admitted", "missing_as_text", ad_raw, "")

        # staff_on_shift: missing-as-text or ambiguous 0 (truth = missing)
        st_raw = str(r["staff_on_shift"])
        p = rng.random()
        if p < 0.04:
            st_raw = rng.choice(["-", "لا يوجد", "N/A"])
            clean[9] = ""
            log(row_id, "staff_on_shift", "missing_as_text", st_raw, "")
        elif p < 0.05:
            st_raw = "0"
            clean[9] = ""
            log(row_id, "staff_on_shift", "missing_as_text", st_raw, "")  # ambiguous zero, needs approval

        # PII: always present in these two columns
        log(row_id, "supervisor_name", "pii", r["supervisor_name"], "[MASKED]")
        log(row_id, "supervisor_mobile", "pii", r["supervisor_mobile"], "[MASKED]")

        raw = [date_v, variant, hosp, r["shift"], ev_raw, ad_raw, st_raw, r["supervisor_name"], r["supervisor_mobile"]]
        raw_cache[id_of(r)] = raw
        raw_out.append(raw)
        clean_out.append(clean)

    write_csv(out, "er_visits_raw.csv", raw_cols, raw_out)
    write_csv(out, "er_visits_clean.csv", clean_cols, clean_out)
    write_csv(out, "er_visits_errors.csv", ["row_id", "column", "error_type", "raw_value", "clean_value"], errors)
    write_csv(out, "er_visits_model_ready.csv", clean_cols[2:], [r[2:] for r in clean_out if r[1] == "keep"])

    write_csv(out, "hospital_directory.csv", ["hospital_id", "name_en", "name_ar", "region_code", "beds"],
              [[h.hid, h.en, h.ar, h.region, h.beds] for h in directory])
    write_csv(out, "hajj_stats.csv", ["hijri_year", "gregorian_start", "domestic_pilgrims", "foreign_pilgrims", "total_pilgrims"],
              [[y, DHUL_HIJJAH_1[y].isoformat(), d, f, d + f] for y, (d, f) in HAJJ_STATS.items()])

    print(f"raw rows={len(raw_out)} (base={len(base)}, aggregate={n_agg}, duplicates={n_dup}), errors logged={len(errors)}")


def id_of(r: dict) -> tuple:
    return (r["hijri_year"], r["hijri_day"], r["hospital"].hid, r["shift"])


def write_csv(out: Path, name: str, header: list[str], rows: list[list]) -> None:
    # utf-8-sig so Excel opens Arabic text correctly
    out.mkdir(parents=True, exist_ok=True)
    with open(out / name, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


if __name__ == "__main__":
    main()
