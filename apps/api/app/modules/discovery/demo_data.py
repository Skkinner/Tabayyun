import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from hijridate import Gregorian

DATA_DIR = Path(__file__).resolve().parent / "fixtures" / "data"
DEMO_A_FILE = DATA_DIR / "demo_a_er_visits.csv"
DEMO_C_FILE = DATA_DIR / "demo_c_permits.csv"
SEED = 1446

HOSPITALS = [
    ("H01", "King Abdulaziz Hospital", "Makkah", 260),
    ("H02", "Al-Noor Specialist Hospital", "Makkah", 320),
    ("H03", "Hera General Hospital", "Makkah", 210),
    ("H04", "Ajyad Emergency Hospital", "Makkah", 150),
    ("H05", "King Fahd Hospital", "Madinah", 240),
    ("H06", "Madinah General Hospital", "Madinah", 190),
]

SEASON_SCALE = {1441: 0.02, 1442: 0.08, 1443: 0.55, 1444: 1.0, 1445: 1.0}
HAJJ_CURVE = {8: 1.6, 9: 2.4, 10: 2.8, 11: 2.5, 12: 2.2, 13: 1.8, 14: 1.4, 15: 1.2}
WEEKDAY_FACTOR = [1.03, 1.02, 1.0, 1.0, 0.92, 0.96, 1.04]


def makkah_hajj_factor(month, day, scale):
    curve = 1.0
    if month == 11 and day >= 20:
        curve = 1.1 + (day - 20) * 0.015
    if month == 12 and day <= 7:
        curve = 1.2 + day * 0.05
    if month == 12 and day in HAJJ_CURVE:
        curve = HAJJ_CURVE[day]
    return 1 + (curve - 1) * scale


def madinah_hajj_factor(month, day, scale):
    curve = 1.0
    if month == 11:
        curve = 1.35
    if month == 12 and day >= 16:
        curve = 1.45
    if month == 1 and day <= 10:
        curve = 1.25
    return 1 + (curve - 1) * scale


def ramadan_factor(month, day, region):
    if month != 9:
        return 1.0
    if day >= 20 and region == "Makkah":
        return 1.15
    if day >= 20:
        return 1.08
    return 1.06


def make_demo_a():
    random = np.random.default_rng(SEED)
    start = date(2019, 8, 31)
    end = date(2024, 7, 6)
    rows = []
    day = start
    while day <= end:
        hijri = Gregorian(day.year, day.month, day.day).to_hijri()
        years = (day - start).days / 365.0
        scale = SEASON_SCALE.get(hijri.year, 1.0)
        for code, name, region, base in HOSPITALS:
            if random.random() < 0.005:
                continue
            if region == "Makkah":
                hajj = makkah_hajj_factor(hijri.month, hijri.day, scale)
            else:
                hajj = madinah_hajj_factor(hijri.month, hijri.day, scale)
            level = base * (1 + 0.03 * years) * WEEKDAY_FACTOR[day.weekday()]
            level = level * ramadan_factor(hijri.month, hijri.day, region) * hajj
            visits = level * random.lognormal(0, 0.07)
            staff = visits / 9 + random.normal(0, 1.5)
            rows.append(
                {
                    "visit_date": day.isoformat(),
                    "hijri_date": f"{hijri.year}-{hijri.month:02d}-{hijri.day:02d}",
                    "region": region,
                    "hospital_id": code,
                    "hospital": name,
                    "er_visits": int(round(visits)),
                    "staff_on_shift": max(3, int(round(staff))),
                }
            )
        day = day + timedelta(days=1)
    return pd.DataFrame(rows)


def make_demo_c():
    random = np.random.default_rng(SEED + 1)
    districts = ["Al Olaya", "Al Malaz", "Al Nakheel", "Al Yasmin", "Al Rawdah"]
    building_types = ["residential", "commercial", "mixed_use"]
    offices = ["Office A", "Office B", "Office C", "Office D"]
    start = date(2024, 3, 3)
    rows = []
    for number in range(1, 381):
        submitted = start + timedelta(days=int(random.integers(0, 120)))
        approval = "no" if random.random() < 0.3 else "yes"
        if approval == "no":
            status = "on_hold"
        elif random.random() < 0.8:
            status = "approved"
        else:
            status = "under_review"
        rows.append(
            {
                "permit_id": f"P-24-{number:04d}",
                "submitted_date": submitted.isoformat(),
                "district": districts[int(random.integers(0, len(districts)))],
                "building_type": building_types[int(random.integers(0, len(building_types)))],
                "floors": int(random.integers(1, 9)),
                "engineering_office": offices[int(random.integers(0, len(offices)))],
                "civil_defense_approval": approval,
                "status": status,
            }
        )
    data = pd.DataFrame(rows)
    return data.sort_values(["submitted_date", "permit_id"]).reset_index(drop=True)


def write_all():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    make_demo_a().to_csv(DEMO_A_FILE, index=False)
    make_demo_c().to_csv(DEMO_C_FILE, index=False)
    print("wrote", DEMO_A_FILE.name, "and", DEMO_C_FILE.name)


if __name__ == "__main__":
    write_all()
    sys.exit(0)
