import logging
import os

import numpy as np
import pandas as pd

from app.modules.discovery.ml.evaluation import ModelOutcome
from app.modules.discovery.ml.features import gregorian_of

LSTM_LABEL = "LSTM (Keras)"
PROPHET_LABEL = "Prophet with Hajj and Ramadan holidays"
WINDOW = 28
SIDE_COLUMNS = ["hajj_window", "hajj_peak", "ramadan", "ramadan_last_ten"]


def group_scaling(full, cutoff):
    scaling = {}
    for group in full["group"].unique():
        values = full[(full["group"] == group) & (full["date"] < cutoff)]["target"].dropna()
        mean = float(values.mean()) if len(values) else 0.0
        std = float(values.std()) if len(values) > 1 else 1.0
        if not std or np.isnan(std):
            std = 1.0
        scaling[group] = (mean, std)
    return scaling


def side_features(row, groups, scaling):
    mean, std = scaling[row["group"]]
    values = []
    for column in SIDE_COLUMNS:
        values.append(float(row[column]))
    values.append(float(row["dhu_al_hijjah_day"]) / 30.0)
    for day in range(7):
        values.append(1.0 if row["day_of_week"] == day else 0.0)
    last_year = row["same_hijri_day_last_year"]
    if pd.isna(last_year):
        values.append(0.0)
        values.append(1.0)
    else:
        values.append((float(last_year) - mean) / std)
        values.append(0.0)
    for group in groups:
        values.append(1.0 if row["group"] == group else 0.0)
    return values


def lstm_samples(full, cutoff, horizon, scaling, wanted):
    groups = sorted(full["group"].unique())
    samples = {}
    for group in groups:
        part = full[full["group"] == group].sort_values("date").reset_index(drop=True)
        mean, std = scaling[group]
        scaled = ((part["target"] - mean) / std).ffill().fillna(0.0).to_numpy()
        for index in range(len(part)):
            end = index - horizon
            start = end - WINDOW + 1
            if start < 0:
                continue
            row = part.iloc[index]
            key = (row["date"], group)
            is_train = row["date"] < cutoff and not pd.isna(row["target"])
            if not is_train and key not in wanted:
                continue
            window = scaled[start : end + 1].reshape(WINDOW, 1)
            target = (float(row["target"]) - mean) / std if not pd.isna(row["target"]) else 0.0
            samples[key] = (window, side_features(row, groups, scaling), target, is_train)
    return samples


def run_lstm(full, test, cutoff, horizon=14, seed=1446, epochs=40):
    try:
        import tensorflow as tf
        from tensorflow import keras
    except ImportError:
        return ModelOutcome(
            "lstm", LSTM_LABEL, note="LSTM was skipped because TensorFlow is not installed (ml extra)."
        )
    try:
        keras.utils.set_random_seed(seed)
        try:
            tf.config.experimental.enable_op_determinism()
        except Exception:
            pass
        scaling = group_scaling(full, cutoff)
        wanted = set()
        for day, group in zip(test["date"], test["group"], strict=True):
            wanted.add((day, group))
        samples = lstm_samples(full, cutoff, horizon, scaling, wanted)
        train_keys = sorted(key for key in samples if samples[key][3])
        if len(train_keys) < 200:
            return ModelOutcome(
                "lstm", LSTM_LABEL, note="LSTM was skipped because there are too few training windows."
            )
        windows = np.array([samples[key][0] for key in train_keys])
        sides = np.array([samples[key][1] for key in train_keys])
        targets = np.array([samples[key][2] for key in train_keys])
        sequence_input = keras.Input(shape=(WINDOW, 1))
        side_input = keras.Input(shape=(sides.shape[1],))
        memory = keras.layers.LSTM(32)(sequence_input)
        joined = keras.layers.Concatenate()([memory, side_input])
        hidden = keras.layers.Dense(32, activation="relu")(joined)
        output = keras.layers.Dense(1)(hidden)
        model = keras.Model([sequence_input, side_input], output)
        model.compile(optimizer=keras.optimizers.Adam(0.001), loss="mae")
        stop = keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True)
        model.fit(
            [windows, sides],
            targets,
            epochs=epochs,
            batch_size=64,
            validation_split=0.1,
            shuffle=True,
            callbacks=[stop],
            verbose=0,
        )
        test_windows = []
        test_sides = []
        for day, group in zip(test["date"], test["group"], strict=True):
            sample = samples.get((day, group))
            if sample is None:
                test_windows.append(np.zeros((WINDOW, 1)))
                test_sides.append([0.0] * sides.shape[1])
            else:
                test_windows.append(sample[0])
                test_sides.append(sample[1])
        raw = model.predict([np.array(test_windows), np.array(test_sides)], verbose=0, batch_size=256)
        predictions = []
        position = 0
        for day, group in zip(test["date"], test["group"], strict=True):
            mean, std = scaling[group]
            if samples.get((day, group)) is None:
                predictions.append(mean)
            else:
                predictions.append(float(raw[position][0]) * std + mean)
            position = position + 1
    except Exception as error:
        return ModelOutcome(
            "lstm", LSTM_LABEL, note="LSTM failed to train and was excluded: " + str(error)[:160]
        )
    return ModelOutcome("lstm", LSTM_LABEL, predictions=np.asarray(predictions, dtype=float))


