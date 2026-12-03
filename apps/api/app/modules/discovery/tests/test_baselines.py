import numpy as np
import pandas as pd
import pytest

from app.modules.discovery import demo_data
from app.modules.discovery.ml import baselines, evaluation, runner
from app.modules.discovery.ml.features import build_features, hijri_of
from app.modules.discovery.ml.split import InsufficientDataError, time_split


def small_demo_a():
    frame = pd.read_csv(demo_data.DEMO_A_FILE)
    return frame[frame["hospital_id"].isin(["H01", "H05"])].reset_index(drop=True)


def spec():
    return runner.DatasetSpec("visit_date", "er_visits", "hospital_id", "region", 14)


def test_lags_only_use_values_at_least_the_horizon_old():
    full = build_features(small_demo_a(), "visit_date", "er_visits", "hospital_id", "region", 14)
    part = full[full["group"] == "H01"].reset_index(drop=True)
    for index in range(40, 60):
        assert part.loc[index, "lag_horizon"] == part.loc[index - 14, "target"] or pd.isna(
            part.loc[index - 14, "target"]
        )
        assert part.loc[index, "lag_horizon_7"] == part.loc[index - 21, "target"] or pd.isna(
            part.loc[index - 21, "target"]
        )
        window = part.loc[index - 20 : index - 14, "target"].dropna()
        assert part.loc[index, "mean_7_before_horizon"] == pytest.approx(window.mean())


def test_same_hijri_day_last_year_comes_from_the_previous_hijri_year():
    full = build_features(small_demo_a(), "visit_date", "er_visits", "hospital_id", "region", 14)
    part = full[full["group"] == "H01"].reset_index(drop=True)
    row = part[part["date"] == pd.Timestamp("2024-06-15")].iloc[0]
    assert (row["hijri_year"], row["hijri_month"], row["hijri_day"]) == (1445, 12, 9)
    last_year = part[
        (part["hijri_year"] == 1444) & (part["hijri_month"] == 12) & (part["hijri_day"] == 9)
    ].iloc[0]
    assert row["same_hijri_day_last_year"] == last_year["target"]
    assert last_year["date"] < row["date"] - pd.Timedelta(days=300)


def test_missing_days_become_gaps_not_zeros():
    frame = small_demo_a()
    frame = frame[frame["visit_date"] != "2022-03-10"]
    full = build_features(frame, "visit_date", "er_visits", "hospital_id", "region", 14)
    gap = full[full["date"] == pd.Timestamp("2022-03-10")]
    assert len(gap) == 2
    assert gap["target"].isna().all()


def test_calendar_flags_match_the_hijri_calendar():
    full = build_features(small_demo_a(), "visit_date", "er_visits", "hospital_id", "region", 14)
    arafah = full[full["date"] == pd.Timestamp("2024-06-15")].iloc[0]
    assert arafah["dhu_al_hijjah_day"] == 9 and arafah["hajj_peak"] == 1 and arafah["hajj_window"] == 1
    ramadan = full[full["date"] == pd.Timestamp("2024-04-01")].iloc[0]
    assert hijri_of(pd.Timestamp("2024-04-01"))[1] == 9
    assert ramadan["ramadan"] == 1 and ramadan["ramadan_last_ten"] == 1


def test_holdout_dates_are_after_train_dates():
    full = build_features(small_demo_a(), "visit_date", "er_visits", "hospital_id", "region", 14)
    train, test = time_split(full, "date", 180)
    assert train["date"].max() < test["date"].min()
    assert (test["date"].max() - test["date"].min()).days == 179


def test_short_series_is_insufficient_data():
    frame = small_demo_a()
    frame = frame[frame["visit_date"] >= "2024-03-01"]
    with pytest.raises(InsufficientDataError):
        runner.run_forecasting(frame, spec(), ["naive_seasonal"])


