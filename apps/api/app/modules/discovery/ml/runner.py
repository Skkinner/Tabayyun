import os

import pandas as pd

from app.modules.discovery.ml import automl, baselines, timeseries
from app.modules.discovery.ml.evaluation import (
    classification_evaluations,
    regression_evaluations,
    select_best,
)
from app.modules.discovery.ml.features import build_features, is_season_frame
from app.modules.discovery.ml.split import InsufficientDataError, cutoff_date, time_split, time_split_share

ALL_MODELS = [
    "naive_seasonal",
    "linear_regression",
    "gradient_boosting",
    "xgboost",
    "autogluon",
    "lstm",
    "prophet",
]
HOLDOUT_DAYS = 180


class DatasetSpec:
    def __init__(self, date_col, target_col, group_col=None, region_col=None, horizon=14, task="forecasting"):
        self.date_col = date_col
        self.target_col = target_col
        self.group_col = group_col
        self.region_col = region_col
        self.horizon = horizon
        self.task = task


class ModelReport:
    def __init__(self):
        self.evaluations = []
        self.notes = []
        self.best = None
        self.naive = None
        self.metric = "MAE"
        self.train_rows = 0
        self.test_rows = 0
        self.holdout_start = None
        self.holdout_end = None
        self.positive = None
        self.season = False


def wanted_models():
    value = os.getenv("DISCOVERY_MODELS", "").strip()
    if not value:
        return list(ALL_MODELS)
    names = []
    for name in value.split(","):
        name = name.strip()
        if name in ALL_MODELS:
            names.append(name)
    if "naive_seasonal" not in names:
        names.insert(0, "naive_seasonal")
    return names


def say(progress, message, fraction):
    if progress is not None:
        progress(message, fraction)


def run_forecasting(df, spec, models=None, progress=None):
    models = models or wanted_models()
    report = ModelReport()
    full = build_features(df, spec.date_col, spec.target_col, spec.group_col, spec.region_col, spec.horizon)
    time_split(full.dropna(subset=["target"]), "date", HOLDOUT_DAYS)
    cutoff = cutoff_date(full, "date", HOLDOUT_DAYS)
    usable = full.dropna(subset=["target", "same_hijri_day_last_year"])
    if is_season_frame(full):
        report.season = True
        known = full.dropna(subset=["target"])
        train = known[known["date"] < cutoff].reset_index(drop=True)
    else:
        train = usable[usable["date"] < cutoff].reset_index(drop=True)
    test = usable[usable["date"] >= cutoff].reset_index(drop=True)
    if len(train) < 100 or len(test) < 14:
        raise InsufficientDataError("Not enough rows with a value for the same Hijri day last year.")
    report.train_rows = len(train)
    report.test_rows = len(test)
    report.holdout_start = test["date"].min().date().isoformat()
    report.holdout_end = test["date"].max().date().isoformat()
    say(progress, "Training baseline models", 0.3)
    outcomes = baselines.run_baselines(train, test, models)
    if "autogluon" in models:
        say(progress, "Training AutoGluon", 0.5)
        outcomes.append(automl.run_autogluon(train, test))
    if "lstm" in models:
        say(progress, "Training the LSTM", 0.65)
        outcomes.append(timeseries.run_lstm(full, test, cutoff, spec.horizon))
    if "prophet" in models:
        say(progress, "Fitting Prophet", 0.8)
        outcomes.append(timeseries.run_prophet(full, test, cutoff, spec.horizon))
    report.evaluations = regression_evaluations(outcomes, test["target"])
    for outcome in outcomes:
        if outcome.note:
            report.notes.append(outcome.note)
    others = []
    for item in report.evaluations:
        if item.model == "naive_seasonal" and item.metric == "MAE":
            report.naive = item
        elif item.model != "naive_seasonal":
            others.append(item)
    report.best = select_best(others, "MAE")
    return report


def positive_label(values):
    texts = []
    for value in values:
        texts.append(str(value).strip().lower())
    for candidate in ["yes", "1", "true", "delayed", "نعم"]:
        if candidate in texts:
            return values[texts.index(candidate)]
    counts = pd.Series(values).value_counts()
    return counts.index[-1]


def classification_columns(df, spec):
    numeric = []
    categories = []
    for column in df.columns:
        if column in (spec.target_col, spec.date_col):
            continue
        if df[column].nunique() >= len(df) * 0.9:
            continue
        if pd.api.types.is_numeric_dtype(df[column]):
            numeric.append(column)
        else:
            categories.append(column)
    return numeric, categories


def run_classification(df, spec, progress=None):
    report = ModelReport()
    report.metric = "F1"
    data = df.dropna(subset=[spec.target_col]).copy()
    data[spec.target_col] = data[spec.target_col].astype(str)
    data["_date"] = pd.to_datetime(data[spec.date_col], errors="coerce")
    data = data.dropna(subset=["_date"])
    data["day_of_week"] = data["_date"].dt.dayofweek
    data = data.drop(columns=["_date"])
    numeric, categories = classification_columns(data, spec)
    train, test = time_split_share(data, spec.date_col)
    if train[spec.target_col].nunique() < 2:
        raise InsufficientDataError("The target has only one value in the training period.")
    positive = positive_label(list(data[spec.target_col]))
    report.positive = positive
    report.train_rows = len(train)
    report.test_rows = len(test)
    report.holdout_start = str(test[spec.date_col].min())
    report.holdout_end = str(test[spec.date_col].max())
    say(progress, "Training classification baselines", 0.4)
    target = spec.target_col
    outcomes = baselines.run_classification_baselines(train, test, numeric, categories, target)
    report.evaluations = classification_evaluations(outcomes, test[target], positive)
    for outcome in outcomes:
        if outcome.note:
            report.notes.append(outcome.note)
    others = []
    for item in report.evaluations:
        if item.model == "rule_based":
            report.naive = item
        else:
            others.append(item)
    report.best = select_best(others, "F1")
    return report
