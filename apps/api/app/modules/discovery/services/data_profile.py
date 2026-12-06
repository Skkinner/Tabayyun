import re

import pandas as pd

from app.modules.discovery.ml.features import hijri_of
from app.modules.discovery.services.fields import mask_personal_data, normalize

GENERIC_WORDS = {
    "the",
    "a",
    "an",
    "of",
    "per",
    "and",
    "or",
    "not",
    "to",
    "be",
    "will",
    "is",
    "it",
    "in",
    "on",
    "for",
    "by",
    "number",
    "count",
    "total",
    "how",
    "many",
    "much",
    "whether",
    "yes",
    "no",
    "days",
    "day",
    "ahead",
    "each",
    "next",
    "value",
    "amount",
    "date",
}
ARABIC_WORDS = {
    "زيارات": "visits",
    "زياره": "visits",
    "الزيارات": "visits",
    "الطوارئ": "er",
    "طوارئ": "er",
    "مستشفي": "hospital",
    "المستشفي": "hospital",
    "مستشفيات": "hospital",
    "المستشفيات": "hospital",
    "مناوبه": "shift",
    "المناوبه": "shift",
    "ورديه": "shift",
    "الورديه": "shift",
    "تصريح": "permit",
    "التصريح": "permit",
    "تصاريح": "permit",
    "التصاريح": "permit",
    "رخصه": "permit",
    "تاخير": "delayed",
    "التاخير": "delayed",
    "متاخر": "delayed",
    "متاخره": "delayed",
    "تتاخر": "delayed",
    "مرضي": "patients",
    "المرضي": "patients",
    "الكادر": "staff",
    "الموظفين": "staff",
    "حاله": "status",
}
OUTCOME_WORDS = [
    "status",
    "result",
    "outcome",
    "decision",
    "delay",
    "delayed",
    "approved",
    "late",
    "حاله",
    "نتيجه",
]
GROUP_WORDS = ["hospital", "branch", "store", "site", "clinic", "facility", "station"]
DATE_WORDS = ["date", "day", "time", "تاريخ"]


def words_of(text):
    result = set()
    for word in re.split(r"[^\w]+", normalize(str(text or ""))):
        if not word:
            continue
        result.add(ARABIC_WORDS.get(word, word))
        if word.endswith("s") and len(word) > 3:
            result.add(word[:-1])
    return result


def is_identifier(frame, column):
    values = frame[column].dropna()
    if len(values) == 0:
        return False
    return values.nunique() >= len(values) * 0.9 and not pd.api.types.is_float_dtype(values)


def parsed_dates(series):
    return pd.to_datetime(series, errors="coerce", format="mixed")


def find_date_column(frame):
    best = None
    best_share = 0.0
    for column in frame.columns:
        if pd.api.types.is_numeric_dtype(frame[column]):
            continue
        share = parsed_dates(frame[column]).notna().mean()
        named = any(word in normalize(column) for word in DATE_WORDS)
        if share >= 0.9 and (named or best is None) and share >= best_share:
            best = column
            best_share = share
    return best


def find_target_column(frame, target_text, date_col):
    wanted = words_of(target_text) - GENERIC_WORDS
    raw_text = str(target_text or "").lower()
    best = None
    best_score = 0
    for column in frame.columns:
        if column == date_col or is_identifier(frame, column):
            continue
        if "_" in str(column) and str(column).lower() in raw_text:
            return column
        names = words_of(str(column).replace("_", " ")) - GENERIC_WORDS
        score = len(names & wanted)
        if score > 0 and pd.api.types.is_numeric_dtype(frame[column]):
            score = score + 0.5
        if score > best_score:
            best = column
            best_score = score
    if best_score == 0:
        return None
    return best


def find_group_column(frame, date_col, target_col):
    candidates = []
    for column in frame.columns:
        if column in (date_col, target_col) or pd.api.types.is_float_dtype(frame[column]):
            continue
        unique = frame[column].nunique()
        if unique < 2 or unique > 200:
            continue
        name = normalize(column)
        if name.endswith("id") or any(word in name for word in GROUP_WORDS):
            candidates.append(column)
    for column in candidates:
        if normalize(column).endswith("id"):
            return column
    if candidates:
        return candidates[0]
    return None


def find_region_column(frame, group_col):
    for column in frame.columns:
        if column == group_col:
            continue
        name = normalize(column)
        if ("region" in name or "منطقه" in name) and frame[column].nunique() <= 30:
            return column
    return None


