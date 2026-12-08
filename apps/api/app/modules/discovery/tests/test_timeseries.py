import builtins

import numpy as np
import pandas as pd
import pytest

from app.modules.discovery import demo_data
from app.modules.discovery.ml import timeseries
from app.modules.discovery.ml.evaluation import mae
from app.modules.discovery.ml.features import build_features
from app.modules.discovery.ml.split import cutoff_date


def prepared():
    frame = pd.read_csv(demo_data.DEMO_A_FILE)
    frame = frame[frame["hospital_id"].isin(["H01", "H05"])]
    full = build_features(frame, "visit_date", "er_visits", "hospital_id", "region", 14)
    cutoff = cutoff_date(full, "date", 180)
    usable = full.dropna(subset=["target", "same_hijri_day_last_year"])
    test = usable[usable["date"] >= cutoff].reset_index(drop=True)
    return full, test, cutoff


def test_hijri_holidays_cover_hajj_and_ramadan():
    holidays = timeseries.hijri_holidays(1444, 1445)
    hajj = holidays[(holidays["holiday"] == "hajj")]
    assert pd.Timestamp("2024-06-14") in list(hajj["ds"])
    ramadan = holidays[(holidays["holiday"] == "ramadan")]
    assert pd.Timestamp("2024-03-11") in list(ramadan["ds"])
    assert set(holidays["holiday"]) == {"hajj", "ramadan", "dhu_al_qadah", "late_dhu_al_hijjah"}


def test_lstm_is_evaluated_on_the_same_holdout_rows():
    pytest.importorskip("tensorflow")
    full, test, cutoff = prepared()
    first = timeseries.run_lstm(full, test, cutoff, 14, epochs=4)
    assert first.succeeded(), first.note
    assert len(first.predictions) == len(test)
    naive = mae(test["target"], test["same_hijri_day_last_year"])
    assert mae(test["target"], first.predictions) < naive * 1.5
    second = timeseries.run_lstm(full, test, cutoff, 14, epochs=4)
    assert np.allclose(first.predictions, second.predictions, atol=1e-3)


def test_lstm_windows_end_before_the_horizon():
    full, test, cutoff = prepared()
    scaling = timeseries.group_scaling(full, cutoff)
    wanted = {(test["date"].iloc[0], test["group"].iloc[0])}
    samples = timeseries.lstm_samples(full, cutoff, 14, scaling, wanted)
    key = (test["date"].iloc[0], test["group"].iloc[0])
    window = samples[key][0].reshape(-1)
    part = full[full["group"] == key[1]].sort_values("date").reset_index(drop=True)
    position = part.index[part["date"] == key[0]][0]
    mean, std = scaling[key[1]]
    expected = (
        ((part["target"] - mean) / std).ffill().fillna(0.0).to_numpy()[position - 14 - 27 : position - 13]
    )
    assert np.allclose(window, expected)


def test_prophet_forecasts_every_holdout_day(monkeypatch):
    pytest.importorskip("prophet")
    monkeypatch.setenv("DISCOVERY_PROPHET_BLOCK_DAYS", "90")
    full, test, cutoff = prepared()
    outcome = timeseries.run_prophet(full, test, cutoff, 14)
    assert outcome.succeeded(), outcome.note
    assert len(outcome.predictions) == len(test)
    assert not np.isnan(outcome.predictions).any()


def test_models_are_skipped_with_a_note_when_packages_are_missing(monkeypatch):
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name.startswith("tensorflow") or name.startswith("prophet"):
            raise ImportError("not installed")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    full, test, cutoff = prepared()
    lstm = timeseries.run_lstm(full, test, cutoff, 14)
    prophet = timeseries.run_prophet(full, test, cutoff, 14)
    assert not lstm.succeeded() and "TensorFlow" in lstm.note
    assert not prophet.succeeded() and "Prophet" in prophet.note