def hijri_holidays(first_year, last_year):
    rows = []
    for year in range(first_year, last_year + 1):
        events = [
            ("hajj", 12, 8, -10, 7),
            ("ramadan", 9, 1, 0, 29),
            ("dhu_al_qadah", 11, 1, 0, 29),
            ("late_dhu_al_hijjah", 12, 16, 0, 14),
        ]
        for name, month, day, lower, upper in events:
            when = gregorian_of(year, month, day)
            if when is not None:
                rows.append({"holiday": name, "ds": when, "lower_window": lower, "upper_window": upper})
    return pd.DataFrame(rows)


def block_days():
    try:
        return max(7, int(os.getenv("DISCOVERY_PROPHET_BLOCK_DAYS", "28")))
    except ValueError:
        return 28


def run_prophet(full, test, cutoff, horizon=14):
    try:
        from prophet import Prophet
    except ImportError:
        return ModelOutcome(
            "prophet", PROPHET_LABEL, note="Prophet was skipped because it is not installed (ml extra)."
        )
    logging.getLogger("cmdstanpy").disabled = True
    logging.getLogger("prophet").setLevel(logging.ERROR)
    try:
        years = full["hijri_year"]
        holidays = hijri_holidays(int(years.min()), int(years.max()) + 1)
        size = block_days()
        test_days = sorted(test["date"].unique())
        forecasts = {}
        for group in sorted(test["group"].unique()):
            history = full[(full["group"] == group)][["date", "target"]].dropna()
            history = history.rename(columns={"date": "ds", "target": "y"})
            start = 0
            while start < len(test_days):
                block = test_days[start : start + size]
                limit = block[0] - pd.Timedelta(days=horizon)
                known = history[history["ds"] <= limit]
                model = Prophet(
                    holidays=holidays,
                    weekly_seasonality=True,
                    yearly_seasonality=False,
                    daily_seasonality=False,
                    seasonality_mode="multiplicative",
                )
                model.fit(known)
                result = model.predict(pd.DataFrame({"ds": block}))
                for day, value in zip(result["ds"], result["yhat"], strict=True):
                    forecasts[(pd.Timestamp(day), group)] = float(value)
                start = start + size
        predictions = []
        for day, group in zip(test["date"], test["group"], strict=True):
            predictions.append(forecasts.get((pd.Timestamp(day), group), np.nan))
        predictions = np.asarray(predictions, dtype=float)
        if np.isnan(predictions).any():
            return ModelOutcome(
                "prophet",
                PROPHET_LABEL,
                note="Prophet could not forecast every holdout day and was excluded.",
            )
    except Exception as error:
        return ModelOutcome(
            "prophet", PROPHET_LABEL, note="Prophet failed to train and was excluded: " + str(error)[:160]
        )
    return ModelOutcome("prophet", PROPHET_LABEL, predictions=predictions)