def hajj_seasons(dates):
    seasons = set()
    for day in dates.dropna().dt.normalize().unique():
        year, month, hday = hijri_of(pd.Timestamp(day))
        if month == 12 and hday <= 15:
            seasons.add(year)
    return sorted(seasons)


def rule_hints(frame, date_col, target_col):
    hints = []
    small = []
    for column in frame.columns:
        if column in (date_col,) or pd.api.types.is_float_dtype(frame[column]):
            continue
        if 2 <= frame[column].nunique() <= 10:
            small.append(column)
    for outcome in small:
        name = normalize(outcome)
        if not any(word in name for word in OUTCOME_WORDS):
            continue
        for cause in small:
            if cause == outcome:
                continue
            for value in frame[cause].dropna().unique():
                rows = frame[frame[cause] == value]
                if len(rows) < 20:
                    continue
                share = rows[outcome].value_counts(normalize=True)
                top = share.index[0]
                if share.iloc[0] >= 0.95:
                    overall = (frame[outcome] == top).mean()
                    if overall < 0.8:
                        hints.append(
                            {
                                "cause": cause,
                                "value": str(value),
                                "outcome": outcome,
                                "result": str(top),
                                "share": round(float(share.iloc[0]) * 100),
                                "rows": int(len(rows)),
                            }
                        )
    hints.sort(key=lambda hint: (-hint["share"], -hint["rows"]))
    return hints[:3]


class DataProfile:
    def __init__(self):
        self.rows = 0
        self.columns = []
        self.date_col = None
        self.target_col = None
        self.group_col = None
        self.region_col = None
        self.first_date = None
        self.last_date = None
        self.span_days = 0
        self.seasons = []
        self.missing_percent = 0.0
        self.feature_columns = []
        self.target_numeric = False
        self.hints = []
        self.horizon = 14

    def summary(self):
        lines = [
            "Rows: " + str(self.rows),
            "Columns: " + ", ".join(self.columns),
            "Date column: " + str(self.date_col),
            "Target column: " + str(self.target_col),
            "Group column: " + str(self.group_col),
            "Date range: "
            + str(self.first_date)
            + " to "
            + str(self.last_date)
            + " ("
            + str(self.span_days)
            + " days)",
            "Hajj seasons covered: " + (", ".join(str(year) for year in self.seasons) or "none"),
            "Missing cells in feature and target columns: " + str(self.missing_percent) + "%",
        ]
        for hint in self.hints:
            lines.append(
                "Pattern: when "
                + hint["cause"]
                + " is '"
                + hint["value"]
                + "', "
                + hint["outcome"]
                + " is '"
                + hint["result"]
                + "' in "
                + str(hint["share"])
                + "% of "
                + str(hint["rows"])
                + " rows"
            )
        return mask_personal_data("\n".join(lines))


def horizon_from(texts):
    for text in texts:
        found = re.search(r"(\d+)\s*(days|day|يوم|أيام|ايام)", str(text or ""))
        if found:
            return max(1, min(90, int(found.group(1))))
    return 14


def profile(frame, problem):
    result = DataProfile()
    result.rows = int(len(frame))
    result.columns = [str(column) for column in frame.columns]
    result.date_col = find_date_column(frame)
    result.target_col = find_target_column(frame, problem.get("targetVariable"), result.date_col)
    result.group_col = find_group_column(frame, result.date_col, result.target_col)
    result.region_col = find_region_column(frame, result.group_col)
    result.horizon = horizon_from([problem.get("targetVariable"), problem.get("decisionFrequency")])
    if result.date_col:
        dates = parsed_dates(frame[result.date_col])
        if dates.notna().any():
            result.first_date = dates.min().date().isoformat()
            result.last_date = dates.max().date().isoformat()
            result.span_days = int((dates.max() - dates.min()).days) + 1
            result.seasons = hajj_seasons(dates)
    features = []
    for column in frame.columns:
        if column in (result.date_col, result.target_col) or is_identifier(frame, column):
            continue
        features.append(column)
    result.feature_columns = features
    checked = list(features)
    if result.target_col:
        checked.append(result.target_col)
        result.target_numeric = (
            pd.api.types.is_numeric_dtype(frame[result.target_col])
            and frame[result.target_col].nunique() > 10
        )
    if checked and len(frame):
        cells = frame[checked].isna().sum().sum()
        result.missing_percent = round(float(cells) / (len(frame) * len(checked)) * 100, 1)
    result.hints = rule_hints(frame, result.date_col, result.target_col)
    return result
