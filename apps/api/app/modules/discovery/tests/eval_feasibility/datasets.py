import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from hijridate import Gregorian

from app.modules.discovery import demo_data

SEED = 1446


def hijri_parts(day):
    hijri = Gregorian(day.year, day.month, day.day).to_hijri()
    return hijri.year, hijri.month, hijri.day


def every_day(start, end):
    days = []
    day = start
    while day <= end:
        days.append(day)
        day = day + timedelta(days=1)
    return days


DATA_MODULE_DEMO_A = Path(__file__).resolve().parents[5] / "data" / "demo_a" / "er_visits_model_ready.csv"


def demo_a():
    if DATA_MODULE_DEMO_A.exists():
        return pd.read_csv(DATA_MODULE_DEMO_A)
    return pd.read_csv(demo_data.DEMO_A_FILE)


def demo_c():
    return pd.read_csv(demo_data.DEMO_C_FILE)


def retail_sales():
    rng = random.Random(SEED)
    stores = [("S01", "Riyadh", 5200), ("S02", "Jeddah", 4300), ("S03", "Dammam", 3600)]
    weekday_factor = [0.92, 0.9, 0.94, 1.0, 1.28, 1.36, 0.97]
    start = date(2021, 1, 1)
    rows = []
    for day in every_day(start, date(2024, 6, 30)):
        year, month, hday = hijri_parts(day)
        years = (day - start).days / 365.0
        for store_id, city, base in stores:
            level = base * (1 + 0.08 * years) * weekday_factor[day.weekday()]
            if month == 9:
                level = level * 1.45
                if hday >= 20:
                    level = level * 1.2
            if month == 10 and hday <= 3:
                level = level * 1.6
            sales = level * rng.gauss(1, 0.05)
            rows.append(
                {
                    "sale_date": day.isoformat(),
                    "store_id": store_id,
                    "city": city,
                    "daily_sales": round(sales, 2),
                }
            )
    return pd.DataFrame(rows)


def clinic_no_shows():
    rng = random.Random(SEED + 2)
    clinics = ["Family medicine", "Dental", "Eye", "Skin"]
    ages = ["18-30", "31-50", "51+"]
    rows = []
    for day in every_day(date(2022, 7, 1), date(2024, 6, 30)):
        if day.weekday() in (4, 5):
            continue
        for _ in range(3):
            lead_days = rng.randint(0, 60)
            sms = "yes" if rng.random() < 0.6 else "no"
            age = ages[rng.randint(0, 2)]
            chance = 0.04 + lead_days * 0.007
            if sms == "yes":
                chance = chance - 0.08
            if age == "18-30":
                chance = chance + 0.08
            chance = min(max(chance, 0.02), 0.9)
            rows.append(
                {
                    "appointment_date": day.isoformat(),
                    "clinic": clinics[rng.randint(0, 3)],
                    "lead_days": lead_days,
                    "sms_reminder": sms,
                    "age_group": age,
                    "no_show": "yes" if rng.random() < chance else "no",
                }
            )
    return pd.DataFrame(rows)


def invoices():
    rng = random.Random(SEED + 3)
    departments = ["Facilities", "IT", "Medical supplies", "Catering"]
    vendor_types = ["local", "international"]
    rows = []
    number = 0
    for day in every_day(date(2023, 1, 1), date(2024, 6, 30)):
        if day.weekday() in (4, 5):
            continue
        for _ in range(2):
            number = number + 1
            pick = rng.random()
            if pick < 0.15:
                band = "over_limit"
            elif pick < 0.55:
                band = "10k_50k"
            else:
                band = "under_10k"
            if band == "over_limit":
                status = "rejected"
            elif rng.random() < 0.9:
                status = "approved"
            else:
                status = "rejected"
            rows.append(
                {
                    "invoice_id": "INV-" + str(number).zfill(5),
                    "invoice_date": day.isoformat(),
                    "department": departments[rng.randint(0, 3)],
                    "vendor_type": vendor_types[rng.randint(0, 1)],
                    "amount_band": band,
                    "approval_status": status,
                }
            )
    return pd.DataFrame(rows)


def schedule_visits():
    rng = random.Random(SEED + 4)
    pattern = {}
    for month in range(1, 13):
        for hday in range(1, 31):
            level = 300 + rng.randint(-40, 40)
            if rng.random() < 0.12:
                level = level + rng.randint(150, 400)
            if month == 9:
                level = level + 250
            pattern[(month, hday)] = level
    centres = [("C01", 1.0), ("C02", 0.7)]
    rows = []
    for day in every_day(date(2021, 1, 1), date(2024, 6, 30)):
        year, month, hday = hijri_parts(day)
        for centre_id, scale in centres:
            visitors = pattern[(month, hday)] * scale * rng.gauss(1, 0.02)
            rows.append({"visit_date": day.isoformat(), "centre_id": centre_id, "visitors": round(visitors)})
    return pd.DataFrame(rows)


MAKERS = {
    "demo_a": demo_a,
    "demo_c": demo_c,
    "retail_sales": retail_sales,
    "clinic_no_shows": clinic_no_shows,
    "invoices": invoices,
    "schedule_visits": schedule_visits,
}


def last_days(frame, date_column, days):
    dates = pd.to_datetime(frame[date_column])
    cutoff = dates.max() - pd.Timedelta(days=days - 1)
    return frame[dates >= cutoff].reset_index(drop=True)


def make(name, date_column=None, days=None):
    frame = MAKERS[name]()
    if days:
        frame = last_days(frame, date_column, days)
    return frame
