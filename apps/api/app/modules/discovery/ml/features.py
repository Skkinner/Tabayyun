import numpy as np
import pandas as pd
from hijridate import Gregorian, Hijri

NUMERIC_FEATURES = [
    "day_of_week",
    "hijri_month",
    "hijri_day",
    "dhu_al_hijjah_day",
    "hajj_window",
    "hajj_peak",
    "ramadan",
    "ramadan_last_ten",
    "lag_horizon",
    "lag_horizon_7",
    "lag_horizon_14",
    "mean_7_before_horizon",
    "same_hijri_day_last_year",
]
CATEGORY_FEATURES = ["group", "region"]
SEASON_FEATURES = ["hijri_day", "dhu_al_hijjah_day", "day_of_week", "season_pilgrims", "log_season_pilgrims"]
SEASON_CATEGORIES = ["group", "region", "season_day"]
HAJJ_PILGRIMS = {1441: 10000, 1442: 58745, 1443: 926062, 1444: 1845045, 1445: 1833164}
SEASON_COVERAGE = 0.5

_hijri_cache = {}


def hijri_of(day):
    key = day.date()
    if key not in _hijri_cache:
        hijri = Gregorian(key.year, key.month, key.day).to_hijri()
        _hijri_cache[key] = (hijri.year, hijri.month, hijri.day)
    return _hijri_cache[key]


def gregorian_of(year, month, day):
    try:
        result = Hijri(year, month, day).to_gregorian()
    except (ValueError, OverflowError):
        return None
    return pd.Timestamp(result.year, result.month, result.day)


def calendar_columns(frame):
    months = []
    days = []
    hijri_years = []
    for day in frame["date"]:
        year, month, hday = hijri_of(day)
        hijri_years.append(year)
        months.append(month)
        days.append(hday)
    frame["hijri_year"] = hijri_years
    frame["hijri_month"] = months
    frame["hijri_day"] = days
    frame["day_of_week"] = frame["date"].dt.dayofweek
    frame["dhu_al_hijjah_day"] = np.where(frame["hijri_month"] == 12, frame["hijri_day"], 0)
    frame["hajj_window"] = ((frame["hijri_month"] == 12) & (frame["hijri_day"] <= 15)).astype(int)
    frame["hajj_peak"] = (
        (frame["hijri_month"] == 12) & (frame["hijri_day"] >= 8) & (frame["hijri_day"] <= 13)
    ).astype(int)
    frame["ramadan"] = (frame["hijri_month"] == 9).astype(int)
    frame["ramadan_last_ten"] = ((frame["hijri_month"] == 9) & (frame["hijri_day"] >= 20)).astype(int)
    return frame


def full_daily_series(part, start, end):
    days = pd.date_range(start, end, freq="D")
    totals = part.groupby("date")["target"].sum(min_count=1)
    regions = part.groupby("date")["region"].first()
    part = pd.DataFrame({"target": totals, "region": regions})
    part = part.reindex(days)
    part.index.name = "date"
    return part.reset_index()


def is_season_frame(frame):
    return "season_day" in frame.columns


def numeric_features(frame):
    if is_season_frame(frame):
        return SEASON_FEATURES
    return NUMERIC_FEATURES


def category_features(frame):
    if is_season_frame(frame):
        return SEASON_CATEGORIES
    return CATEGORY_FEATURES


def is_season_data(data):
    days = (data["date"].max() - data["date"].min()).days + 1
    return data["date"].nunique() < days * SEASON_COVERAGE


def last_year_values(series_frame):
    years = list(series_frame["hijri_year"])
    months = list(series_frame["hijri_month"])
    days = list(series_frame["hijri_day"])
    targets = list(series_frame["target"])
    lookup = {}
    for year, month, day, value in zip(years, months, days, targets, strict=True):
        lookup[(year, month, day)] = value
    values = []
    for year, month, day in zip(years, months, days, strict=True):
        value = lookup.get((year - 1, month, day))
        if value is None and day == 30:
            value = lookup.get((year - 1, month, 29))
        if value is None:
            value = np.nan
        values.append(value)
    return values


def add_season_features(series):
    pilgrims = []
    days = []
    months = series["hijri_month"]
    hijri_days = series["hijri_day"]
    for month, day, year in zip(months, hijri_days, series["hijri_year"], strict=True):
        value = HAJJ_PILGRIMS.get(year)
        if value is None:
            pilgrims.append(np.nan)
        else:
            pilgrims.append(value / 1000000)
        days.append(str(month).zfill(2) + "-" + str(day).zfill(2))
    series["season_pilgrims"] = pilgrims
    series["log_season_pilgrims"] = np.log(series["season_pilgrims"])
    series["season_day"] = days
    return series


def build_features(df, date_col, target_col, group_col=None, region_col=None, horizon=14):
    data = pd.DataFrame()
    data["date"] = pd.to_datetime(df[date_col], errors="coerce")
    data["target"] = pd.to_numeric(df[target_col], errors="coerce")
    if group_col:
        data["group"] = df[group_col].astype(str)
    else:
        data["group"] = "all"
    if region_col:
        data["region"] = df[region_col].astype(str)
    else:
        data["region"] = "all"
    data = data.dropna(subset=["date"])
    start = data["date"].min()
    end = data["date"].max()
    season = is_season_data(data)
    parts = []
    for group in sorted(data["group"].unique()):
        part = data[data["group"] == group][["date", "target", "region"]]
        region = part["region"].iloc[0]
        series = full_daily_series(part, start, end)
        series["group"] = group
        series["region"] = region
        series = calendar_columns(series)
        series["lag_horizon"] = series["target"].shift(horizon)
        series["lag_horizon_7"] = series["target"].shift(horizon + 7)
        series["lag_horizon_14"] = series["target"].shift(horizon + 14)
        series["mean_7_before_horizon"] = series["target"].shift(horizon).rolling(7, min_periods=4).mean()
        series["same_hijri_day_last_year"] = last_year_values(series)
        if season:
            series = add_season_features(series)
        parts.append(series)
    result = pd.concat(parts, ignore_index=True)
    return result.sort_values(["date", "group"]).reset_index(drop=True)