def test_baselines_are_measured_and_beat_the_naive_seasonal_baseline():
    report = runner.run_forecasting(
        small_demo_a(), spec(), ["naive_seasonal", "linear_regression", "gradient_boosting"]
    )
    names = [item.model for item in report.evaluations if item.metric == "MAE"]
    assert names[0] == "naive_seasonal"
    assert "linear_regression" in names and "gradient_boosting" in names
    for item in report.evaluations:
        assert item.illustrative is False
    assert report.naive.value > 0
    assert report.best.value < report.naive.value
    assert report.best.delta_vs_naive == pytest.approx(report.best.value - report.naive.value, abs=0.02)
    metrics = {item.metric for item in report.evaluations}
    assert metrics == {"MAE", "MAPE"}


def test_results_are_reproducible_with_the_fixed_seed():
    first = runner.run_forecasting(
        small_demo_a(), spec(), ["naive_seasonal", "linear_regression", "gradient_boosting"]
    )
    second = runner.run_forecasting(
        small_demo_a(), spec(), ["naive_seasonal", "linear_regression", "gradient_boosting"]
    )
    assert [item.value for item in first.evaluations] == [item.value for item in second.evaluations]


def test_xgboost_is_measured_or_skipped_with_a_reason():
    report = runner.run_forecasting(small_demo_a(), spec(), ["naive_seasonal", "xgboost"])
    measured = [item for item in report.evaluations if item.model == "xgboost"]
    if measured:
        assert measured[0].value > 0
    else:
        assert any("XGBoost" in note for note in report.notes)


def test_a_failing_model_is_excluded_with_a_reason(monkeypatch):
    def broken(*args, **kwargs):
        raise ValueError("boom")

    monkeypatch.setattr(baselines, "tune", broken)
    report = runner.run_forecasting(small_demo_a(), spec(), ["naive_seasonal", "gradient_boosting"])
    assert [item.model for item in report.evaluations if item.metric == "MAE"] == ["naive_seasonal"]
    assert any("excluded" in note for note in report.notes)


def test_constant_series_makes_every_model_equal_to_naive():
    days = pd.date_range("2021-01-01", "2023-12-31", freq="D")
    frame = pd.DataFrame({"day": days.strftime("%Y-%m-%d"), "visits": [100] * len(days)})
    report = runner.run_forecasting(
        frame, runner.DatasetSpec("day", "visits"), ["naive_seasonal", "linear_regression"]
    )
    for item in report.evaluations:
        if item.metric == "MAE":
            assert item.value == pytest.approx(0, abs=0.5)


def test_metric_helpers():
    assert evaluation.mae([1, 2, 3], [2, 2, 2]) == pytest.approx(2 / 3)
    value, skipped = evaluation.mape([0, 100, 200], [5, 110, 180])
    assert skipped == 1
    assert value == pytest.approx(10.0)
    assert evaluation.mape([0, 0], [1, 1]) == (None, 2)


def test_select_best_uses_the_lowest_error():
    items = [
        evaluation.ModelEvaluation(
            model="linear_regression", label="a", metric="MAE", value=5, illustrative=False
        ),
        evaluation.ModelEvaluation(model="xgboost", label="b", metric="MAE", value=3, illustrative=False),
        evaluation.ModelEvaluation(model="xgboost", label="b", metric="MAPE", value=1, illustrative=False),
    ]
    assert evaluation.select_best(items).model == "xgboost"
    assert evaluation.select_best([], "MAE") is None


def test_classification_baselines_report_f1_against_the_majority_class():
    random = np.random.default_rng(3)
    rows = []
    for index in range(400):
        approval = "no" if random.random() < 0.3 else "yes"
        delayed = "yes" if approval == "no" else ("yes" if random.random() < 0.1 else "no")
        day = pd.Timestamp("2023-01-01") + pd.Timedelta(days=index)
        rows.append(
            {
                "day": day.strftime("%Y-%m-%d"),
                "approval": approval,
                "floors": int(random.integers(1, 6)),
                "delayed": delayed,
            }
        )
    frame = pd.DataFrame(rows)
    report = runner.run_classification(frame, runner.DatasetSpec("day", "delayed", task="classification"))
    assert report.metric == "F1"
    assert report.naive.model == "rule_based"
    assert report.best.value > report.naive.value
    assert report.positive == "yes"
